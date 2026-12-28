import sys; from pathlib import Path
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
from elenco2 import *
S = Path("v"); S.mkdir(exist_ok=True); torch.set_num_threads(4); m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
for n in sys.argv[1:]:
    d, a, g = E[n]
    for t, x, extra in (("calmo", a, ""), ("grito", g, GR)):
        for k in (1, 2): torch.manual_seed(500 + 91 * k + len(n)); w, sr = m.generate_voice_design(text=x, language="Portuguese", instruct=d + extra + BR, max_new_tokens=220); sf.write(S / f"{n}_ref_{t}{k}.wav", np.asarray(w[0], dtype=np.float32), sr); print(n, t, k, len(w[0]) / sr, flush=True)
