"""O diretor: transforma um episodio (so texto) em planos de cinema.
Episodio: {"id","canal","clima","titulo","falas":[{"quem","texto","local","hora","humor","gesto","com":[...],"objeto","plano"}],"pergunta":["A: ..","B: .."],...}
 humor: neutro feliz bravo medo triste surpreso ironico    gesto: parado explica bravo medo festa triste aponta pensa (vazio = escolhido pelo humor)
 plano: close medio dupla geral objeto baixo  (vazio = o diretor escolhe, sem repetir)     quem = "narrador": ninguem mexe a boca; mostra quem esta em "com" """
import math, random, zlib
FPS = 24
HUMOR = dict(neutro=(1, 0, 0, .3, "explica"), feliz=(1, 0, .1, 1, "festa"), bravo=(1, 1, 0, -1, "bravo"), medo=(1, 0, 1, -.8, "medo"), triste=(.62, -.35, 0, -1, "triste"), surpreso=(1, 0, .9, .1, "explica"), ironico=(.62, .45, 0, .8, "pensa"))


def planos(ep, T):
    """[(nome, ini, fim)]: fala comprida vira 2 ou 3 planos, sempre cortando no comeco de uma palavra."""
    out = []; F = T["falas"]
    for i, f in enumerate(F):
        a = 0 if i == 0 else f["ini"] - .05; b = F[i + 1]["ini"] - .05 if i + 1 < len(F) else T["total"]; d = b - a; k = 1 if d < 2.7 else 2 if d < 5.2 else 3; cs = [a]
        for j in range(1, k):
            alvo = a + d * j / k; c = min((p[1] - .04 for p in f["palavras"]), key=lambda x: abs(x - alvo))
            if c - cs[-1] > .8 and b - c > .8: cs.append(c)
        cs.append(b); out += [(f"{i}_{j}", x, y) for j, (x, y) in enumerate(zip(cs, cs[1:]))]
    return [(n, round(x, 3), round(y, 3)) for n, x, y in out]


def ult_voto(ep, i, gente): return i == len(ep["falas"]) - 1 and ep["falas"][i]["quem"] == "narrador" and len(gente) == 2 and bool(ep.get("pergunta"))


def montar(ep, T, nome):
    from cenarios import CENARIOS, ELENCO, Camera, vazio, Vector, sin, cos, pi, suave
    i, j = map(int, nome.split("_")); f = ep["falas"][i]; R = random.Random(zlib.crc32(f"{ep['id']}{nome}".encode())); P = planos(ep, T); ini, fim = next((a, b) for n, a, b in P if n == nome); npl = sum(n.startswith(f"{i}_") for n, *_ in P)
    local, hora = f.get("local", ep.get("local", "praca")), f.get("hora", ep.get("hora", "")); arg = dict(semente=zlib.crc32((ep["id"] + local).encode()) % 999)
    if hora: arg["hora"] = hora
    if f.get("objeto") and local != "praca": arg["objeto"] = f["objeto"]
    if local == "praca" and ep.get("telao"): arg["telao"] = tuple(ep["telao"])
    C = CENARIOS[local](**arg); piso = C["piso"]; anda = list(C["anda"])
    if f.get("objeto") and local == "praca":
        from cenarios import holograma
        anda.append(holograma(f["objeto"], (.95 if f["quem"] != "narrador" or f.get("com") else 0, .55, 0)))
    fal = f["quem"] if f["quem"] != "narrador" else None; outros = [x for x in f.get("com", []) if x != fal]; gente = ([fal] if fal else []) + outros; gente = gente[:3] or (["robo"] if ep["canal"] == "pb" else ["pinguim"])
    dupla_par = local == "paredao" and len(gente) >= 2; esp = 1.56 if dupla_par else (1.12 if f.get("acao") else .92) if len(gente) == 2 else 1.0; atores = {}
    ordem = gente if (i + j) % 2 == 0 or dupla_par else gente[::-1]
    if dupla_par: ordem = gente[:2]
    if len(gente) == 1: xs = [0 if local != "paredao" else -.78]
    else: xs = [(q - (len(ordem) - 1) / 2) * esp for q in range(len(ordem))]
    for x, q in zip(xs, ordem):
        yy = 0 if len(ordem) == 1 or dupla_par else (-.3 if q == fal else .5) if fal else .25 * abs(x); a = ELENCO[q]((x, yy, piso), 0, 1); a.raiz.rotation_euler.z = (.34 if x < 0 else -.34) * (0 if len(ordem) == 1 else .6 if q == fal else 1) if len(ordem) <= 2 else -x * .3; atores[q] = (a, x)
    import gags
    G = []      # pancadaria (gags.py): entra em qualquer personagem que esteja em cena
    for ac in gags.lista(f):
        t0 = gags.quando(ac, T["falas"][i])
        if t0 < fim: a_, ax = atores.get(ac.get("quem", fal), next(iter(atores.values()))); ac = {"de": 1 if ax > 0 else -1 if ax < 0 else 1, **ac} if len(atores) > 1 else ac; G.append(gags.Gag(ac, t0, a_, piso))
    mostra = any(ini - .2 <= g.t0 < fim - .15 for g in G)      # o plano da pancada mostra o corpo inteiro
    foco = fal or ordem[0]; fa, fx = atores[foco]; h = fa.altura; obj = bool(f.get("objeto")); ox, oy = (.95, .55) if local == "praca" else {"gabinete": (-1.05, .7), "escola": (1.05, .5)}.get(local, (0, 0))
    tipos = ["dupla", "medio", "geral"] if len(ordem) > 1 else ["medio", "baixo", "geral"]; pl = f.get("plano") if j == 0 and f.get("plano") else None
    if not pl:
        if i == 0 and j == 0: pl = "close"                                            # o primeiro meio segundo e um rosto
        elif obj and not fal and j == 0: pl = "objeto"
        elif npl > 1 and j == npl - 1: pl = "close"
        elif i == len(ep["falas"]) - 1: pl = "voto"
        else: pl = tipos[(i + j) % len(tipos)] if not fal else ["medio", "dupla" if len(ordem) > 1 else "baixo", "close"][(i * 2 + j) % 3]
    if mostra and not f.get("plano"): pl = "geral"
    if ult_voto(ep, i, gente): pl = "voto" if j == npl - 1 else "close"; foco = gente[min(j, 1)] if pl == "close" else foco; fa, fx = atores[foco]; h = fa.altura
    larg = max(abs(x) for x in xs) + max(a.larg for a, _ in atores.values()) + .12; tam = min(1.15, max(.8, h))
    zc = piso + h
    esq = R.choice((-1, 1)); lf = max(fa.larg, .33); D0 = {"close": max(1.75 * tam, (lf + .1) / .25), "medio": max(2.75 * tam, (lf + .34) / .25), "baixo": max(2.6 * tam, (lf + .3) / .25), "dupla": 0, "geral": 0, "objeto": 2.7, "voto": 0}[pl]
    if pl in ("dupla", "geral", "voto"): D0 = max(2.9 * tam, (larg + (.3 if mostra else 0)) / .262) * (1.0 if pl == "dupla" else (1.02 if mostra else 1.22) if pl == "geral" else 1.04)
    cam = Camera(38, None); c = cam.o.data; c.dof.use_dof = True; c.dof.aperture_fstop = {"close": 1.6, "medio": 2, "objeto": 2}.get(pl, 3); al = vazio((fx, -.3, zc)); c.dof.focus_object = al
    cx = fx if pl in ("close", "medio", "baixo") else 0
    if pl == "objeto": cx = ox; al.location = (ox, oy, 1.0)
    cv = .45 * next((x for g in G for a, x in atores.values() if a is g.a), 0) if mostra else 0
    fr0 = round(ini * FPS); hum = f.get("humor", "neutro"); ab, ra, su, bo, gst = HUMOR.get(hum, HUMOR["neutro"]); gst = f.get("gesto") or gst; boca = T["boca"]; gr = bool(f.get("grito")); ult = i == len(ep["falas"]) - 1

    def anim(t, u):
        q = fr0 + t * FPS; k = min(len(boca) - 1, max(0, int(q))); b = boca[k] + (boca[min(len(boca) - 1, k + 1)] - boca[k]) * (q - int(q))
        if q / FPS > T["falas"][i]["fim"]: b = 0
        for g in anda: g(ini + t)
        for n, (a, x) in atores.items():
            pis = (math.sin((ini + t) * 1.37 + len(n) * 2.1) > .985) or ((ini + t + len(n) * .7) % 3.1 < .09); tt = ini + t
            if n == fal:
                a.gesto(tt, gst, 0, b); lx = 0 if len(ordem) == 1 else (.55 if x < 0 else -.55) * (1 if math.sin(tt * 1.1 + i) > .1 else 0); a.olhar(lx, .06 * math.sin(tt * 2), .05 if pis else ab, ra, su); a.falar(min(1.5, b * 1.45) if gr else b, bo)
            else:
                lx = max(-1, min(1, (atores[fal][1] - x) * .9)) if fal and fal in atores else .25 * math.sin(tt * .8 + x); ho = f.get("humor_com", {}).get(n, "surpreso" if hum in ("bravo", "medo", "surpreso") else "neutro"); A2 = HUMOR[ho]; a.gesto(tt + 1.3, "parado" if ho == "neutro" else A2[4], 0, 0); a.olhar(lx, .1 * math.sin(tt * .7), .05 if pis else A2[0], A2[1], A2[2]); a.falar(0, A2[3])
        for g in G: g(ini + t)
        e = u * u * (3 - 2 * u); D = D0 * (1 - .085 * e) * (1 - .1 * math.exp(-t * 7) if i == 0 and j == 0 else 1); s = esq * .16 * D * (1 - .35 * e)
        if pl == "close": p, m = (cx + s, -D, zc + .05), (cx, 0, zc - .1 * tam)
        elif pl == "medio": p, m = (cx + s, -D, zc + .02), (cx, 0, piso + h * .68)
        elif pl == "baixo": p, m = (cx + s * 1.4, -D, piso + .28), (cx, 0, piso + h * .8)
        elif pl == "objeto": p, m = (cx + s, oy - D, 1.15), (cx, oy, .92)
        elif pl == "voto": p, m = (s * .5, -D, piso + h * .95), (0, 0, piso + h * .5 + .2 * D)
        elif pl == "geral" and mostra: p, m = (s * .5 + cv, -D, piso + h * 1.0), (cv, 0, piso + h * .55)
        elif pl == "geral": p, m = (s * 1.5, -D, piso + h * 1.12 + .25 * e), (0, 0, piso + h * .72)
        else: p, m = (s, -D, piso + h * .9), (0, 0, piso + h * .62)
        if gr: z = .05 * D * (.4 + .6 * b); q1 = (ini + t) * 47; p = (p[0] + z * math.sin(q1), p[1] * (1 - .1 * suave(0, .18, t)), p[2] + z * .7 * math.sin(q1 * 1.31 + 1)); m = (m[0] + z * .6 * math.sin(q1 * .9 + 2), m[1], m[2] + z * .5 * math.cos(q1 * 1.2))
        tr = max([g.tremor(ini + t) for g in G] or [0])
        if tr: z = .045 * D * tr; q1 = (ini + t) * 61; p = (p[0] + z * math.sin(q1), p[1], p[2] + z * math.sin(q1 * 1.37 + 1)); m = (m[0] + z * .7 * math.sin(q1 * .83 + 2), m[1], m[2] + z * .7 * math.cos(q1 * 1.21))
        cam.solta(p, m, ini + t, .014)
    return anim
