"""Cenarios do palco 3D. Cada um monta tudo e devolve dict(piso=z, anda=[f(t)], fundo_y=...). Os atores ficam em volta de (0,0), camera em -Y."""
from atores import *
from base import _por, _malha, _nevoa
from atores import _molda


def vidro_janela(nome, cor, luzes, f=1.2, esc=(5, 9), semente=0):
    """Parede de predio com janelas acesas (ruido + tijolo)."""
    if nome in base_mats(): return base_mats()[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*cor, 1); b.inputs["Roughness"].default_value = .22; b.inputs["Specular IOR Level"].default_value = .7
    tc = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); c = n.new("ShaderNodeCombineXYZ"); l.new(tc.outputs["Object"], s.inputs[0]); a = n.new("ShaderNodeMath"); a.operation = "ADD"; l.new(s.outputs["X"], a.inputs[0]); l.new(s.outputs["Y"], a.inputs[1]); l.new(a.outputs[0], c.inputs[0]); l.new(s.outputs["Z"], c.inputs[1])
    t = n.new("ShaderNodeTexBrick"); t.offset = 0; t.inputs["Scale"].default_value = 1; t.inputs["Brick Width"].default_value = 1 / esc[0]; t.inputs["Row Height"].default_value = 1 / esc[1]; t.inputs["Mortar Size"].default_value = .022; t.inputs["Color1"].default_value = (*luzes[0], 1); t.inputs["Color2"].default_value = (*luzes[1], 1); t.inputs["Mortar"].default_value = (0, 0, 0, 1); l.new(c.outputs[0], t.inputs["Vector"])
    w = n.new("ShaderNodeTexWhiteNoise"); w.noise_dimensions = "3D"; v = n.new("ShaderNodeVectorMath"); v.operation = "SNAP"; v.inputs[1].default_value = (1 / esc[0], 1 / esc[1], 1); l.new(c.outputs[0], v.inputs[0]); l.new(v.outputs[0], w.inputs["Vector"]); g = n.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = .5; l.new(w.outputs["Value"], g.inputs[0])
    x = n.new("ShaderNodeVectorMath"); x.operation = "SCALE"; l.new(t.outputs["Color"], x.inputs[0]); l.new(g.outputs[0], x.inputs["Scale"]); l.new(x.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = f; _nevoa(m.node_tree, b.outputs[0]); base_mats()[nome] = m; return m


import base
from base import _nevoa
def base_mats(): return base._mats


# ================================================================= CIDADE 2100
def _torres(R, hora, y0=6, n=17):
    es = hora in ("neon", "noite"); f = 1.5 if es else .28; cs = [((.05, .07, .12), ((1, .75, .35), (.35, .8, 1))), ((.09, .05, .12), ((1, .35, .7), (.5, .6, 1))), ((.04, .1, .12), ((.4, 1, .85), (1, .85, .5)))]
    if not es: cs = [((.22, .33, .42), c) for _, c in cs[:1]] + [((.4, .3, .28), cs[1][1]), ((.16, .3, .36), cs[2][1])]
    for i in range(n):
        x = -9 + 18 * (i + R.uniform(.1, .9)) / n; y = y0 + R.uniform(0, 7); h = R.uniform(4, 11) * (1 if abs(x) > 1.6 else .55); w = R.uniform(.8, 1.6); c, l = cs[i % 3]; m = vidro_janela(f"pred{i%3}{hora}", c, l, f)
        if i % 4 == 1: disco(m, (x, y, h / 2), (w * .6, w * .6, h)); bola(m, (x, y, h), (w * .6, w * .6, w * .5)); disco(neonm("anel", (.1, .9, 1), 1.6), (x, y, h * .8), (w * .66, w * .66, .07))
        else: caixa(m, (x, y, h / 2), (w, w, h), (0, 0, R.uniform(-.2, .2)))
        if i % 3 == 0: tubo(mat("antena", (.3, .32, .36), .4), [(x, y, h), (x, y, h + 1.4)], [.03, .012], res=2); bola(neonm("verm", (1, .08, .05), 3), (x, y, h + 1.4), .05, seg=8)


def _carro(cor, esc=1):
    e = vazio(); m = mat("carro%d" % int(cor[0] * 99), cor, .12); bola(m, (0, 0, 0), (.62 * esc, .3 * esc, .17 * esc), pai=e); bola(mat("cabine", (.02, .05, .08), .04, liso=True), (-.05 * esc, 0, .12 * esc), (.3 * esc, .22 * esc, .15 * esc), pai=e); n = neonm("ciano", (.1, .9, 1), 1.6)
    for k in (-1, 1): disco(n, (k * .38 * esc, 0, -.13 * esc), (.13 * esc, .13 * esc, .03), pai=e); bola(neonm("farol", (1, .95, .8), 4), (.58 * esc, k * .14 * esc, 0), .045 * esc, pai=e, seg=10)
    facho((.62 * esc, 0, 0), (2.6 * esc, 0, -.25), .06 * esc, .42 * esc, (1, .93, .7), .35, e); return e


def praca(hora="tarde", semente=1, telao=("VOTE", "A ou B")):
    R = random.Random(semente); NEVOA.update({"tarde": dict(cor=(.6, .28, .2), k=.016), "neon": dict(cor=(.16, .06, .26), k=.035), "dia": dict(cor=(.3, .5, .7), k=.012), "manha": dict(cor=(.45, .36, .36), k=.012)}[hora]); ceu(hora, .5 if hora in ("dia", "manha") else 1); piso_molhado(tam=(30, 30), cor=(.09, .1, .13) if hora != "neon" else (.03, .03, .05), rug=.1); _torres(R, hora)
    for k in (-1, 1):
        for i in range(4):
            y = -.5 + i * 2.2; x = k * (2.3 + .15 * i); tubo(mat("poste", (.12, .13, .16), .3), [(x, y, 0), (x, y, 2.5), (x - k * .3, y, 2.9)], [.045, .035, .03], res=4); bola(neonm("lamp", (1, .82, .5), 3), (x - k * .32, y, 2.84), (.1, .1, .05), seg=14); facho((x - k * .32, y, 2.82), (x - k * .32, y, .05), .05, .55, (1, .82, .5), .1 if hora in ("dia", "manha") else .2)
        for i in range(3): x, y = k * (3.1 + .3 * i), .8 + i * 2; disco(mat("vaso", (.75, .77, .8), .2), (x, y, .2), (.34, .34, .4)); [bola(mat("copaf", (.04, .3, .16), .7, bump=.9, escala=9, cor2=(.1, .5, .22), luz_dentro=.2), (x + R.uniform(-.18, .18), y, .72 + j * .24), .32 - j * .05) for j in range(3)]
    for i in range(7): caixa(neonm("ciano", (.1, .9, 1), 1.6), (0, 1.2 + i * 1.1, .012), (.1, .6, .015))
    e = vazio((0, 5.2, 3.15)); caixa(mat("moldt", (.03, .035, .05), .2), (0, .06, 0), (3.5, .14, 1.7), pai=e); caixa(mat("telat", (.02, .06, .13), .15, emis=.6, nevoa=False), (0, -.02, 0), (3.3, .06, 1.52), pai=e); letra(telao[0], (0, -.08, .34), .62, neonm("amar", (1, .78, .12), 1.7), pai=e); letra(telao[1], (0, -.08, -.36), .5, neonm("ciano", (.1, .9, 1), 1.6), pai=e)
    for k in (-1, 1): tubo(mat("poste", (.12, .13, .16), .3), [(k * 1.5, 5.3, 0), (k * 1.5, 5.3, 2.4)], [.07, .07])
    L = [(_carro(c, s), y, z, v, f) for c, s, y, z, v, f in (((.85, .1, .08), 1, 4.2, 4.6, 2.1, 0), ((.95, .7, .1), .8, 7, 5.6, -1.6, 3), ((.1, .5, .85), .9, 9, 4.1, 1.3, 7))]; p = particulas("faisca" if hora == "neon" else "polen", 50, (-2.5, 2.5, -2, 3, .1, 3))
    luz("AREA", (-2.2, -3.4, 2.8), {"neon": 80, "tarde": 90}.get(hora, 52), (1, .93, .86), 2.2, (0, 0, .9)); luz("AREA", (2.6, 1.6, 2.4), 70, (.3, .85, 1) if hora == "neon" else (1, .7, .45), 1.4, (0, 0, .9))
    if hora == "neon": luz("AREA", (-2.6, 1.6, 1.6), 60, (1, .2, .7), 1.2, (0, 0, .9))
    def anda(t):
        for o, y, z, v, f in L: x = ((f * 2 + v * t + 9) % 18) - 9; o.location = (x, y, z + .08 * sin(t * 2 + f)); o.rotation_euler.z = 0 if v > 0 else pi
        e.location.z = 3.15 + .03 * sin(t)
    return dict(piso=0, anda=[anda, p])


def gabinete(hora="neon", semente=2, objeto=None):
    """Gabinete do Prefeito Robo: janelao para a cidade, mesa com botao vermelho, projetor de holograma."""
    R = random.Random(semente); NEVOA.update(cor=(.05, .06, .12), k=.02); ceu(hora); piso_molhado(tam=(12, 12), cor=(.05, .06, .09), rug=.09); _torres(R, hora, 7.5, 15); pa = mat("pared", (.16, .19, .27), .4, bump=.15, escala=6); tr = mat("trim", (.7, .45, .12), .22)
    for k in (-1, 1):
        caixa(pa, (k * 3.0, 3.6, 2.2), (2.2, .3, 4.4)); caixa(pa, (k * 3.9, 0, 2.2), (.3, 8, 4.4)); caixa(tr, (k * 1.95, 3.45, 2.2), (.08, .1, 4.4))
        for i in range(3): e = (k * 3.0, 3.42, 1.1 + i * .95); caixa(mat("telap", (.01, .015, .03), .08, liso=True), e, (1.35, .05, .75)); [caixa(neonm(("ciano", "rosa", "ambar")[i], ((.1, .9, 1), (1, .2, .55), (1, .55, .06))[i], 1.5), (e[0] - .5 + j * .2, 3.38, e[2] - .25 + (h := R.uniform(.08, .5)) / 2), (.12, .02, h)) for j in range(6)]
    caixa(pa, (0, 3.6, 4.15), (4, .3, .7)); caixa(pa, (0, 3.6, .25), (4, .3, .5)); caixa(tr, (0, 3.42, .52), (3.9, .08, .06)); [caixa(tr, (x, 3.45, 2.2), (.05, .06, 3.4)) for x in (-.65, .65)]
    e = vazio((1.15, 1.0, 0)); caixa(mat("mesag", (.1, .05, .03), .2, bump=.2, escala=5, estica=(.5, 6, 6)), (0, 0, .72), (1.5, .7, .1), pai=e); caixa(pa, (0, .1, .35), (1.2, .4, .7), pai=e); disco(tr, (.35, -.1, .79), (.2, .2, .06), pai=e); bt = bola(mat("botao", (.9, .02, .02), .12, emis=.5), (.35, -.1, .83), (.15, .15, .1), pai=e)
    A = [particulas("faisca", 36, (-2.2, 2.2, -1.5, 2.5, .2, 3))]; luz("AREA", (-2.2, -3.2, 2.9), 105, (1, .94, .88), 2, (0, 0, .95)); luz("AREA", (2.4, 2.4, 3), 85, (.35, .75, 1), 1.6, (0, 0, .9)); luz("AREA", (-2.6, 1.8, 1.4), 45, (.9, .25, .8), 1, (0, 0, .9)); A.append(lambda t: setattr(bt, "scale", (.15, .15, .1 - .03 * max(0, sin(t * 3)))))
    for k in (-1, 1): facho((k * 1.3, 3.2, 4.2), (k * .5, .4, 0), .08, .7, (.5, .8, 1), .13)
    if objeto: A.append(holograma(objeto, (-1.05, .7, 0)))
    return dict(piso=0, anda=A)


def escola(hora="manha", semente=3, objeto=None):
    """Sala de aula de 2100: lousa de luz, carteiras flutuantes, janela com cidade."""
    R = random.Random(semente); NEVOA.update(cor=(.4, .36, .34), k=.008); ceu(hora, .55); piso_molhado(tam=(10, 10), cor=(.16, .1, .06), rug=.2); _torres(R, hora, 9, 11); pa = mat("paredee", (.2, .36, .4), .6, bump=.12, escala=5); am = mat("faixae", (.95, .62, .1), .5)
    caixa(pa, (0, 3.4, 2), (4.2, .2, 4)); caixa(pa, (3.6, 3.4, 3.7), (3, .2, .7)); caixa(pa, (3.6, 3.4, .35), (3, .2, .7)); caixa(pa, (-3.4, 0, 2), (.2, 7, 4)); caixa(am, (0, 3.28, .5), (4.2, .05, .16)); [caixa(mat("esq", (.9, .92, .95), .3), (x, 3.38, 2), (.07, .12, 2.7)) for x in (2.15, 3.3, 4.6)]
    e = vazio((-.25, 3.2, 2.1)); caixa(mat("mlousa", (.9, .92, .95), .3), (0, .02, 0), (2.9, .06, 1.6), pai=e); caixa(mat("lousa", (.01, .1, .13), .12, emis=.5, nevoa=False), (0, -.02, 0), (2.75, .05, 1.46), pai=e); g = neonm("giz", (.6, 1, .95), 1.1); letra("AULA 2100", (0, -.06, .38), .34, g, pai=e); letra("2 + 2 = ?", (-.3, -.06, -.2), .36, neonm("amar", (1, .78, .12), 1.7), pai=e); L = []
    for i, (x, y) in enumerate(((-1.9, 1.6), (1.85, 1.5), (-2.2, 2.6), (1.5, 2.6))): q = vazio((x, y, 0)); caixa(mat("tampoc", (.85, .45, .12), .3), (0, 0, .62), (.8, .5, .05), pai=q); caixa(neonm("ciano", (.1, .9, 1), 1.6), (0, 0, .57), (.5, .3, .02), pai=q); caixa(mat("livroc%d" % i, ((.8, .1, .1), (.1, .3, .8), (.1, .6, .3), (.6, .2, .7))[i], .5), (.1, 0, .69), (.3, .22, .06), (0, 0, .3), q); L.append((q, i))
    for i in range(3): bola(neonm("globo", (1, .93, .8), 1.5), (-2 + 2 * i, 1.5, 3.7), .2, seg=20)
    A = [particulas("poeira", 60, (-2, 3, -1.5, 3, .3, 3.2)), lambda t: [setattr(q.location, "z", .05 * sin(t * 1.6 + i)) for q, i in L]]; luz("AREA", (-2, -3.2, 2.8), 48, (1, .95, .88), 2.2, (0, 0, .9)); luz("AREA", (3.2, 2.6, 3), 80, (1, .82, .58), 1.4, (0, .2, .5)); [facho((4.4, 3.6 + i * .3, 3.2 - i * .2), (.2, .8 - i * .5, .1), .14, .55, (1, .85, .6), .22) for i in range(2)]
    if objeto: A.append(holograma(objeto, (1.05, .5, 0)))
    return dict(piso=0, anda=A)


def holograma(obj, loc):
    """Projetor no chao com o objeto do assunto flutuando dentro do facho."""
    e = vazio(loc); m = mat("projet", (.1, .11, .14), .2); disco(m, (0, 0, .06), (.36, .36, .12), pai=e); disco(neonm("ciano", (.1, .9, 1), 1.6), (0, 0, .125), (.27, .27, .02), pai=e); facho((0, 0, .1), (0, 0, 1.75), .24, .55, (.2, .85, 1), .4, e); q = vazio((0, 0, 1.0), e); OBJETOS.get(obj, OBJETOS["voto"])(q); L = luz("POINT", (0, -.4, .6), 10, (.2, .8, 1), .2, pai=e)
    def anda(t): q.rotation_euler = (0, .06 * sin(t * 1.3), .55 * sin(t * .9)); q.location.z = 1.0 + .05 * sin(t * 2); q.scale = (1 + .02 * sin(t * 19),) * 3
    return anda


# ----------------------------------------------------------------- objetos do assunto (cabem numa esfera de raio .45)
def _m(n, c, r=.35, **k): return mat("ob" + n, c, r, **k)
def _o_pilula(p): bola(_m("pa", (.9, .08, .06), .1), (0, 0, .12), (.18, .18, .26), pai=p); bola(_m("pb", (.93, .93, .9), .1), (0, 0, -.12), (.181, .181, .26), pai=p)
def _o_celular(p): caixa(_m("ce", (.03, .03, .04), .1), (0, 0, 0), (.42, .06, .78), pai=p); caixa(_m("cet", (.1, .5, .95), .1, emis=.8), (0, -.035, 0), (.37, .02, .7), pai=p); [caixa(_m("ic%d" % i, c, .3, emis=.6), (-.1 + (i % 2) * .2, -.05, .18 - (i // 2) * .18), (.12, .02, .12), pai=p) for i, c in enumerate(((1, .5, .1), (.2, .9, .3), (1, .2, .4), (1, .9, .2)))]
def _o_cofre(p): caixa(_m("co", (.3, .33, .4), .25), (0, 0, 0), (.7, .5, .7), pai=p); disco(_m("cod", (.85, .6, .15), .2), (0, -.27, 0), (.16, .16, .08), (pi / 2, 0, 0), p); tubo(_m("cod", (.85, .6, .15), .2), [(-.2, -.32, 0), (.2, -.32, 0)], [.025, .025], p)
def _o_tenis(p): m = _m("te", (.95, .3, .08), .5, bump=.3, escala=20); bola(m, (0, .1, .02), (.17, .24, .19), pai=p); bola(m, (0, -.16, -.05), (.16, .25, .12), pai=p); caixa(_m("tes", (.93, .93, .9), .5), (0, -.05, -.17), (.33, .74, .1), pai=p); [tubo(_m("tes", (.93, .93, .9), .5), [(-.1, -.1 - i * .08, .1 - i * .045), (.1, -.1 - i * .08, .1 - i * .045)], [.016] * 2, p, 3) for i in range(3)]
def _o_cama(p): caixa(_m("ma", (.5, .28, .12), .5), (0, 0, -.12), (.62, .95, .14), pai=p); caixa(_m("lc", (.93, .93, .95), .8), (0, 0, 0), (.58, .9, .14), pai=p); caixa(_m("cob", (.2, .3, .85), .8, bump=.4), (0, -.14, .06), (.62, .62, .12), pai=p); bola(_m("lc", (.93, .93, .95), .8), (0, .32, .12), (.2, .11, .08), pai=p); caixa(_m("ma", (.5, .28, .12), .5), (0, .48, .08), (.64, .06, .5), pai=p)
def _o_relogio(p): disco(_m("re", (.9, .15, .1), .25), (0, 0, 0), (.36, .36, .16), (pi / 2, 0, 0), p); disco(_m("ref", (.95, .95, .92), .3), (0, -.09, 0), (.3, .3, .02), (pi / 2, 0, 0), p); pr = _m("rep", (.02, .02, .03), .3); tubo(pr, [(0, -.12, 0), (0, -.12, .2)], [.018, .012], p); tubo(pr, [(0, -.12, 0), (.13, -.12, -.06)], [.02, .014], p); [bola(_m("reo", (.85, .6, .15), .2), (k * .22, 0, .36), .1, pai=p) for k in (-1, 1)]
def _o_livro(p): caixa(_m("li", (.1, .3, .8), .5), (0, 0, 0), (.56, .16, .74), pai=p); caixa(_m("lip", (.93, .9, .8), .8), (.02, -.0, 0), (.55, .12, .7), pai=p); caixa(_m("lit", (1, .8, .15), .3), (0, -.085, .12), (.34, .02, .1), pai=p)
def _o_lapis(p): e = vazio((0, 0, 0), p); e.rotation_euler = (0, .6, 0); disco(_m("la", (1, .7, .05), .3), (0, 0, .05), (.09, .09, .7), pai=e); gota(_m("lam", (.85, .6, .4), .6), (0, 0, -.29), (.09, .09, .26), (pi, 0, 0), e); disco(_m("lab", (.95, .4, .5), .5), (0, 0, .44), (.092, .092, .1), pai=e)
def _o_bola(p): bola(_m("bo", (.94, .94, .92), .35), (0, 0, 0), .36, pai=p, seg=48); [bola(_m("bop", (.02, .02, .03), .35), Vector(v).normalized() * .325, (.11, .11, .11), pai=p, seg=16) for v in ((0, -1, 0), (.9, -.45, .4), (-.9, -.45, .4), (0, -.4, 1), (.6, -.5, -.8), (-.6, -.5, -.8), (0, 1, 0))]
def _o_moeda(p): disco(_m("mo", (1, .68, .1), .15), (0, 0, 0), (.36, .36, .08), (pi / 2, 0, 0), p); disco(_m("mob", (.8, .48, .04), .25), (0, -.03, 0), (.3, .3, .06), (pi / 2, 0, 0), p); letra("$", (0, -.075, 0), .42, _m("mo", (1, .68, .1), .15), pai=p)
def _o_casa(p): caixa(_m("ca", (.93, .85, .7), .6), (0, 0, -.1), (.6, .5, .45), pai=p); disco(_m("cat", (.75, .15, .08), .5), (0, 0, .26), (.001, .001, .001), pai=p); [caixa(_m("cat", (.75, .15, .08), .5), (k * .18, 0, .24), (.5, .6, .06), (0, k * .7, 0), p) for k in (-1, 1)]; caixa(_m("cap", (.3, .15, .06), .5), (0, -.255, -.18), (.15, .03, .28), pai=p)
def _o_osso(p): m = _m("os", (.93, .9, .8), .5); tubo(m, [(-.25, 0, 0), (.25, 0, 0)], [.07, .07], p); [bola(m, (k * .29, 0, j * .075), .1, pai=p) for k in (-1, 1) for j in (-1, 1)]
def _o_controle(p): m = _m("jo", (.15, .15, .2), .3); bola(m, (0, 0, 0), (.4, .1, .2), pai=p); [bola(m, (k * .3, 0, -.13), (.13, .1, .2), pai=p) for k in (-1, 1)]; [bola(_m("jb%d" % i, c, .2, emis=.5), (.18 + .07 * x, -.1, .03 + .07 * z), .034, pai=p, seg=12) for i, (c, x, z) in enumerate((((1, .1, .1), 1, 0), ((.1, .9, .2), 0, -1), ((.1, .4, 1), -1, 0), ((1, .8, .1), 0, 1)))]; caixa(_m("jd", (.8, .8, .85), .3), (-.2, -.1, .03), (.16, .03, .05), pai=p); caixa(_m("jd", (.8, .8, .85), .3), (-.2, -.1, .03), (.05, .03, .16), pai=p)
def _o_camisa(p): m = _m("cm", (.1, .55, .85), .8, bump=.4, escala=25); caixa(m, (0, 0, -.06), (.46, .2, .62), pai=p); [caixa(m, (k * .3, 0, .14), (.26, .18, .2), (0, k * .7, 0), p) for k in (-1, 1)]; bola(_m("cme", (1, .8, .1), .3, emis=.6), (.1, -.1, .08), .055, pai=p)
def _o_apito(p): m = _m("ap", (.95, .75, .1), .15); disco(m, (0, 0, 0), (.2, .2, .22), (0, pi / 2, 0), p); caixa(m, (0, -.24, .12), (.16, .36, .14), pai=p); bola(_m("bop", (.02, .02, .03), .35), (0, -.12, .2), .06, pai=p)
def _o_voto(p): caixa(_m("ur", (.12, .5, .85), .3), (0, 0, -.12), (.6, .46, .5), pai=p); caixa(_m("bop", (.02, .02, .03), .35), (0, 0, .135), (.34, .06, .02), pai=p); caixa(_m("lip", (.93, .9, .8), .8), (0, 0, .24), (.26, .02, .3), pai=p); letra("A B", (0, -.24, -.12), .24, _m("lc", (.93, .93, .95), .8), pai=p)
def _o_sol(p): bola(neonm("solo", (1, .7, .1), 1.3), (0, 0, 0), .24, pai=p); [gota(neonm("solo", (1, .7, .1), 1.3), (.27 * cos(a), 0, .27 * sin(a)), (.05, .04, .17), (0, pi / 2 - a, 0), p) for a in [i * pi / 5 for i in range(10)]]
def _o_foguete(p): _molda(_m("fo", (.93, .93, .95), .2), lambda v: (v.x * .17 * (1 - max(0, v.z) ** 2 * .6), v.y * .17 * (1 - max(0, v.z) ** 2 * .6), v.z * .42), p); bola(_m("fj", (.1, .5, .9), .1), (0, -.15, .1), (.07, .04, .07), pai=p); [caixa(_m("fa", (.9, .15, .08), .3), (.16 * cos(a), .16 * sin(a), -.28), (.2, .04, .2), (0, 0, a), p) for a in (0, pi / 2, pi, -pi / 2)]; gota(mat_fogo(), (0, 0, -.38), (.09, .09, .3), (pi, 0, 0), p)
def _o_comida(p): b = _m("pao", (.8, .45, .14), .5, sss=.2); bola(b, (0, 0, .14), (.34, .34, .2), pai=p); disco(_m("alf", (.2, .6, .1), .6), (0, 0, .06), (.37, .37, .04), pai=p); disco(_m("car", (.25, .09, .03), .8, bump=.8), (0, 0, -.01), (.34, .34, .1), pai=p); disco(_m("que", (1, .7, .1), .4), (0, 0, .04), (.35, .35, .03), pai=p); disco(b, (0, 0, -.12), (.33, .33, .12), pai=p)
def _o_carro(p): c = _carro((.85, .1, .08), .62); c.parent = p
def _o_dino(p): d = dino((0, 0, 0), .5, .55); d.raiz.parent = p; d.raiz.location = (0, 0, -.35)
def _o_banho(p): m = _m("ban", (.93, .94, .96), .1); _molda(m, lambda v: (v.x * .42, v.y * .26, min(.05, v.z * .24)), p); [bola(_m("esp", (.85, .93, 1), .1, sss=.4), (-.28 + i * .08, -.02 * (i % 3), .1 + .04 * (i % 2)), .075, pai=p) for i in range(8)]; [bola(_m("pat", (1, .8, .05), .2), q, r, pai=p) for q, r in (((.1, -.05, .2), .09), ((.1, -.09, .31), .06))]
OBJETOS = {k[3:]: v for k, v in list(globals().items()) if k.startswith("_o_")}
from objetos_nome import CHAVES, objeto_do_texto


# ================================================================= GELADEIRA
def _parede_fria(cor=(.72, .82, .9)):
    m = mat("plast", cor, .28, bump=.1, escala=3); g = mat("gelo", (.86, .94, 1), .35, bump=1, escala=9, sss=.35, cor2=(.96, .99, 1)); return m, g


def _prateleira(z, y=0, fundo=3.4, larg=5.4):
    m = bpy.data.materials.get("vidrop") or cinema._mat_espelho("vidrop", (.34, .5, .56), .07, .03, 3, .9)[0]; caixa(m, (0, y, z - .04), (larg, fundo, .08)); caixa(mat("fileteg", (.55, .95, .85), .1, emis=.35), (0, y - fundo / 2, z - .04), (larg, .05, .09))


def _pote(x, y, z, cor, r=.32, h=.6, tampa=(.85, .1, .08), R=random):
    v = mat("pote%d%d%d" % tuple(int(c * 99) for c in cor), cor, .08, sss=.35, spec=.8); disco(v, (x, y, z + h / 2), (r, r, h)); disco(mat("tamp%d" % int(tampa[0] * 99), tampa, .35), (x, y, z + h + .05), (r * 1.04, r * 1.04, .12)); caixa(mat("rot", (.93, .9, .82), .7), (x, y - r * .96, z + h * .48), (r * 1.1, .05, h * .4))


def _garrafa(x, y, z, cor, h=1.2): v = mat("gar%d%d%d" % tuple(int(c * 99) for c in cor), cor, .05, sss=.3, spec=.9); tubo(v, [(x, y, z), (x, y, z + h * .5), (x, y, z + h * .72), (x, y, z + h)], [.2, .2, .13, .075]); disco(mat("tampg", (.9, .75, .15), .25), (x, y, z + h + .02), (.085, .085, .1))


def prateleira(hora="dia", semente=1, objeto=None):
    """O salao da casa: prateleira do meio, luz da geladeira, potes ao fundo."""
    R = random.Random(semente); NEVOA.update(cor=(.2, .36, .46), k=.025); w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; cinema.degrade((.3, .42, .5), (.2, .3, .4), .45); m, g = _parede_fria((.36, .54, .64))
    caixa(m, (0, 2.3, 1.2), (6.4, .3, 6.5)); [caixa(m, (k * 3.05, 0, 1.2), (.3, 6, 6.5)) for k in (-1, 1)]; [caixa(m, (k * 2.86, 0, z), (.16, 4.4, .1)) for k in (-1, 1) for z in (-.12, 2.55)]; [caixa(mat("plast2", (.26, .42, .52), .35), (x, 2.13, 1.2), (.05, .06, 6)) for x in (-1.8, -.6, .6, 1.8)]; _prateleira(0); _prateleira(2.75, .5, 2.6)
    for x, y, f in ((-2.25, 1.35, lambda x, y: _pote(x, y, 0, (.75, .12, .04))), (-1.5, 1.6, lambda x, y: _garrafa(x, y, 0, (.9, .42, .03), 1.5)), (2.2, 1.3, lambda x, y: _pote(x, y, 0, (.25, .42, .06), .36, .7, (.95, .8, .1))), (1.4, 1.65, lambda x, y: _garrafa(x, y, 0, (.12, .4, .12), 1.35)), (.5, 1.75, lambda x, y: _pote(x, y, 0, (.5, .06, .2), .28, .5, (.1, .3, .7))), (-.6, 1.8, lambda x, y: _pote(x, y, 0, (.92, .75, .4), .3, .8, (.2, .6, .4)))): f(x, y)
    for i in range(5): bola(mat("uva", (.25, .02, .22), .1, sss=.4), (2.35 + R.uniform(-.2, .2), .3 + R.uniform(-.2, .2), .14 + .16 * (i // 3)), .15, seg=20)
    for x, c in ((-1.7, (.95, .5, .05)), (-.9, (.7, .05, .04)), (1.2, (.4, .6, .08)), (1.9, (.95, .75, .1))): bola(mat("fr%d" % int(c[0] * 99), c, .3, sss=.3, bump=.15, escala=20), (x, .9, 2.75 + .32), .32, seg=36)
    for i in range(70): k = R.choice((-1, 1)); bola(g, (k * R.uniform(2.55, 2.9), R.uniform(-.8, 2.1), 2.6 + R.uniform(-.06, .06)), (R.uniform(.06, .2), R.uniform(.06, .2), R.uniform(.03, .1)), seg=10)
    caixa(neonm("ledg", (1, .97, .9), 2.2), (0, 1.9, 2.62), (1.6, .12, .06)); facho((0, 1.8, 2.65), (0, -.2, .05), .5, 1.9, (.8, .95, 1), .12); luz("AREA", (0, .6, 2.6), 26, (.95, .98, 1), 2.4, (0, 0, .2)); luz("AREA", (-2.2, -3.6, 2.4), 52, (1, .92, .82), 2.2, (0, 0, .5)); luz("AREA", (2.4, -2.2, 1.2), 18, (.75, .88, 1), 1.6, (0, 0, .5)); return dict(piso=0, anda=[particulas("gelo", 70, (-2.4, 2.4, -2.4, 1.8, .1, 2.6))])


def confessionario(hora="", semente=2, objeto=None):
    """A gaveta de legumes: escura, uma luz so, cochicho de reality."""
    R = random.Random(semente); NEVOA.update(cor=(.03, .06, .035), k=.03); w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; cinema.degrade((.05, .1, .06), (.02, .04, .03), .8); g = mat("gaveta", (.06, .13, .09), .2, bump=.1, escala=3); caixa(g, (0, 1.9, 1.2), (5.4, .2, 3.6)); [caixa(g, (k * 2.5, 0, 1.2), (.2, 5, 3.6)) for k in (-1, 1)]; piso_molhado(tam=(6, 6), cor=(.03, .08, .05), rug=.12); al = mat("alfa", (.09, .34, .04), .5, luz_dentro=.45, cor2=(.25, .55, .1), escala=5); R2 = R.uniform
    for x, y in ((-1.9, 1.0), (1.85, 1.1), (-1.2, 1.5), (1.1, 1.6), (0, 1.7)):
        for i in range(17): folha(al, (x, y, .02), (3.4, R2(.7, 1.1), R2(1.2, 2.2)), (R2(.3, 1.15), 0, R2(0, 6.28)))
    caixa(mat("banq", (.6, .1, .12), .5, bump=.3, escala=12), (0, .25, .02), (1.7, 1.1, .16)); facho((.9, 1.2, 3.6), (0, 0, .05), .08, 1.05, (1, .85, .6), .42); luz("AREA", (.7, .4, 3.2), 85, (1, .85, .62), .5, (0, 0, .4)); luz("AREA", (-2, -3, 1.6), 30, (.6, .85, 1), 1.6, (0, 0, .6)); luz("AREA", (1.9, 1.4, 1), 26, (.4, 1, .5), .8, (0, 0, .6)); return dict(piso=.1, anda=[particulas("poeira", 90, (-1.4, 1.6, -1.6, 1.4, .1, 3))])


def paredao(hora="", semente=3, objeto=None):
    """O congelador: neve, gelo, dois pedestais. Aqui se decide quem fica."""
    R = random.Random(semente); NEVOA.update(cor=(.05, .17, .34), k=.05); w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; cinema.degrade((.07, .2, .4), (.015, .05, .16), .6); ge = mat("neve", (.42, .58, .72), .45, bump=1, escala=6, sss=.35, cor2=(.56, .72, .84)); ge2 = mat("geloazul", (.16, .5, .78), .06, bump=.3, escala=3, sss=.3, spec=.9)
    def f(bm):
        bmesh.ops.create_grid(bm, x_segments=110, y_segments=110, size=5)
        for v in bm.verts: x, y = v.co.x, v.co.y; v.co.z = noise.noise(Vector((x * .8, y * .8, 3))) * .16 * suave(.5, 2.4, abs(x) + max(0, y) * .6) + noise.noise(Vector((x * 5, y * 5, 1))) * .018 + .5 * suave(1.6, 4, y) + .35 * suave(2, 3.6, abs(x)) - .03
    _por(_malha("neve", f), ge); [caixa(ge2, (k * .78, .1, .14), (1.2, 1.0, .3)) for k in (-1, 1)]; poca(0, -1.35, .035, 1.25, (.02, .12, .2))
    for i in range(26): x = R.uniform(-3, 3); y = R.uniform(1.5, 3); h = R.uniform(.5, 2.1) * (1 if abs(x) > .8 else .6); gota(ge2 if i % 2 else ge, (x, y, 0), (R.uniform(.12, .3), R.uniform(.12, .3), h), (R.uniform(-.2, .2), R.uniform(-.25, .25), R.uniform(0, 3)))
    for i in range(30): x = R.uniform(-3, 3); gota(ge2, (x, R.uniform(.6, 2.6), 3.5), (R.uniform(.05, .12), R.uniform(.05, .12), R.uniform(.4, 1.3)), (pi, 0, 0))
    for k, c in ((-1, (1, .75, .3)), (1, (.4, .85, 1))): facho((k * 1.1, 1.6, 3.8), (k * .78, 0, .2), .08, .7, c, .3); luz("AREA", (k * 1.0, .3, 3.3), 34, c, .6, (k * .78, 0, .4))
    luz("AREA", (0, -3.6, 2.4), 42, (.95, .96, 1), 2.2, (0, 0, .7)); return dict(piso=.29, anda=[particulas("neve", 170, (-2.6, 2.6, -2.8, 2.4, 0, 3.4))])


def porta(hora="", semente=4, objeto=None):
    """Topo da geladeira, na cozinha de noite: o palco do pinguim apresentador."""
    NEVOA.update(cor=(.1, .06, .04), k=.01); w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; cinema.degrade((.16, .09, .06), (.05, .04, .06), .8); az = mat("azul", (.1, .42, .5), .25, bump=.08, escala=3); ju = mat("junta", (.75, .72, .66), .7); R = random.Random(semente)
    for i in range(9):
        for j in range(8): caixa(mat("azul%d" % (R.randint(0, 2)), mix((.1, .4, .48), (.16, .5, .56), R.random()), .16, bump=.06, escala=3), (-3.2 + i * .8, 3, -1 + j * .8), (.76, .1, .76))
    caixa(ju, (0, 3.06, 1.8), (8, .06, 7)); cinema._mat_espelho; caixa(mat("geladtopo", (.5, .07, .05), .1, spec=.8), (0, .4, -.2), (4.6, 3.4, .4)); to = mat("croche", (.62, .58, .5), .9, bump=.9, escala=24); _molda(to, lambda v: (v.x * 1.15, v.y * .8, max(-.0, v.z * .035)), None); jan = mat("janela", (.05, .1, .26), 1, emis=.6, nevoa=False)
    caixa(jan, (1.75, 2.9, 2.2), (1.7, .06, 2)); [caixa(mat("esqj", (.92, .9, .86), .4), q, e) for q, e in (((1.75, 2.85, 1.15), (1.9, .12, .12)), ((1.75, 2.85, 3.25), (1.9, .12, .12)), ((.85, 2.85, 2.2), (.12, .12, 2.2)), ((2.65, 2.85, 2.2), (.12, .12, 2.2)), ((1.75, 2.85, 2.2), (.07, .1, 2)))]; bola(neonm("luaj", (1, .95, .8), 2), (2.1, 2.82, 2.7), .2)
    v = mat("vasop", (.75, .3, .14), .7, bump=.3); disco(v, (-1.6, .8, .25), (.32, .32, .5)); [folha(mat("planta", (.05, .3, .06), .45, luz_dentro=.4, cor2=(.15, .45, .1)), (-1.6, .8, .48), (1.6, .8, 1.5), (R.uniform(.5, 1.2), 0, R.uniform(0, 6.28))) for _ in range(16)]
    facho((-1.1, .6, 4), (0, 0, .02), .1, 1.0, (1, .86, .55), .4); luz("AREA", (-.9, .2, 3.6), 48, (1, .86, .6), .6, (0, 0, .5)); luz("AREA", (-2, -3.4, 1.9), 32, (1, .9, .8), 1.8, (0, 0, .7)); luz("AREA", (2.4, 1.6, 2), 50, (.35, .5, 1), 1, (0, 0, .8)); return dict(piso=.02, anda=[particulas("poeira", 80, (-2, 2, -1.8, 1.6, .1, 3))])


CENARIOS = dict(praca=praca, gabinete=gabinete, escola=escola, prateleira=prateleira, confessionario=confessionario, paredao=paredao, porta=porta)


# ================================================================= CASA BRASILEIRA (sala e cozinha)
def _casa_base(par, rod, chao, ceu_):
    NEVOA.update(cor=(.3, .22, .16), k=.004); w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; cinema.degrade(ceu_, (.16, .12, .1), .3); pa = mat("paredec%d" % int(par[0] * 99), par, .8, bump=.18, escala=26); ro = mat("rodape", rod, .5)
    caixa(pa, (0, 3.1, 2), (9, .2, 4.4)); caixa(pa, (-4, 0, 2), (.2, 7, 4.4)); caixa(pa, (4, 0, 2), (.2, 7, 4.4)); caixa(ro, (0, 2.97, .1), (9, .06, .2)); [caixa(ro, (k * 3.88, 0, .1), (.06, 6, .2)) for k in (-1, 1)]; caixa(mat("tetoc", (.93, .9, .85), .9), (0, 0, 4.2), (9, 8, .1)); return pa


def sala(hora="tarde", semente=1, objeto=None):
    """Sala de casa de familia: sofa, TV, tapete, santo na estante, janela, porta."""
    R = random.Random(semente); _casa_base((.72, .36, .1), (.93, .88, .78), None, (.9, .7, .5)); ma = mat("tacoc", (.36, .17, .07), .28, bump=.25, escala=5, estica=(1, 9, 1), cor2=(.46, .24, .1)); caixa(ma, (0, 0, -.05), (9, 8, .1)); ta = mat("tapetec", (.62, .07, .1), .95, bump=.8, escala=40); caixa(ta, (0, -.1, .012), (3.9, 2.7, .024)); tb = mat("tapeteb", (.93, .85, .7), .95, bump=.8, escala=40); [caixa(tb, (0, -.1 + k * 1.18, .017), (3.7, .12, .024)) for k in (-1, 1)]; [caixa(tb, (k * 1.78, -.1, .017), (.12, 2.4, .024)) for k in (-1, 1)]
    so = mat("sofac", (.06, .42, .42), .8, bump=.5, escala=30, sss=.05); bx = lambda l, e, a=.35: _molda(so, lambda v: tuple(math.copysign(abs(c) ** a, c) * q / 2 + o for c, q, o in zip(v, e, l)), None)
    bx((-1.15, 2.2, .35), (2.5, 1.0, .5)); bx((-1.15, 2.6, .85), (2.5, .35, .95)); [bx((-1.15 + k * 1.28, 2.2, .52), (.32, 1.0, .75)) for k in (-1, 1)]; [bx((-1.15 + k * .55, 2.1, .66), (1.02, .8, .22)) for k in (-1, 1)]; al = mat("almof", (.95, .68, .1), .8, bump=.4, escala=30); _molda(al, lambda v: (math.copysign(abs(v.x) ** .5, v.x) * .24 - 1.95, v.y * .12 + 2.28, math.copysign(abs(v.z) ** .5, v.z) * .24 + 1.0), None)
    es = mat("estante", (.3, .14, .06), .35, bump=.2, escala=5, estica=(1, 8, 8)); caixa(es, (2.55, 2.65, .35), (1.9, .55, .7)); caixa(mat("tvm", (.02, .02, .025), .2), (2.5, 2.7, 1.32), (1.6, .08, .95)); tv = mat("tvt", (.04, .32, .12), .3, emis=.9, nevoa=False); caixa(tv, (2.5, 2.65, 1.32), (1.48, .03, .84)); li = neonm("linhatv", (.9, 1, .9), .8); caixa(li, (2.5, 2.63, 1.32), (.02, .01, .8)); disco(li, (2.5, 2.632, 1.32), (.17, .17, .005), (pi / 2, 0, 0)); disco(tv, (2.5, 2.628, 1.32), (.15, .15, .005), (pi / 2, 0, 0))
    v = mat("vasoc", (.75, .28, .1), .7, bump=.3); disco(v, (-3.2, 2.3, .28), (.3, .3, .56)); fo = mat("plantac", (.05, .3, .07), .45, luz_dentro=.4, cor2=(.14, .42, .1)); [folha(fo, (-3.2, 2.3, .55), (1.9, .9, 2.0), (R.uniform(.35, 1.1), 0, R.uniform(0, 6.28))) for _ in range(18)]
    jan = mat("ceuj", {"noite": (.03, .06, .2)}.get(hora, (.45, .75, 1)), 1, emis=.5 if hora == "noite" else .75, nevoa=False); caixa(jan, (.55, 3.0, 2.35), (1.1, .05, 1.25)); mo = mat("moldj", (.95, .93, .88), .4); [caixa(mo, q, e) for q, e in (((.55, 2.96, 1.7), (1.3, .1, .1)), ((.55, 2.96, 3.0), (1.3, .1, .1)), ((-.05, 2.96, 2.35), (.1, .1, 1.35)), ((1.15, 2.96, 2.35), (.1, .1, 1.35)), ((.55, 2.96, 2.35), (.05, .08, 1.25)))]; co = mat("cortina", (.8, .1, .1), .85, bump=.3, escala=10, estica=(9, 1, 1), luz_dentro=.3); [_molda(co, lambda v, k=k: (.55 + k * .82 + v.x * .2, 2.86 + .05 * sin(v.x * 9), 2.3 + math.copysign(abs(v.z) ** .3, v.z) * .85), None) for k in (-1, 1)]
    for x, z, a, b, c in ((-1.75, 2.35, .62, .5, (.9, .8, .6)), (-.95, 2.6, .42, .52, (.5, .7, .85)), (-2.55, 2.6, .4, .4, (.9, .5, .4))): caixa(es, (x, 2.98, z), (a, .06, b)); caixa(mat("foto%d" % int(c[0] * 99 + c[2] * 9), c, .6), (x, 2.94, z), (a - .1, .03, b - .1)); bola(mat("pelef", (.35, .16, .08), .6), (x, 2.93, z + .03), (.07, .02, .08)); bola(mat("roupaf", (.8, .2, .2), .7), (x, 2.93, z - .1), (.11, .02, .08))
    if objeto: pass
    luz("AREA", (-2.4, -3.4, 3), 65, (1, .92, .82), 2.4, (0, 0, .8)); luz("AREA", (2.8, -1.6, 2.6), 30, (1, .75, .5), 1.4, (0, 0, .8)); luz("AREA", (.55, 2.6, 2.4), 30 if hora != "noite" else 22, (.75, .88, 1) if hora != "noite" else (.4, .5, 1), 1, (0, -.5, .3)); luz("AREA", (0, .8, 4), 28, (1, .88, .7), 1.6, (0, .4, 0)); facho((.55, 2.9, 2.9), (-.4, -.2, 0), .3, .9, (1, .9, .7), .1 if hora != "noite" else .03)
    return dict(piso=.025, anda=[particulas("poeira", 50, (-2.2, 2.2, -2, 2, .1, 3)), lambda t: None])


def cozinha(hora="manha", semente=1, objeto=None):
    """Cozinha de casa: azulejo, fogao, geladeira vermelha, pia, panela."""
    R = random.Random(semente); _casa_base((.8, .62, .3), (.5, .3, .2), None, (.95, .9, .8))
    for i in range(12):
        for j in range(8): caixa(mat("piso%d" % ((i + j) % 2), ((.7, .67, .6), (.5, .08, .05))[(i + j) % 2], .16, bump=.05, escala=3), (-4.1 + i * .75, -3 + j * .75, -.05), (.735, .735, .1))
    for i in range(16):
        for j in range(4): caixa(mat("azc%d" % ((i * 3 + j) % 3), ((.08, .36, .42), (.75, .76, .72), (.12, .42, .46))[(i * 3 + j) % 3], .12, bump=.04, escala=3), (-3.6 + i * .48, 2.98, 1.2 + j * .42), (.465, .05, .405))
    br = mat("armario", (.12, .42, .4), .35, bump=.1); ta = mat("tampoc", (.83, .8, .75), .15, bump=.05); caixa(br, (-.2, 2.55, .45), (4.2, .8, .9)); caixa(ta, (-.2, 2.5, .94), (4.3, .95, .08)); pu = mat("puxador", (.9, .75, .35), .2); [(caixa(mat("arm2", (.15, .5, .47), .35), (-1.9 + i * .85, 2.13, .45), (.76, .04, .74)), bola(pu, (-1.62 + i * .85, 2.09, .62), .045)) for i in range(5)]; caixa(br, (-1.2, 2.8, 3.05), (2.4, .5, .8)); [caixa(mat("arm2", (.15, .5, .47), .35), (-1.78 + i * 1.16, 2.53, 3.05), (1.08, .04, .7)) for i in range(2)]
    g = mat("gelv", (.62, .05, .05), .16, spec=.8); _molda(g, lambda v: tuple(math.copysign(abs(c) ** .22, c) * q / 2 + o for c, q, o in zip(v, (1.25, .95, 2.4), (2.85, 2.4, 1.2))), None); caixa(mat("junta", (.75, .72, .66), .7), (2.85, 1.92, 1.62), (1.2, .02, .03)); [caixa(pu, (2.38, 1.89, z), (.06, .06, .4)) for z in (1.25, 2.0)]; [caixa(mat("ima%d" % i, c, .5), (2.7 + .2 * i, 1.91, 2.0 - .12 * i), (.12, .02, .12)) for i, c in enumerate(((1, .8, .1), (.1, .6, .9), (.2, .7, .2)))]
    f = mat("fogao", (.9, .9, .88), .2); caixa(f, (.55, 2.42, .5), (1.0, .95, 1.0)); caixa(mat("vidf", (.03, .03, .04), .08), (.55, 1.93, .45), (.75, .03, .45)); [disco(mat("boca", (.05, .05, .05), .4), (.55 + k * .24, 2.42 + j * .2, 1.02), (.15, .15, .04)) for k in (-1, 1) for j in (-1, 1)]; al = mat("aluminio", (.75, .77, .8), .18, bump=.1); disco(al, (.31, 2.3, 1.18), (.25, .25, .28)); disco(al, (.31, 2.3, 1.33), (.26, .26, .04)); bola(mat("cabo", (.03, .03, .03), .4), (.31, 2.3, 1.38), .05); [disco(pu, (.2 + i * .23, 1.92, .85), (.05, .05, .04), (pi / 2, 0, 0)) for i in range(4)]
    jan = mat("ceuj", {"noite": (.03, .06, .2)}.get(hora, (.45, .75, 1)), 1, emis=.5 if hora == "noite" else .75, nevoa=False); caixa(jan, (.9, 2.98, 3.0), (1.3, .05, .9)); mo = mat("moldj", (.95, .93, .88), .4); [caixa(mo, q, e) for q, e in (((.9, 2.94, 2.52), (1.5, .1, .1)), ((.9, 2.94, 3.48), (1.5, .1, .1)), ((.2, 2.94, 3), (.1, .1, 1.05)), ((1.6, 2.94, 3), (.1, .1, 1.05)))]
    luz("AREA", (-2.4, -3.4, 3), 60, (1, .95, .88), 2.4, (0, 0, .8)); luz("AREA", (2.8, -1.6, 2.6), 28, (1, .82, .6), 1.4, (0, 0, .8)); luz("AREA", (.9, 2.6, 3), 28, (.8, .9, 1), 1, (0, -.5, .3)); luz("AREA", (0, .8, 4), 25, (1, .92, .8), 1.6, (0, .4, 0)); fu = [bola(mat("vaporc", (.95, .95, .95), 1, sss=.3), (.31, 2.3, 1.5), .06, seg=14) for _ in range(6)]
    def anda(t):
        for i, b in enumerate(fu): q = (t * .6 + i / 6) % 1; b.location = (.31 + .08 * sin(q * 7 + i), 2.3, 1.42 + q * .9); b.scale = (.04 + .09 * q,) * 3 if q < .9 else (.001,) * 3
    return dict(piso=0, anda=[particulas("poeira", 40, (-2.2, 2.2, -2, 2, .1, 3)), anda])


CENARIOS.update(sala=sala, cozinha=cozinha)
