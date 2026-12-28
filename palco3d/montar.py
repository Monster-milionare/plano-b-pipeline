"""python palco3d/montar.py <pasta do ep> <pasta de quadros> <saida.mp4>: cor de cinema, legenda por personagem, votacao na tela, efeitos, musica -> 1080x1920 + capa.jpg + creditos.txt"""
import json, re, subprocess, sys, wave
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
B = Path(__file__).resolve().parent; RAIZ = B.parent; sys.path[:0] = [str(B), str(RAIZ)]
import palco
from cor import Cor
D, pasta, saida = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]); FPS, W, H, SR = 24, 1080, 1920, 44100
ep = json.loads((D / "ep.json").read_text(encoding="utf-8")); T = json.loads((D / "tempos.json").read_text(encoding="utf-8")); total = T["total"]; N = round(total * FPS); FONTE = str(RAIZ / "assets" / "fontes" / "Anton-Regular.ttf"); P = palco.planos(ep, T); gel = ep["canal"] == "gel"
SOM = dict(bravo=("impacto", .2), medo=("susto", .14), surpreso=("susto", .12), feliz=("sino", .1), triste=("vento", .14), ironico=("tambor", .12))
AMB = dict(paredao=("vento", .22), confessionario=("porta", .16), porta=("sino", .12), gabinete=("telefone", 0), praca=("whoosh", .1))
def gags_lista(f): a = f.get("acao") or []; return a if isinstance(a, list) else [a]
def gags_quando(ac, x): e = ac.get("em", "fim"); return x["ini"] + .05 if e == "inicio" else x["fim"] + .12 if e == "fim" else x["ini"] + (x["fim"] - x["ini"]) * float(e)
def som():
    import sfx
    rng = np.random.default_rng(5); mix = np.zeros((int((total + 3) * SR), 2))
    def por(x, t, v, pan=.5): i = int(max(0, t) * SR); x = x[:len(mix) - i]; mix[i:i + len(x), 0] += x * v * 2 * (1 - pan); mix[i:i + len(x), 1] += x * v * 2 * pan
    ant = None
    for n, a, b in P:
        i, j = map(int, n.split("_")); f = ep["falas"][i]
        if a > 0: por(sfx.whoosh(rng), a - .16, .09 if j else .15)
        if j == 0 and f.get("grito"): por(sfx.impacto(rng), a, .34); por(sfx.susto(rng), a, .2)
        if j == 0:
            s, v = SOM.get(f.get("humor"), (None, 0)); s and por(getattr(sfx, s)(rng), a + .02, v); l = f.get("local"); s, v = AMB.get(l, (None, 0))
            if s and v and l != ant: por(getattr(sfx, s)(rng), a, v)
            ant = l
            for ac in gags_lista(f):
                t0 = gags_quando(ac, T["falas"][i]); bate = {"chinelo": .16, "panela": .16, "cai": .22}.get(ac["tipo"], .03); sm = {"voa": "whoosh", "foge": "whoosh", "pula": "passos", "treme": "susto"}.get(ac["tipo"], "impacto"); por(sfx.whoosh(rng), t0 - .05, .3); por(getattr(sfx, sm)(rng), t0 + bate, .5)
                if ac["tipo"] in ("panela",): por(sfx.sino(rng), t0 + bate, .45)
    if ep.get("pergunta"): por(sfx.tambor(rng), t_voto(), .32); por(sfx.impacto(rng), t_voto() + .05, .2)
    for c in ep.get("sons", []): por(getattr(sfx, c["som"])(rng), c["t"], c.get("vol", .3))
    p = np.abs(mix).max(); mix /= max(1, p / .9)
    with wave.open("fx.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
def t_voto():
    for f in T["falas"]:
        t = f["texto"]
        if re.search(r"\bA:|\bA,|\bA ou B\b", t): return f["ini"]
    return T["falas"][-1]["ini"]
som(); cred = ""; mus = None
try:
    import musica_real
    r = musica_real.gerar(total, [(0, total, ep.get("musica", "animada" if gel else "aventura"))], "mus.wav", seed=ep.get("semente_musica", 11))
    if r and Path("mus.wav").exists(): mus = "mus.wav"; cred = "\n".join(x[2] for x in r if len(x) > 2 and x[2])
except Exception as e: print("musica real falhou:", e)
if not mus:
    try: import musica; musica.gerar(total + 1, "misterio", "mus.wav", 3); mus = "mus.wav"
    except Exception as e: print("sem musica:", e)
Path("creditos.txt").write_text(cred, encoding="utf-8"); print("musica:", mus, cred[:80]); ent = ["-i", str(D / "voz.wav"), "-i", "fx.wav"] + (["-i", mus] if mus else [])
f = "[0]asplit=2[v][k];[1]volume=.85[e];" + ("[2]volume=.55[m0];[m0][k]sidechaincompress=threshold=.04:ratio=6:attack=20:release=350[m];[v]aformat=channel_layouts=stereo[vs];[vs][e][m]amix=3:normalize=0" if mus else "[k]anullsink;[v]aformat=channel_layouts=stereo[vs];[vs][e]amix=2:normalize=0") + f",loudnorm=I=-14:TP=-1.2:LRA=9,atrim=0:{total},afade=t=out:st={total-.35}:d=0.35,aresample=48000[o]"
subprocess.run(["ffmpeg", "-y", "-v", "error", *ent, "-filter_complex", f, "-map", "[o]", "audio.wav"], check=True)
AM, BR = (255, 206, 40), (255, 255, 255); COR_Q = dict(robo=(255, 120, 60), mae=(255, 130, 200), cientista=(150, 230, 255), entregador=(255, 190, 60), dino=(120, 240, 130), estudante=(90, 235, 255), tomate=(255, 95, 70), queijo=(150, 215, 235), ovo=(255, 205, 165), pudim=(255, 200, 90), leite=(130, 190, 255), pimenta=(255, 80, 60), brocolis=(140, 230, 110), cenoura=(255, 160, 60), pinguim=(255, 230, 120))
def blocos():
    out = []
    for fala in T["falas"]:
        feias = {w.strip(".,!?").lower() for x in re.findall(r"\{(.*?)\}", fala["texto"]) for w in x.split()}; toks = fala["texto"].replace("{", "").replace("}", "").split()
        ps = fala["palavras"]; cur = []
        for i, (w, a, b) in enumerate(ps):
            tx = toks[i] if len(toks) == len(ps) else w; tx = re.sub(r"[aeiouáéíóú]", "#", tx, count=1, flags=re.I) if w.strip(".,!?").lower() in feias else tx; cur.append((tx.strip(".,?!:").upper() + ("?" if tx.endswith("?") else "!" if tx.endswith("!") else ""), a, b, fala["quem"]))
            if len(cur) == 3 or sum(len(x[0]) for x in cur) >= 13 or tx[-1] in ".,?!:" or i == len(ps) - 1: out.append(cur); cur = []
    r = []
    for i, bl in enumerate(out): prox = out[i + 1][0][1] if i + 1 < len(out) else total; r.append((bl[0][1] - .04, min(bl[-1][2] + .35, prox - .04), bl))
    return r
_c = {}
def sprite(bl, k):
    ch = (bl[0][1], k)
    if ch not in _c:
        s = 118; ws = [x[0] for x in bl]
        while True:
            ft = ImageFont.truetype(FONTE, s); esp = s * .24; L = [ft.getlength(w) for w in ws]; tot = sum(L) + esp * (len(ws) - 1)
            if tot <= 940: break
            s -= 4
        im = Image.new("RGBA", (W, s * 2)); d = ImageDraw.Draw(im); x = (W - tot) / 2
        for i, (w, l) in enumerate(zip(ws, L)): d.text((x, s * .3), w, font=ft, fill=COR_Q.get(bl[0][3], AM) if i == k else BR, stroke_width=10, stroke_fill=(12, 10, 18)); x += l + esp
        _c[ch] = np.asarray(im)
    return _c[ch]
def colar(fr, a, y, op=1):
    al = a[:, :, 3]; ys = np.where(al.any(1))[0]; xs = np.where(al.any(0))[0]
    if not len(ys): return
    a = a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]; R_ = fr[y + ys[0]:y + ys[-1] + 1, xs[0]:xs[-1] + 1]; a = a[:R_.shape[0]]; al = a[:, :, 3:].astype(np.uint16) * int(op * 256) >> 8; R_[:] = ((R_ * (255 - al) + a[:, :, :3] * al) // 255).astype(np.uint8)
def cabe(t, m, larg=.88):
    while m > 40 and ImageFont.truetype(FONTE, m).getlength(t) > W * larg: m -= 2
    return m
def cartaz(linhas, alt=520):
    im = Image.new("RGBA", (W, alt)); d = ImageDraw.Draw(im); y = 10
    for t, cor, s in linhas: s = cabe(t, s); ft = ImageFont.truetype(FONTE, s); d.text(((W - ft.getlength(t)) / 2, y), t, font=ft, fill=tuple(cor), stroke_width=11, stroke_fill=(12, 10, 18)); y += int(s * 1.3)
    return np.asarray(im)
def selo(t):
    ft = ImageFont.truetype(FONTE, 46); l = ft.getlength(t); im = Image.new("RGBA", (W, 110)); d = ImageDraw.Draw(im); x = (W - l) / 2; d.rounded_rectangle((x - 34, 8, x + l + 34, 92), 42, fill=(12, 10, 22, 215), outline=(255, 206, 40, 255), width=4); d.text((x, 19), t, font=ft, fill=(255, 255, 255)); return np.asarray(im)
BL = blocos(); COR = Cor(W, H, ep.get("clima", "padrao")); pg = ep.get("pergunta"); chama = ep.get("chama", "COMENTA E SEGUE: O RESULTADO VEM AÍ"); VOTO = cartaz([(pg[0], AM, 104), (pg[1], (120, 225, 255), 104), (chama, BR, 58)]) if pg else None; FINAL = None if pg else cartaz([(ep.get("chama", "SEGUE PRA PRÓXIMA BRONCA"), AM, 84)]); TV = t_voto() if pg else total - 1.7; SELO = selo(ep["selo"]) if ep.get("selo") else None
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "audio.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(saida)], stdin=subprocess.PIPE)
falta = 0; ult = None
for i in range(N):
    im = cv2.imread(str(pasta / f"{i:05d}.jpg"))
    if im is None: falta += 1; im = ult
    if im is None: im = np.zeros((1280, 720, 3), np.uint8)
    ult = im; fr = COR(cv2.cvtColor(cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4), cv2.COLOR_BGR2RGB)); t = i / FPS
    for a, b, bl in BL:
        if a <= t < b: k = max([j for j, x in enumerate(bl) if x[1] - .03 <= t] or [0]); colar(fr, sprite(bl, k), 1330, min(1, (t - a) / .06 + .4))
    if SELO is not None and .25 < t < min(5, TV): colar(fr, SELO, 150, min(1, (t - .25) / .2))
    if t > TV: colar(fr, VOTO if pg else FINAL, 210, min(1, (t - TV) / .2))
    p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait(); print("quadros:", N, "faltando:", falta)
if falta > 8: raise SystemExit("faltam quadros demais")
k = ep.get("capa") or min(N - 1, 20); q = cv2.imread(str(pasta / f"{k:05d}.jpg")); fr = COR(cv2.cvtColor(cv2.resize(q, (W, H), interpolation=cv2.INTER_LANCZOS4), cv2.COLOR_BGR2RGB)); colar(fr, cartaz(ep.get("capa_texto") or [(ep["titulo"].upper(), AM, 120)]), 1260); Image.fromarray(fr).save("capa.jpg", quality=90)
