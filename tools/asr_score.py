"""Run with work/asr/venv: work/asr/venv/Scripts/python.exe -X utf8 tools/asr_score.py MODEL [MODEL...]
How well each candidate sentence fits a clip, per model: average log-probability per token of the
candidate text given the audio (higher = better fit; compare candidates within one clip and model)."""
import os, sys
os.environ["HF_HOME"] = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work", "asr", "hf")
import torch, librosa
from transformers import WhisperForConditionalGeneration, WhisperProcessor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANDS = {
 "SE250": ["ニュースか!", "にゅーすか!", "逃がすか!", "にがすか!", "のがすか!", "ぬかったか!", "させるか!"],
 "SE433": ["ジュン、ひくいりゅうだ!", "ジュン、ふくりゅうだ!", "ジュン、ひくりゅうだ!", "ジュン、でばんだ!", "ジュン、いくぞ!"],
 "SE224": ["はやくかえるんだよ。", "はやくにげろ!", "はやくいきましょう!", "はやく、にんじゃたいを!", "はやく、かがくにんじゃたい!"],
 "SE112": ["らじゃー!", "らでぃあ!", "らんじゃー!"],
 "SE503": ["あてんしょんぷりーず。", "おまちしております。"],
}
for name in sys.argv[1:]:
    proc = WhisperProcessor.from_pretrained(name)
    model = WhisperForConditionalGeneration.from_pretrained(name, torch_dtype=torch.float32).eval()
    pre = proc.tokenizer.convert_tokens_to_ids(["<|startoftranscript|>", "<|ja|>", "<|transcribe|>", "<|notimestamps|>"])
    print("==", name)
    for clip, cands in CANDS.items():
        y, _ = librosa.load(os.path.join(ROOT, "work", "audio", "SE", clip + ".wav"), sr=16000, mono=True)
        feat = proc(y, sampling_rate=16000, return_tensors="pt").input_features
        res = []
        for c in cands:
            ids = pre + proc.tokenizer.encode(c, add_special_tokens=False) + [proc.tokenizer.eos_token_id]
            t = torch.tensor([ids])
            with torch.no_grad():
                lg = model(input_features=feat, decoder_input_ids=t[:, :-1]).logits.log_softmax(-1)
            lp = lg[0, 3:].gather(-1, t[0, 4:, None]).squeeze(-1)
            res.append((lp.mean().item(), c))
        res.sort(reverse=True)
        print(clip, "  ".join("%s %.2f" % (c, s) for s, c in res), flush=True)
