"""python palco3d/render.py <pasta do episodio> quadros=ini-fim|lista | previa=.5  [w= h= s= o=]   (a pasta tem ep.json, tempos.json)"""
import json, sys, time
from pathlib import Path
B = Path(__file__).resolve().parent; sys.path.insert(0, str(B))
import bpy, base, cinema, palco
D = Path(sys.argv[1]); A = dict(a.split("=") for a in sys.argv[2:]); FPS = 24; ep = json.loads((D / "ep.json").read_text(encoding="utf-8")); T = json.loads((D / "tempos.json").read_text(encoding="utf-8"))
P = [(n, round(a * FPS), round(b * FPS)) for n, a, b in palco.planos(ep, T)]; W, H, S = int(A.get("w", 720)), int(A.get("h", 1280)), int(A.get("s", 14)); saida = Path(A.get("o", "q/")); saida.mkdir(parents=True, exist_ok=True)
so = A["so"].split(",") if A.get("so") else None
if A.get("previa"): alvo = [a + int((b - a) * u) for n, a, b in P if not so or n in so for u in map(float, A["previa"].split(","))]
elif "-" in A["quadros"]: x, y = map(int, A["quadros"].split("-")); alvo = list(range(x, y))
else: alvo = [int(x) for x in A["quadros"].split(",")]
def config():
    sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = S; c.use_adaptive_sampling = True; c.adaptive_threshold = .06; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 2; c.use_light_tree = True; r.use_motion_blur = True; r.motion_blur_shutter = .5
    r.resolution_x, r.resolution_y, r.fps = W, H, FPS; r.use_persistent_data = True; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 95; sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.view_settings.exposure = .9
for n, a, b in P:
    meus = [f for f in alvo if a <= f < b]
    if not meus: continue
    t0 = time.time(); base.limpar(); config(); anim = palco.montar(ep, T, n); print("PLANO", n, a, b, f"montado em {time.time()-t0:.1f}s", flush=True); t1 = time.time()
    def mover(sc, *_): f = min(max(sc.frame_current_final, a), b - .01); anim((f - a) / FPS, min(1, (f - a) / max(1, b - a - 1)))
    bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(mover)
    for f in meus: bpy.context.scene.frame_set(f); bpy.context.scene.render.filepath = str((saida / f"{f:05d}.jpg").resolve()); bpy.ops.render.render(write_still=True)
    bpy.app.handlers.frame_change_pre.clear(); print(f"  {len(meus)} quadros, {(time.time()-t1)/len(meus):.1f}s cada", flush=True)
