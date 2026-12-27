"""Pecas prontas (alem de base.py): Cobra, cobra_s, Labareda, campo, fumaca, homem, tocha, menina."""
from base import *

LUA = (.42, .6, 1); QUENTE = (1, .5, .2)


class Cobra:
    """Cobra de fogo. caminho(s) -> ponto do corpo a s metros do pescoco; por(...) atualiza tudo."""

    def __init__(s, comp=6, n=26, r=.26, luz_en=60, semente=2):
        s.comp, s.n, s.r = comp, n, r; R = random.Random(semente); s.R = R
        s.mc = mat("cobra", (.62, .085, .012), .42, emis=.16, bump=.7, escala=16, cor2=(.9, .3, .03)); s.mb = mat("cobrab", (.95, .5, .08), .5, emis=.2)
        s.corpo = tubo(s.mc, [(0, i * .1, 0) for i in range(n)], [r * s._perfil(i / (n - 1)) for i in range(n)], res=10); s.corpo.data.resolution_u = 4
        s.cab = vazio(); C = s.cab
        bola(s.mc, (0, 0, .03), (.36, .44, .28), pai=C, seg=48); bola(s.mc, (0, -.36, -.03), (.27, .33, .17), pai=C, seg=48)
        s.mand = vazio((0, .05, -.1), C); bola(s.mb, (0, -.36, -.04), (.235, .33, .075), pai=s.mand, seg=40); bola(mat("boca", (.09, .012, .012), .5), (0, -.33, -.0), (.2, .3, .06), pai=s.mand, seg=32)
        li = mat("lingua", (.5, .02, .05), .4); s.ling = vazio((0, -.62, 0), s.mand); tubo(li, [(0, .1, 0), (0, -.1, .01), (0, -.2, .03)], [.022, .02, .014], s.ling, 4)
        for k in (-1, 1): tubo(li, [(0, -.19, .03), (k * .03, -.27, .05), (k * .07, -.33, .04)], [.013, .01, .003], s.ling, 4)
        d = mat("branco", (.92, .9, .86), .18); pre = mat("preto", (.004,) * 3, .1); br = mat("brilho", (1, 1, 1), .1, emis=2.5); s.iri = mat("irisb", (1, .78, .06), .2, emis=.75); s.olhos = []; s.palp = []
        for k in (-1, 1):
            gota(d, (k * .13, -.6, -.09), (.026, .022, .13), (pi, 0, 0), C); bola(pre, (k * .09, -.665, .03), (.026, .02, .018), pai=C, seg=12)
            o = vazio((k * .215, -.23, .165), C); o.rotation_euler = (0, 0, k * .42); s.olhos.append(o); bola(s.iri, (0, 0, 0), (.115, .085, .125), pai=o); bola(pre, (0, -.072, 0), (.026, .02, .088), pai=o); bola(br, (-.035, -.083, .045), .016, pai=o, seg=12)
            p = vazio((k * .215, -.25, .29), C); s.palp.append(p); tubo(s.mc, [(-.13, 0, 0), (0, -.05, .025), (.13, 0, 0)], [.035, .05, .035], p)
        s.fogo = [];  m = mat_fogo()
        for i in range(34):                                   # crista da cabeca
            a = R.uniform(-1.25, 1.25); y = R.uniform(-.08, .4); o = gota(m, (.31 * sin(a), y, .03 + .24 * cos(a)), 1, pai=C); s.fogo.append((o, None, Vector((sin(a) * .8, .75, cos(a) * .9 + .3)), R.uniform(.24, .46), R.uniform(.05, .085), R.uniform(0, 9), R.uniform(5, 9)))
        for i in range(74):                                   # crina do corpo
            q = .02 + .93 * i / 74; o = gota(m, (0, 0, 0), 1); s.fogo.append((o, q, R.uniform(-.75, .75), R.uniform(.22, .42) * (1 - .55 * q), R.uniform(.045, .08) * (1 - .4 * q), R.uniform(0, 9), R.uniform(5, 9)))
        s.mo = mat("olhinho", (1, .85, .2), .3, emis=1.6); s.luzes = []
        for i in range(26):                                   # os olhos que ela comeu, brilhando por dentro
            q = .05 + .82 * i / 26; k = (-1, 1)[i % 2]; e = vazio(); bola(s.mo, (0, 0, 0), (.036, .036, .043), pai=e, seg=14); bola(pre, (0, 0, 0), (.013, .046, .03), pai=e, seg=10); s.luzes.append((e, q, k * R.uniform(1.15, 1.6), R.uniform(0, 9)))
        s.lz = [luz("POINT", (0, 0, 0), luz_en, (1, .42, .1), .3) for _ in range(3)]; s.en = luz_en

    @staticmethod
    def _perfil(u): return (.78 + .5 * suave(0, .22, u)) * (1 - suave(.45, 1, u) * .97)

    def por(s, t, caminho, frente, vida=1, boca=.1, abre=1, raiva=.5, inclina=0, acende=1):
        P = [Vector(caminho(s.comp * i / (s.n - 1), t)) for i in range(s.n)]
        for p, c in zip(s.corpo.data.splines[0].points, P): p.co = (*c, 1)
        s.cab.location = P[0]; d = Vector(frente); s.cab.rotation_euler = (d.normalized().to_track_quat("-Y", "Z")).to_euler(); s.cab.rotation_euler.rotate_axis("Y", inclina)
        s.mand.rotation_euler.x = -boca if False else boca; s.ling.scale = (1, .001 + max(0, sin(t * 2.6)) ** 3 * 1.1, 1)
        for o, p, k in zip(s.olhos, s.palp, (-1, 1)): o.scale = (1, 1, max(.05, abre)); p.location.z = .29 - .13 * (1 - min(1, abre)) - .035 * raiva; p.rotation_euler = (0, k * .5 * raiva, 0)
        def no(q): x = q * (s.n - 1); i = min(s.n - 2, int(x)); return P[i].lerp(P[i + 1], x - i), (P[i + 1] - P[i]).normalized()
        for o, q, d, alt, g, f, v in s.fogo:
            vv = vida
            if q is not None:
                c, tg = no(q); lado = tg.cross(Vector((0, 0, 1))); lado = lado.normalized() if lado.length > .05 else Vector((1, 0, 0)); cima = lado.cross(tg).normalized(); rr = s.r * s._perfil(q) * .85; n = (cima * cos(d) + lado * sin(d)); o.location = c + n * rr; d = n * .8 + tg * .9 + Vector((0, 0, .5)); vv = vida * suave(q - .12, q, acende * 1.12)
            d = d + Vector((.2 * sin(t * v + f), .15 * sin(t * v * .8 + f * 2), 0)); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.scale = (g * (.4 + .6 * vv), g * (.4 + .6 * vv), max(.004, alt * vv * (1 + .25 * sin(t * v * 1.3 + f)))) if vv > .02 else (.001,) * 3
        for e, q, a, f in s.luzes:
            c, tg = no(q); lado = tg.cross(Vector((0, 0, 1))); lado = lado.normalized() if lado.length > .05 else Vector((1, 0, 0)); cima = lado.cross(tg).normalized(); n = cima * cos(a) + lado * sin(a); e.location = c + n * s.r * s._perfil(q) * .97; e.rotation_euler = n.to_track_quat("-Y", "Z").to_euler(); k = suave(q - .1, q, acende * 1.1) * (0 if sin(t * 1.3 + f) > .97 else 1); e.scale = (1, 1, max(.02, k)) if k > 0 else (.001,) * 3
        fl = 1 + .12 * sin(t * 13) + .08 * sin(t * 23.7)
        for l, q in zip(s.lz, (0, .3, .6)): c, _ = no(q); l.location = c + Vector((0, -.35 if q == 0 else 0, .75)); l.data.energy = s.en * (.3 if q == 0 else .5) * fl * vida * suave(q - .1, q + .02, acende * 1.1)
        b = next(x for x in s.mc.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Emission Strength"].default_value = .02 + .15 * vida * acende


def cobra_s(h=1.5, amp=.55, y0=0, sobe=1.6, vel=1.6, dx=0):
    """Corpo erguido na frente que desce e serpenteia para tras."""
    def f(s, t):
        z = .2 + (h - .2) * (1 - suave(0, sobe, s)); k = suave(.3, sobe + .6, s); return (dx + amp * k * sin(s * 1.5 - t * vel) + .05 * sin(t * 1.3) * (1 - k), y0 + .25 * sin(min(s, sobe) / sobe * pi) * .9 + max(0, s - sobe * .6) * .82, z + .03 * sin(t * 1.9) * (1 - k))
    return f


class Labareda:
    def __init__(s, pts, semente=5, en=70):
        R = random.Random(semente); m = mat_fogo(); s.l = []
        for x, y, h in pts:
            for i in range(9): o = gota(m, (x + R.uniform(-.2, .2), y + R.uniform(-.2, .2), altura(x, y) - .03), 1); s.l.append((o, h * R.uniform(.45, 1.1), R.uniform(.07, .14) * h ** .5, R.uniform(0, 9), R.uniform(5, 9), x, y))
        cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts); s.luz = luz("POINT", (cx, cy - .3, .9), en, (1, .4, .08), .5); s.en = en

    def arde(s, t, vida=lambda x, y: 1, puxa=None):
        tot = 0
        for o, h, g, f, v, x, y in s.l:
            k = max(0, vida(x, y)); tot += k; d = Vector((.22 * sin(t * v + f), .15 * sin(t * v * .8 + f), 1))
            if puxa: d += (Vector(puxa) - Vector((x, y, .3))).normalized() * 1.6 * (1 - k)
            o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.scale = (g * (.4 + .6 * k), g * (.4 + .6 * k), h * k * (1 + .28 * sin(t * v * 1.4 + f))) if k > .02 else (.001,) * 3
        s.luz.data.energy = s.en * tot / len(s.l) * (1 + .15 * sin(t * 15))


def campo(semente, livre=1.0, nev=((.02, .045, .085), .035), forca=1.4, estrelas=True, tufos=620, morros=True):
    r = random.Random(semente); NEVOA.update(cor=nev[0], k=nev[1]); chao((.07, .05, .02), (.05, .1, .025)); w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    bg = next(q for q in w.node_tree.nodes if q.type == "BACKGROUND"); cinema.degrade(tuple(min(1, 1.3 * c) for c in nev[0]), tuple(.45 * c for c in nev[0]), forca)
    g1 = mat("capim", (.06, .1, .02), .7, cor2=(.16, .19, .04), escala=5); g2 = mat("capim2", (.13, .11, .035), .7, cor2=(.26, .2, .07), escala=5)
    for i in range(tufos):
        x, y = r.uniform(-4.5, 4.5), r.uniform(-3.4, 8); d = abs(x) - livre * (1 if y < 1.5 else .5)
        if d < 0 and r.random() > .12: continue
        e = r.uniform(.5, 1.1) * (1 if d > 0 else .4)
        for j in range(3): folha(r.choice((g1, g2)), (x, y, altura(x, y) - .01), (.16 * e, .32 * e, 1.7 * e), (r.uniform(.6, 1.15), 0, r.uniform(0, 6.28)))
    if morros:
        m = mat("morro", (.02, .05, .035), 1)
        for x, y, q in ((-9, 22, 5), (1, 26, 4.2), (9, 21, 5.5)): bola(m, (x, y, -1.6), (q * 1.7, 3, q), seg=32)
    for x, y in ((-3.6, 9), (3.9, 7.5), (1.7, 12), (-6, 12)): arvore(x, y, r.uniform(.2, .32), 4.2, r, False); [bola(mat("copa", (.02, .07, .025), .9, bump=1, escala=3, cor2=(.04, .12, .04)), (x + r.uniform(-1, 1), y + r.uniform(-.5, .5), 4 + r.uniform(-.4, .7)), r.uniform(.7, 1.15), seg=20) for _ in range(5)]
    if estrelas:
        m = mat("estrela", (.9, .95, 1), 1, emis=1.2, nevoa=False)
        for i in range(70): bola(m, (r.uniform(-14, 14), 32, r.uniform(4, 20)), r.uniform(.025, .07), seg=6)
    return r


def fumaca(n, caixa_, cor=(.2, .13, .1), semente=3, op=.34):
    m = bpy.data.materials.new("fum"); m.use_nodes = True; N, l = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new("ShaderNodeOutputMaterial"); lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5
    s = N.new("ShaderNodeMath"); s.operation = "SUBTRACT"; s.inputs[0].default_value = 1; p = N.new("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = 2.4; q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = op
    e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = (*cor, 1); tr = N.new("ShaderNodeBsdfTransparent"); x = N.new("ShaderNodeMixShader"); l.new(lw.outputs["Facing"], s.inputs[1]); l.new(s.outputs[0], p.inputs[0]); l.new(p.outputs[0], q.inputs[0]); l.new(q.outputs[0], x.inputs[0]); l.new(tr.outputs[0], x.inputs[1]); l.new(e.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0])
    R = random.Random(semente); L = []; a, b, c, d, z0, z1 = caixa_
    for i in range(n): v = (R.uniform(a, b), R.uniform(c, d), R.uniform(z0, z1)); L.append((bola(m, v, 1, seg=24), v, R.uniform(.5, 1.1), R.uniform(0, 9)))
    def anda(t):
        for o, v, r, f in L: k = (t * .12 + f) % 1; o.location = (v[0] + .5 * sin(f) * k + .15 * t * cos(f), v[1], v[2] + .5 * k); o.scale = (r * (1 + .3 * k),) * 3
    return anda


def homem(loc, giro=0):
    g = Gente(loc, giro, 1.42, pele=(.55, .3, .2), roupa=(.42, .06, .05), calca=(.05, .06, .11), cabeca=.74, descalco=False, corpo=1.12, nome="hom", sobr=(.05, .03, .015)); g.orelhas()
    m = mat("bone", (.09, .1, .12), .8); bola(m, (0, .05, .2), (.375, .34, .24), pai=g.cab); disco(m, (0, -.33, .285), (.23, .2, .022), (.1, 0, 0), g.cab)
    for k in (-1, 1): bola(mat("bigode", (.05, .03, .015), .9), (k * .06, -.335, -.13), (.075, .03, .024), (0, k * .3, 0), g.cab)
    return g


def tocha(pai, loc=(0, 0, -.05), en=55):
    e = vazio(loc, pai); tubo(mat("madeira", (.12, .055, .025), .5), [(0, 0, -.2), (0, 0, .42)], [.026, .03], e); m = mat_fogo(); L = [(gota(m, (.025 * cos(i), .025 * sin(i), .38), 1, pai=e), i * 1.7) for i in range(8)]; l = luz("POINT", (0, -.05, .62), en, (1, .45, .12), .1, pai=e)
    def arde(t):
        for o, f in L: o.rotation_euler = (.25 * sin(t * 7 + f), .25 * cos(t * 6 + f), 0); o.scale = (.065, .065, .24 * (1 + .3 * sin(t * 9 + f)))
        l.data.energy = en * (1 + .15 * sin(t * 17))
    return e, arde


def menina(loc=(0, 0, 0), giro=0, esc=1):
    g = Gente(loc, giro, esc, pele=(.5, .25, .13), roupa=(.8, .3, .36), calca=(.5, .25, .13), nome="mna"); g.orelhas(); cor = (.05, .02, .01); m = mat("mnacab", cor, .6)
    bola(m, (0, .06, .1), (.4, .355, .33), pai=g.cab, seg=40); [bola(m, (.345 * sin(a), .02 - .325 * cos(a), .245 + .02 * cos(3 * a)), (.095, .05, .1), (0, -.5 * a, a), g.cab, 18) for a in (-1.15, -.78, -.4, 0, .4, .78, 1.15)]
    s = mat("mnapano", (.8, .3, .36), .9, bump=.35, escala=30); tubo(s, [(0, 0, .1), (0, 0, -.06), (0, 0, -.24)], [.19, .23, .3], g.corpo, 10)
    for k in (-1, 1):
        for i in range(5): bola(m, (k * (.37 + .012 * i), .06, -.02 - i * .085), .062 - .004 * i, pai=g.cab, seg=14)
        bola(mat("laco", (.95, .75, .1), .6), (k * .42, .06, -.44), (.05, .03, .035), pai=g.cab, seg=12)
    ci = mat("cilio", (.03, .012, .008), .7); g.lid = []
    for k in (-1, 1): e = vazio((k * .145, -.262, .035), g.cab); bola(g.pele, (0, 0, 0), (.108, .068, .112), pai=e); tubo(ci, [(-.085, -.05, -.02), (0, -.082, -.05), (.085, -.05, -.02)], [.006, .012, .006], e, 3); g.lid.append(e)
    def olho(i, a):         # a=0 fechado, 1 aberto
        g.olhos[i].scale = (1, 1, a) if a > .08 else (.001,) * 3; g.lid[i].scale = (1, 1, 1) if a <= .08 else (.001,) * 3
    g.olho = olho; olho(0, 0); olho(1, 0); return g


