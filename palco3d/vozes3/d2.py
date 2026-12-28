"""O grito escolhido ganha o timbre da voz calma (conversao de voz)."""
import sys, torch, soundfile as sf
from chatterbox.vc import ChatterboxVC
n = sys.argv[1]; m = ChatterboxVC.from_pretrained("cpu"); w = m.generate(f"v/{n}_ref_grito.wav", target_voice_path=f"v/{n}_ref_calmo.wav"); sf.write(f"v/{n}_ref_gritovc.wav", w.squeeze().detach().cpu().numpy(), m.sr); print("ok", w.shape)
