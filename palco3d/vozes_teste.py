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
from faster_whisper import WhisperModel
import difflib, re
W = WhisperModel("small", device="cpu", compute_type="int8"); L = lambda s: re.findall(r"\w+", s.lower())
for r in R: g, i = W.transcribe(str(S / f"{r['n']}.wav"), beam_size=3); r["ouvido"] = " ".join(z.text for z in g).strip(); r["lingua"] = i.language; r["clareza"] = round(difflib.SequenceMatcher(None, L(r["texto"]), L(r["ouvido"])).ratio(), 2)
(S / f"{sys.argv[2]}.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8"); print(json.dumps(R, ensure_ascii=False, indent=1))
