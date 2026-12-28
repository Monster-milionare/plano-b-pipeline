import sys; from pathlib import Path
import numpy as np, soundfile as sf, torch
from omnivoice import OmniVoice
from elenco3 import *
torch.set_num_threads(4); m = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cpu", dtype=torch.float32); sr = getattr(m, "sampling_rate", 24000); n = sys.argv[1]; _, _, _, a, g = E[n]
for t, x, rt in (("calmo", NOVAS[0], a), ("grito", NOVAS[1], g), ("gritovc", NOVAS[1], g)):
    r = Path(f"v/{n}_ref_{t}.wav")
    if not r.exists(): continue
    for k in (1, 2): torch.manual_seed(11 * k); w = m.generate(text=x, language="pt", ref_audio=str(r), ref_text=rt); y = np.asarray(w[0], dtype=np.float32).squeeze(); sf.write(f"v/{n}_ov_{t}{k}.wav", y, sr); print(n, t, k, round(len(y) / sr, 1), flush=True)
