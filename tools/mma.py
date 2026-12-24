"""MMArchiver2.000 archives (DATA/*.MMA): list, extract, rebuild.

Layout (worked out 2026-12-07): 16-byte magic "MMArchiver2.000\\0", u32 count, 12 zero bytes, then count
entries of 0x110 bytes: name[0x100] (0-terminated), u32 size, u32 stored size, u32 flag (0 plain,
1 BPE-compressed), u32 offset (from data_start = 0x20 + count*0x110). Pieces follow in order with no gaps;
a plain piece's stored size is its size rounded up to 64.

  python -X utf8 -I tools/mma.py list ARCHIVE
  python -X utf8 -I tools/mma.py extract ARCHIVE OUTDIR
  python -X utf8 -I tools/mma.py all OUTROOT        (every DATA/*.MMA in work/disc -> OUTROOT/<archive>/)
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAGIC = b"MMArchiver2.000\0"
ENTRY = 0x110


def read(data):
    if data[:16] != MAGIC:
        raise ValueError("not an MMArchiver2 file")
    n = struct.unpack_from("<I", data, 16)[0]
    entries = []
    for i in range(n):
        o = 0x20 + i * ENTRY
        name = data[o:o + 0x100].split(b"\0")[0].decode("cp932")
        size, size2, zero, off = struct.unpack_from("<4I", data, o + 0x100)
        entries.append({"name": name, "size": size, "size2": size2, "zero": zero, "off": off})
    base = data_start(n)
    for e in entries:
        e["abs"] = base + e["off"]
    return entries


def data_start(n):
    return 0x20 + n * ENTRY


def _table():
    """The 256-byte key table: the program's "(C)2006MOSSLTD. MMArch Scramble System..." string ($4B6450)."""
    sys.path.insert(0, HERE)
    from game import local_path, BOOT
    elf = open(local_path(BOOT), "rb").read()
    o = 0x4B6450 - 0x100000 + 0x80
    return elf[o:o + 256]


def scramble(data, entries, table=None):
    """XOR every uncompressed piece (flag 0) in place, as the game's loader does ($208BB0): key byte =
    ((size >> 8) + 5) & 0xFF (5 if 0) OR table[counter & 0xFF]; the counter runs on across pieces, over each
    piece's 32-rounded size. Its own inverse."""
    table = table or _table()
    d = bytearray(data)
    c = 0
    for e in entries:
        if e["zero"]:
            continue
        k = ((e["size"] >> 8) + 5) & 0xFF or 5
        a = e["abs"]
        n = e["size2"]
        ks = bytes((k | table[(c + i) & 0xFF]) for i in range(256))   # key for counter c, c+1, ...
        stream = (ks * (n // 256 + 1))[:n]
        d[a:a + n] = bytes(x ^ y for x, y in zip(d[a:a + n], stream))
        c += n
    return bytes(d)


def bpe_decode(src, outsize):
    """Philip Gage's byte pair encoding, as the game's $208500 (pair table reset to identity per block)."""
    out = bytearray()
    i, n = 0, len(src)
    while i < n:
        left = list(range(256))
        right = [0] * 256
        c = 0
        count = src[i]; i += 1
        while True:
            if count > 127:
                c += count - 127
                count = 0
            if c == 256:
                break
            for _ in range(count + 1):
                left[c] = src[i]; i += 1
                if c != left[c]:
                    right[c] = src[i]; i += 1
                c += 1
            if c == 256:
                break
            count = src[i]; i += 1
        size = src[i] * 256 + src[i + 1]; i += 2
        stack = []
        while True:
            if stack:
                b = stack.pop()
            else:
                if size == 0:
                    break
                size -= 1
                b = src[i]; i += 1
            if left[b] == b:
                out.append(b)
            else:
                stack.append(right[b])
                stack.append(left[b])
    if len(out) != outsize:
        raise ValueError("bpe: %d bytes, expected %d" % (len(out), outsize))
    return bytes(out)


def pieces(data):
    """(entry, plain bytes) for every piece: unscrambled and decompressed."""
    ents = read(data)
    data = scramble(data, ents)
    for e in ents:
        raw = data[e["abs"]:e["abs"] + (e["size2"] if e["zero"] else e["size"])]
        yield e, (bpe_decode(raw, e["size"]) if e["zero"] == 1 else raw)


def layout(items):
    """items: list of dicts name, stored (bytes as stored: plain or BPE), size, flag. -> archive bytes,
    not yet scrambled. Pieces follow each other directly; plain ones are padded to a multiple of 64 bytes
    (their stored size), compressed ones are not padded (as in the game's archives)."""
    n = len(items)
    head = bytearray(MAGIC + struct.pack("<I", n) + bytes(12))
    body = bytearray()
    for it in items:
        nm = it["name"].encode("cp932")
        if it["flag"] == 0:
            stored = it["stored"] + bytes(-len(it["stored"]) % 64)
        else:
            stored = it["stored"]
        off = len(body)
        head += nm + bytes(0x100 - len(nm)) + struct.pack("<4I", it["size"], len(stored), it["flag"], off)
        body += stored
    return bytes(head + body)


def replace(data, new):
    """The archive `data` with pieces replaced: new = {name: plain bytes}. Plain pieces stay plain; a replaced
    compressed piece is compressed again (bpe_encode).
    **Every other piece keeps its place** (the game finds pieces by their offset, so gaps and another order are
    fine): only bytes we really change differ from the original, and the patch carries no untouched game data
    (movies above all). A new piece goes in its own old place if it fits, else in space freed by the others or
    behind the last piece; if there is none, the smallest compressed neighbour of a hole is moved too."""
    ents = read(data)
    names = [e["name"] for e in ents]
    if names != sorted(names):
        raise ValueError("archive names not sorted")
    if set(new) - set(names):
        raise KeyError("not in archive: %s" % sorted(set(new) - set(names)))
    plain = scramble(data, ents)
    limit = (len(data) + 2047) // 2048 * 2048                    # the sectors the file already owns
    todo = {}
    for e in ents:
        if e["name"] not in new:
            continue
        blob = new[e["name"]]
        if e["zero"]:
            old = bpe_decode(plain[e["abs"]:e["abs"] + e["size2"]], e["size"])
            if old != blob:
                todo[e["name"]] = (e, bpe_encode(blob), len(blob), 1)
        else:
            if len(blob) != e["size"]:                         # would also change every later scramble key
                raise ValueError("%s: plain piece changes size" % e["name"])
            if plain[e["abs"]:e["abs"] + e["size"]] != blob:
                todo[e["name"]] = (e, blob + plain[e["abs"] + e["size"]:e["abs"] + e["size2"]], len(blob), 0)
    where = _place(ents, todo, data_start(len(ents)), limit, plain)
    out = bytearray(plain) + bytes(limit - len(data))
    end = len(data)
    index = {n: i for i, n in enumerate(names)}
    for name, at in where.items():
        e, stored, size, flag = todo[name]
        out[at:at + len(stored)] = stored
        struct.pack_into("<4I", out, 0x20 + index[name] * ENTRY + 0x100, size, len(stored), flag,
                         at - data_start(len(ents)))
        end = max(end, at + len(stored))
    out = bytes(out[:end])
    out = scramble(out, read(out))
    # check: every piece reads back right, untouched ones are byte for byte where they were
    back = {e["name"]: (e, b) for e, b in pieces(out)}
    spans = sorted((e["abs"], e["abs"] + e["size2"]) for e, _ in back.values() if e["size2"])
    assert all(x[1] <= y[0] for x, y in zip(spans, spans[1:])), "pieces overlap"
    for e, b in pieces(data):
        assert back[e["name"]][1] == new.get(e["name"], b), "bad piece " + e["name"]
        if e["name"] not in todo:
            assert out[e["abs"]:e["abs"] + e["size2"]] == data[e["abs"]:e["abs"] + e["size2"]], e["name"]
    return out


def _place(ents, todo, base, limit, plain):
    """{name: absolute offset} for the pieces in todo (may add pieces to todo that have to move)."""
    pushed = set()                                                # untouched pieces that have to make room
    while True:
        fixed = sorted(((e["abs"], e["abs"] + e["size2"], e) for e in ents if e["name"] not in todo and e["size2"]),
                       key=lambda f: f[0])
        where, taken = {}, [(a, b) for a, b, _ in fixed]
        rest = []
        for name, (e, stored, _, _) in todo.items():              # own old place first
            if len(stored) <= e["size2"] and name not in pushed:
                where[name] = e["abs"]
                taken.append((e["abs"], e["abs"] + len(stored)))
            else:
                rest.append(name)
        failed = False
        for name in sorted(rest, key=lambda n: -len(todo[n][1])):   # then the smallest hole that is big enough
            need = len(todo[name][1])
            holes, p = [], base
            for a, b in sorted(taken) + [(limit, limit)]:
                if a - p >= need:
                    holes.append((a - p, p))
                p = max(p, b)
            if not holes:
                failed = True
                break
            at = min(holes)[1]
            where[name] = at
            taken.append((at, at + need))
        if not failed:
            return where
        edges = {x for n in todo for x in (todo[n][0]["abs"], todo[n][0]["abs"] + todo[n][0]["size2"])}
        cand = [e for a, b, e in fixed if e["zero"] and (a in edges or b in edges)]
        if not cand:
            raise ValueError("no room in the archive")
        e = min(cand, key=lambda c: c["size2"])
        pushed.add(e["name"])
        todo[e["name"]] = (e, plain[e["abs"]:e["abs"] + e["size2"]], e["size"], 1)


def _bpe_block(buf):
    """Compress one block -> (pair table bytes + u16 BE length + data), Gage's table format."""
    import numpy as np
    a = np.frombuffer(bytes(buf), np.uint8).astype(np.int32)
    left = list(range(256))
    right = [0] * 256
    used = set(np.unique(a).tolist())
    while len(a) > 1:
        free = [c for c in range(256) if c not in used]
        if not free:
            break
        pc = np.bincount(a[:-1] * 256 + a[1:], minlength=65536)
        best = int(pc.argmax())
        if pc[best] < 3:
            break
        x, y = divmod(best, 256)
        hit = (a[:-1] == x) & (a[1:] == y)
        idx = np.nonzero(hit)[0]
        if x == y:                       # overlapping runs "xxx": keep every other match
            keep, last = [], -2
            for i in idx.tolist():
                if i > last + 1:
                    keep.append(i)
                    last = i
            idx = np.array(keep, np.int64)
        code = free[0]
        left[code], right[code] = x, y
        used.add(code)
        a[idx] = code
        mask = np.ones(len(a), bool)
        mask[idx + 1] = False
        a = a[mask]
    out = bytearray()
    c = 0
    while c < 256:
        if c == left[c]:
            ln = 1
            c += 1
            while ln < 127 and c < 256 and c == left[c]:
                ln += 1
                c += 1
            out.append(ln + 127)
            ln = 0
            if c == 256:
                break
        else:
            ln = 0
            c += 1
            while (ln < 127 and c < 256 and c != left[c]) or (ln < 125 and c < 254 and c + 1 != left[c + 1]):
                ln += 1
                c += 1
            out.append(ln)
            c -= ln + 1
        for _ in range(ln + 1):
            out.append(left[c])
            if c != left[c]:
                out.append(right[c])
            c += 1
    data = bytes(a.astype(np.uint8))
    return bytes(out) + bytes([len(data) >> 8, len(data) & 255]) + data


def bpe_encode(data, block=None):
    """Byte pair encoding in the format the game's $208500 reads (checked by decoding it again).
    block=None: tries 2, 4 and 8 KB blocks and keeps the smallest result (never longer blocks than the
    game's own 8 KB; shorter ones occur in the originals as every piece's last block)."""
    if block is None:
        import hashlib
        cache = os.path.join(os.path.dirname(HERE), "work", "cache", "bpe",
                             hashlib.sha256(bytes(data)).hexdigest())      # slow step: kept between builds
        if os.path.exists(cache):
            out = open(cache, "rb").read()
            if bpe_decode(out, len(data)) == bytes(data):
                return out
        out = min((bpe_encode(data, b) for b in (2048, 4096, 8192)), key=len)
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        tmp = cache + ".tmp%d" % os.getpid()
        with open(tmp, "wb") as f:
            f.write(out)
        os.replace(tmp, cache)
        return out
    out = bytearray()
    for i in range(0, len(data), block):
        out += _bpe_block(data[i:i + block])
    if bpe_decode(bytes(out), len(data)) != bytes(data):
        raise AssertionError("bpe_encode: round trip failed")
    return bytes(out)


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    cmd = argv[0]
    if cmd == "list":
        data = open(argv[1], "rb").read()
        ents = read(data)
        prev = None
        for i, e in enumerate(ents):
            print("%3d %-32s %9d %9d %d off=%08X abs=%08X" % (i, e["name"], e["size"], e["size2"], e["zero"],
                                                           e["off"], e["abs"]))
        last = ents[-1]
        print("end of last piece %X, file %X" % (last["abs"] + last["size"], len(data)))
    elif cmd == "extract":
        data = open(argv[1], "rb").read()
        os.makedirs(argv[2], exist_ok=True)
        for e, blob in pieces(data):
            open(os.path.join(argv[2], e["name"]), "wb").write(blob)
    elif cmd == "all":
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from game import ROOT
        disc = os.path.join(ROOT, "work", "disc", "DATA")
        for dp, _, fs in os.walk(disc):
            for f in fs:
                if f.upper().endswith(".MMA"):
                    rel = os.path.relpath(os.path.join(dp, f), disc)
                    out = os.path.join(argv[1], os.path.splitext(rel)[0])
                    main(["extract", os.path.join(dp, f), out])
                    print(rel, len(os.listdir(out)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
