import os, sys, time; from pathlib import Path
import torch, torchaudio
from huggingface_hub import hf_hub_download as H
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from elenco2 import *
torch.set_num_threads(4); D = Path("cb"); D.mkdir(exist_ok=True); R, P = "ResembleAI/chatterbox", "ResembleAI/Chatterbox-Multilingual-pt-br"
def liga(repo, arq, nome):
    q = D / nome; q.unlink(missing_ok=True); os.symlink(H(repo, arq), q)
for a in ("ve.pt", "conds.pt", "Cangjie5_TC.json", "grapheme_mtl_merged_expanded_v1.json", "s3gen.pt"): liga(R, a, a)
liga(P, "t3_pt_br.safetensors", "t3_mtl23ls_v2.safetensors")
try: liga(P, "s3gen_v3.pt", "s3gen.pt"); m = ChatterboxMultilingualTTS.from_local(D, "cpu"); print("s3gen v3 ok")
except Exception as e: print("s3gen v3 nao carregou:", str(e)[:300]); liga(R, "s3gen.pt", "s3gen.pt"); m = ChatterboxMultilingualTTS.from_local(D, "cpu")
S = Path("v")
for n in sys.argv[1:]:
    for t, x, ex, cf, tp in (("calmo", NOVAS[0], .6, .4, .8), ("grito", NOVAS[1], 1.2, .3, .9)):
        for k in (1, 2): torch.manual_seed(11 * k); a = time.time(); w = m.generate(x, language_id="pt", audio_prompt_path=str(S / f"{n}_ref_{t}{k}.wav"), exaggeration=ex, cfg_weight=cf, temperature=tp); torchaudio.save(str(S / f"{n}_cb_{t}{k}.wav"), w, m.sr); print(n, t, k, round(w.shape[-1] / m.sr, 1), "s em", round(time.time() - a, 1), flush=True)
