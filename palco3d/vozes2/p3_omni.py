import sys, time; from pathlib import Path
import numpy as np, soundfile as sf, torch
from omnivoice import OmniVoice
from elenco2 import *
torch.set_num_threads(4); m = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cpu", dtype=torch.float32); S = Path("v"); sr = getattr(m, "sampling_rate", 24000)
for n in sys.argv[1:]:
    d, a, g = E[n]
    for t, x, rt in (("calmo", NOVAS[0], a), ("grito", NOVAS[1], g)):
        for k in (1, 2): torch.manual_seed(11 * k); b = time.time(); w = m.generate(text=x, language="pt", ref_audio=str(S / f"{n}_ref_{t}{k}.wav"), ref_text=rt); y = np.asarray(w[0], dtype=np.float32).squeeze(); sf.write(S / f"{n}_ov_{t}{k}.wav", y, sr); print(n, t, k, round(len(y) / sr, 1), "s em", round(time.time() - b, 1), flush=True)
