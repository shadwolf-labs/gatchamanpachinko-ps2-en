#!/usr/bin/env python3
"""Review page for the machine voice clips nobody has checked by ear (same layout as Yamato PS2 game 1's
tools/earreview.py): work/review/index.html + each clip as .wav. One card per clip: play button, the question in
plain words, our English (script/voices.tsv), what each speech model heard (work/asr/rehear), answer buttons and
notes (kept in the browser; "Copy my answers" puts them on the clipboard). work/ stays out of git.

  python -X utf8 tools/earreview.py          then open work/review/index.html in a browser
"""
import glob
import html
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "work", "review")
REHEAR = os.path.join(ROOT, "work", "asr", "rehear")

# (part, clip, question)
ITEMS = [
    (1, "SE250", "Berg Katse (the clips around it are his). Every model wrote \"nyuusu ka!\" (\"The news?!\"), which "
                 "makes no sense; when asked to score sentences, anime-whisper rated \"nigasu ka!\" (逃がすか, \"You "
                 "won't get away!\") exactly as likely. We now use that. Does it sound like \"nigasu ka\"?"),
    (1, "SE224", "Six models agree it starts with \"hayaku\" (早く, \"Hurry\"), then something like a laugh. We "
                 "subtitle only \"Hurry...!\". Is more said?"),
    (1, "SE112", "Probably Ken answering an order. The models were split between \"rajaa!\" "
                 "(\"Roger!\") and \"radia!\" (no meaning). We guessed \"Roger!\". Is that it?"),
    (1, "SE503", "Played in the airport stage. Two models heard \"atenshon puriizu\" (\"Attention, please\"), one "
                 "heard \"omachi shite orimasu\" (\"We are waiting for you\"). We wrote \"Attention, please.\" Right?"),
    (2, "SE258", "We wrote \"Science Ninja Technique: Tornado Fighter!\" (科学忍法 竜巻ファイター). Right?"),
    (2, "SE269", "We wrote \"Science Ninja Technique: Firebird!\" (科学忍法 火の鳥; the models heard "
                 "\"shirutori\" / \"hirou tori\"). Right?"),
    (2, "SE334", "We wrote \"The Science Ninja Team is here!\" (科学忍者隊、参上!). Right?"),
    (2, "SE433", "We wrote \"Jun! It's the Fire-Eating Dragon!\" (ジュン、火喰い竜だ!; the models heard "
                 "\"hikuryuu da\"). Right?"),
    (2, "SE483", "We wrote \"Birdrang!\" (バードラン, Ken's throwing weapon). Right?"),
]
NOT_SPEECH = ["SE028", "SE051", "SE150", "SE156", "SE171", "SE201", "SE265", "SE328", "SE490", "SE495"]
MODELS = ["large-v2", "large-v3", "large-v3-turbo", "medium", "anime-whisper", "kotoba-whisper-v2.0"]
FILLER = re.compile(r"ご視聴|お疲れ|ありがとうございました|チャンネル")


def heard(clip):
    out = []
    for m in MODELS:
        f = os.path.join(REHEAR, m, clip + ".txt")
        if os.path.exists(f):
            t = " ".join(re.sub(r"\[[^\]]*\]", "", ln).strip() for ln in open(f, encoding="utf-8") if ln.strip())
            out.append("%s: %s" % (m, t or "(nothing)"))
    for m in ("large-v2", "large-v3"):
        f = os.path.join(REHEAR, "out2", m, clip + ".txt")
        if os.path.exists(f):
            t = " ".join(re.sub(r"\[[^\]]*\]", "", ln).strip() for ln in open(f, encoding="utf-8") if ln.strip())
            out.append("%s, slowed, with names as hints: %s" % (m, t))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    en = {}
    for ln in open(os.path.join(ROOT, "script", "voices.tsv"), encoding="utf-8"):
        f = ln.rstrip("\n").split("\t")
        if len(f) >= 3:
            en[f[0]] = f[2].replace("|", " ")
    cards = []
    n = 0
    for part, clip, q in ITEMS:
        n += 1
        shutil.copyfile(os.path.join(ROOT, "work", "audio", "SE", clip + ".wav"), os.path.join(OUT, clip + ".wav"))
        cards.append(dict(n=n, part=part, clip=clip, q=q, ours=[en[clip]] if en.get(clip) else [], heard=heard(clip)))
    for clip in NOT_SPEECH:
        n += 1
        shutil.copyfile(os.path.join(ROOT, "work", "audio", "SE", clip + ".wav"), os.path.join(OUT, clip + ".wav"))
        q = ("We think this is a laugh (laughs are not subtitled). Is any word said?" if clip == "SE224" else
             "We think this is a sound effect, not a voice: every model wrote the stock phrase it invents when it "
             "hears no speech. Is anything said?")
        cards.append(dict(n=n, part=3, clip=clip, q=q, ours=[], heard=heard(clip)))
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(page(cards))
    for f in glob.glob(os.path.join(OUT, "*.wav")):
        if os.path.basename(f)[:-4] not in {c["clip"] for c in cards}:
            os.remove(f)
    print(len(cards), "clips ->", os.path.join(OUT, "index.html"))


PARTS = {1: ("Part 1: clips we are unsure of",
             "One has no subtitle yet; two have a guessed one."),
         2: ("Part 2: new subtitles to confirm",
             "Found by running four speech models; they mostly agree, but nobody has listened yet."),
         3: ("Part 3: clips we think are not speech (quick check)",
             "No subtitle. A quick listen to make sure nothing is said.")}


def page(cards):
    esc = html.escape
    parts, seen = [], set()
    for c in cards:
        if c["part"] not in seen:
            seen.add(c["part"])
            t, d = PARTS[c["part"]]
            parts.append('<h1 class="sec">%s</h1><p>%s</p>' % (esc(t), esc(d)))
        parts.append("""
<section class="card" id="c{n}">
  <h2>{n}. Clip {clip}</h2>
  <p class="q">{q}</p>
  <audio id="v{n}" src="{clip}.wav" controls preload="metadata"></audio>
  <div class="cols">
    <div><h3>Our English now</h3><ul>{ours}</ul></div>
    <div><h3>What the computer heard</h3><ul class="ja">{heard}</ul></div>
  </div>
  <fieldset><legend>Your answer</legend>
    <label><input type="radio" name="a{n}" value="{ok}"> {ok}</label>
    <label><input type="radio" name="a{n}" value="Needs a change"> Needs a change</label>
    <label><input type="radio" name="a{n}" value="Can't tell"> Can't tell</label>
    <textarea name="t{n}" placeholder="What do you hear? What should it say? (optional)"></textarea>
  </fieldset>
</section>""".format(
            n=c["n"], clip=c["clip"], q=esc(c["q"]),
            ok="Nothing is said" if c["part"] == 3 else "Our English is right",
            ours="".join("<li>%s</li>" % esc(t) for t in c["ours"]) or "<li><i>(no subtitle)</i></li>",
            heard="".join("<li>%s</li>" % esc(t) for t in c["heard"]) or "<li><i>(nothing)</i></li>"))
    return """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Gatchaman PS2: voice clips to check by ear</title>
<style>
:root{--bg:#f6f6f4;--fg:#1b1b1b;--card:#fff;--muted:#666;--line:#ddd;--accent:#1f5fae}
@media (prefers-color-scheme:dark){:root{--bg:#141414;--fg:#e8e8e8;--card:#1f1f1f;--muted:#aaa;--line:#333;--accent:#7db2ff}}
body{background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,sans-serif;margin:0 auto;max-width:900px;padding:16px}
h1{font-size:1.5em}h1.sec{margin-top:40px}.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;margin:18px 0}
h2{margin:0 0 6px;font-size:1.15em}.q{margin:6px 0 10px}audio{width:100%;max-width:640px}
button{font:inherit;padding:6px 14px;border-radius:6px;border:1px solid var(--accent);background:var(--accent);color:#fff;cursor:pointer}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:12px}@media (max-width:640px){.cols{grid-template-columns:1fr}}
h3{font-size:.9em;color:var(--muted);margin:6px 0}ul{margin:0;padding-left:18px}.ja{font-size:.9em}
fieldset{border:1px solid var(--line);border-radius:8px;margin-top:10px}label{margin-right:14px;white-space:nowrap}
textarea{width:100%;box-sizing:border-box;margin-top:8px;min-height:3em;font:inherit;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:6px}
#bar{position:sticky;top:0;background:var(--bg);padding:8px 0;border-bottom:1px solid var(--line);display:flex;gap:10px;align-items:center;flex-wrap:wrap;z-index:2}
#msg{color:var(--muted)}
</style></head><body>
<h1>Gatchaman: voice clips to check by ear</h1>
<p>These are the slot machine's voice clips that only speech-to-text software has "listened" to. For each one,
press play, then pick an answer, and write what you hear in the box if you like (Japanese or a rough English
meaning are both fine). Your answers stay in this browser while you work. When done, press
<b>Copy my answers</b> and paste them into the chat.</p>
<div id="bar"><button id="copy">Copy my answers</button><span id="msg"></span></div>
""" + "".join(parts) + """
<script>
const KEY = "gatchaman-ps2-ear-review-1";
let saved = {};
try { saved = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) {}
function store() { try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch (e) {} }
document.querySelectorAll("input[type=radio], textarea").forEach(el => {
  const k = el.name;
  if (el.type === "radio") { if (saved[k] === el.value) el.checked = true; el.addEventListener("change", () => { saved[k] = el.value; store(); }); }
  else { if (saved[k]) el.value = saved[k]; el.addEventListener("input", () => { saved[k] = el.value; store(); }); }
});
document.querySelectorAll("audio").forEach(m => m.addEventListener("play", () => {
  document.querySelectorAll("audio").forEach(o => { if (o !== m) o.pause(); });
}));
document.getElementById("copy").addEventListener("click", async () => {
  const lines = [];
  document.querySelectorAll(".card").forEach(c => {
    const n = c.id.slice(1), h = c.querySelector("h2").textContent.trim();
    const a = saved["a" + n] || "(no answer)", t = (saved["t" + n] || "").trim();
    lines.push(h + ": " + a + (t ? " - " + t : ""));
  });
  const text = "Ear review answers\\n" + lines.join("\\n");
  try { await navigator.clipboard.writeText(text); document.getElementById("msg").textContent = "Copied - paste it into the chat."; }
  catch (e) { const w = window.open("", "_blank"); if (w) { w.document.body.innerText = text; } document.getElementById("msg").textContent = "Couldn't copy automatically: the answers opened in a new tab to copy by hand."; }
});
</script></body></html>"""


if __name__ == "__main__":
    sys.exit(main())
