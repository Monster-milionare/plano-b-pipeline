import json, sys; from pathlib import Path
import numpy as np, soundfile as sf, torch
from huggingface_hub import hf_hub_download
from transformers import Wav2Vec2ForCTC
MF = "facebook/wav2vec2-lv-60-espeak-cv-ft"; F = Wav2Vec2ForCTC.from_pretrained(MF).eval(); V = {i: t for t, i in json.load(open(hf_hub_download(MF, "vocab.json"))).items()}; R = {}
for p in sorted(Path("v").glob("*.wav")):
    x, sr = sf.read(p, dtype="float32"); x = x if x.ndim == 1 else x.mean(1); y = np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype(np.float32); y = (y - y.mean()) / (y.std() + 1e-6)
    with torch.no_grad(): ids = F(torch.tensor(y)[None]).logits[0].argmax(-1).tolist()
    o = []; u = None
    for i in ids:
        if i != u and not V[i].startswith("<"): o.append(V[i])
        u = i
    R[p.stem] = " ".join(o); print(p.stem, R[p.stem], flush=True)
from faster_whisper import WhisperModel
W = WhisperModel("small", device="cpu", compute_type="int8")
for p in sorted(Path("v").glob("*.wav")):
    x, sr = sf.read(p, dtype="float32"); x = x if x.ndim == 1 else x.mean(1); y = np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype(np.float32); g, _ = W.transcribe(y, language="pt", beam_size=3); R[p.stem] = [R[p.stem], " ".join(z.text for z in g).strip(), round(len(x) / sr, 1)]
Path(f"v/{sys.argv[1]}.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
