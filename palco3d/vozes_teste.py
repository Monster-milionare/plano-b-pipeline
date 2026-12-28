"""python palco3d/vozes_teste.py <saida> <nome> [nome...]: inventa a voz de cada personagem e grava 2 opcoes da frase de referencia."""
import json, sys, time
from pathlib import Path
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
from elenco_vozes import BR, ELENCO
S = Path(sys.argv[1]); S.mkdir(parents=True, exist_ok=True); torch.set_num_threads(4)
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32); R = []
for n in sys.argv[2:]:
    d, t = ELENCO[n]
    for k in (1, 2):
        torch.manual_seed(k * 101 + len(n)); a = time.time(); w, sr = m.generate_voice_design(text=t, language="Portuguese", instruct=d + BR, max_new_tokens=400); x = np.asarray(w[0], dtype=np.float32); sf.write(S / f"{n}_{k}.wav", x, sr); R.append(dict(n=f"{n}_{k}", dur=round(len(x) / sr, 1), levou=round(time.time() - a, 1), texto=t)); print(R[-1], flush=True)
del m
# a amostra 1 vira a voz do personagem e fala uma frase nova (mesmo caminho que os videos usam)
import re, difflib, shutil
import voz_ia
V = Path(__file__).resolve().parent / "vozes"; V.mkdir(exist_ok=True); voz_ia.PASTA = V; L = lambda s: re.findall(r"\w+", s.lower())
_, W = voz_ia._motor()
def ouvir(p):
    x, sr = sf.read(p, dtype="float32"); x = x if x.ndim == 1 else x.mean(1); y = np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype(np.float32); g, i = W.transcribe(y, language="pt", beam_size=3); return " ".join(z.text for z in g).strip()
for r in R:
    r["ouvido"] = ouvir(S / f"{r['n']}.wav"); r["clareza"] = round(difflib.SequenceMatcher(None, L(r["texto"]), L(r["ouvido"])).ratio(), 2)
for n in sys.argv[2:]:
    b = max((r for r in R if r["n"][:-2] == n), key=lambda r: r["clareza"]); shutil.copy(S / f"{b['n']}.wav", V / f"{n}.mp3"); (V / f"{n}.txt").write_text(ELENCO[n][1], encoding="utf-8")
    a = time.time(); t = "Que {porra} é essa? Você não vai acreditar no que aconteceu hoje!"; P = voz_ia.falar(t, n, S / f"{n}_nova.mp3", 1.06); R.append(dict(n=f"{n}_nova", texto=t, levou=round(time.time() - a, 1), palavras=P))
(S / f"{sys.argv[2]}.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8"); print(json.dumps(R, ensure_ascii=False, indent=1))
