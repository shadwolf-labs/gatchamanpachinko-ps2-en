"""Run with work/asr/venv (torch CPU + transformers): work/asr/venv/Scripts/python.exe -X utf8 tools/asr_hf.py MODEL CLIP,CLIP
Run Hugging Face Whisper-family models (anime-whisper, kotoba-whisper) on the review clips (CPU)."""
import os, sys, json, glob
os.environ["HF_HOME"] = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work", "asr", "hf")
import torch, librosa
from transformers import pipeline
CLIPS = sys.argv[2].split(",")
model = sys.argv[1]
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work", "asr", "rehear", model.split("/")[-1])
os.makedirs(out, exist_ok=True)
kw = dict(language="Japanese", task="transcribe")
if "anime" in model:
    kw = dict(language="Japanese", do_sample=False, num_beams=5, no_repeat_ngram_size=5, max_new_tokens=64)
p = pipeline("automatic-speech-recognition", model=model, device="cpu", torch_dtype=torch.float32)
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for c in CLIPS:
    y, _ = librosa.load(os.path.join(root, "work", "audio", "SE", c + ".wav"), sr=16000, mono=True)
    t = p(y, generate_kwargs=kw)["text"].strip()
    open(os.path.join(out, c + ".txt"), "w", encoding="utf-8").write(t + "\n")
    print(c, t, flush=True)
