import sys, json, re, difflib, unicodedata; from pathlib import Path
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
from elenco3 import *
S = Path("v"); S.mkdir(exist_ok=True); T = Path("t"); T.mkdir(exist_ok=True); torch.set_num_threads(4); n = sys.argv[1]; G, dc, dg, fc, fg = E[n]
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32); C = []
for t, x, d, K in (("calmo", fc, dc, 4), ("grito", fg, dg, 6)):
    for k in range(1, K + 1): torch.manual_seed(900 + 77 * k + len(n)); w, sr = m.generate_voice_design(text=x, language="Portuguese", instruct=d + BR, max_new_tokens=200, temperature=.8 if k % 2 else .95); f = T / f"{t}{k}.wav"; sf.write(f, np.asarray(w[0], dtype=np.float32), sr); C.append((t, k, str(f), x)); print(t, k, round(len(w[0]) / sr, 1), flush=True)
del m
N = lambda s: re.sub(r"[^a-z ]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()).split()
def x16(f): x, sr = sf.read(f, dtype="float32"); return np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype(np.float32)
from faster_whisper import WhisperModel
W = WhisperModel("small", device="cpu", compute_type="int8")
def clareza(f, alvo): g, _ = W.transcribe(x16(f), language="pt", beam_size=3); txt = " ".join(z.text for z in g); return difflib.SequenceMatcher(None, N(alvo), N(txt)).ratio(), txt.strip()
try:
    from transformers import AutoFeatureExtractor, AutoModelForAudioClassification
    nm = "alefiury/wav2vec2-large-xlsr-53-gender-recognition-librispeech"; fe, gm = AutoFeatureExtractor.from_pretrained(nm), AutoModelForAudioClassification.from_pretrained(nm).eval()
    def genero(f):
        with torch.no_grad(): p = torch.softmax(gm(**fe(x16(f), sampling_rate=16000, return_tensors="pt")).logits[0], -1)
        L = {gm.config.id2label[i].lower(): float(p[i]) for i in range(len(p))}; return next(v for k, v in L.items() if k == G or k.startswith(G[0]))
except Exception as e:
    print("sem juiz de genero", e); genero = lambda f: .5
try:
    from resemblyzer import VoiceEncoder
    ve = VoiceEncoder("cpu", verbose=False); emb = lambda f: ve.embed_utterance(x16(f))
except Exception as e:
    print("sem juiz de timbre", e); emb = lambda f: np.ones(4) / 2
R = {}
for t, k, f, x in C: q, txt = clareza(f, x); R[f] = dict(t=t, k=k, clareza=round(q, 2), genero=round(genero(f), 2), txt=txt[:140])
c = max((f for f in R if R[f]["t"] == "calmo"), key=lambda f: R[f]["clareza"] + 1.2 * R[f]["genero"]); e0 = emb(c)
for f in R: R[f]["timbre"] = round(float(np.dot(e0, emb(f))), 2)
g = max((f for f in R if R[f]["t"] == "grito"), key=lambda f: R[f]["clareza"] + 1.2 * R[f]["genero"] + R[f]["timbre"])
for t, f in (("calmo", c), ("grito", g)): y, sr = sf.read(f); sf.write(S / f"{n}_ref_{t}.wav", y, sr)
(S / f"{n}_juiz.json").write_text(json.dumps(dict(calmo=c, grito=g, tudo=R), ensure_ascii=False, indent=1), encoding="utf-8"); print(json.dumps(R, ensure_ascii=False, indent=1))
