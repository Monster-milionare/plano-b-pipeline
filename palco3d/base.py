"""Kit 3D do Mata Adentro (Blender/Cycles na CPU): materiais, bichos, gente, mata, fogo. Tudo por codigo, R$0.
A animacao e uma funcao do tempo: cada cena devolve anim(t, u) e o render chama a cada quadro."""
import math, random
import bpy, bmesh
from mathutils import Vector, noise
import cinema
from cinema import *

sin, cos, pi = math.sin, math.cos, math.pi
NEVOA = {"cor": (.02, .05, .09), "k": .05}
_malhas, _mats = {}, {}


def limpar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _malhas.clear(); _mats.clear(); cinema.limpar_marcas()


def suave(a, b, x):
    x = max(0, min(1, (x - a) / (b - a))) if b != a else float(x >= a)
    return x * x * (3 - 2 * x)


def mix(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * u


# ------------------------------------------------------------------ materiais
def _nevoa(nt, saida):
    """Neblina barata: mistura com a cor do ar conforme a distancia da camera."""
    n, l = nt.nodes, nt.links
    out = next(x for x in n if x.type == "OUTPUT_MATERIAL")
    c = n.new("ShaderNodeCameraData"); m1 = n.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; m1.inputs[1].default_value = -NEVOA["k"]
    m2 = n.new("ShaderNodeMath"); m2.operation = "EXPONENT"; m3 = n.new("ShaderNodeMath"); m3.operation = "SUBTRACT"; m3.inputs[0].default_value = 1
    e = n.new("ShaderNodeEmission"); e.inputs[0].default_value = (*NEVOA["cor"], 1); e.inputs[1].default_value = 1
    x = n.new("ShaderNodeMixShader")
    l.new(c.outputs["View Distance"], m1.inputs[0]); l.new(m1.outputs[0], m2.inputs[0]); l.new(m2.outputs[0], m3.inputs[1])
    l.new(m3.outputs[0], x.inputs[0]); l.new(saida, x.inputs[1]); l.new(e.outputs[0], x.inputs[2]); l.new(x.outputs[0], out.inputs[0])


def mat(nome, cor, rug=.6, emis=0, bump=0, escala=8, cor2=None, sss=0, estica=None, nevoa=True, spec=.4, luz_dentro=0, liso=False):
    if nome in _mats: return _mats[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); I = b.inputs
    I["Base Color"].default_value = (*cor, 1); I["Roughness"].default_value = rug; I["Specular IOR Level"].default_value = spec
    if sss: I["Subsurface Weight"].default_value = sss; I["Subsurface Radius"].default_value = (.2, .08, .04); I["Subsurface Scale"].default_value = .22
    if emis: I["Emission Color"].default_value = (*cor, 1); I["Emission Strength"].default_value = emis
    if bump or cor2:
        tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); t = n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = escala; t.inputs["Detail"].default_value = 5
        if estica: mp.inputs["Scale"].default_value = estica
        l.new(tc.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], t.inputs["Vector"])
        if bump:
            u = n.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .04
            l.new(t.outputs[0], u.inputs["Height"]); l.new(u.outputs[0], I["Normal"])
        if cor2:
            r = n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].color = (*cor, 1); e[1].color = (*cor2, 1); e[0].position = .36; e[1].position = .66
            l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], I["Base Color"])
    if not liso and emis < 1: cinema.acabamento(m, b, escala, rug, bump, .5 if sss else 1)      # comandos 1 a 4 em todo material
    sai = cinema.translucido(m, b, cor2 or cor, luz_dentro) if luz_dentro else b.outputs[0]     # comando 8
    if nevoa: _nevoa(m.node_tree, sai)
    elif luz_dentro: l.new(sai, next(x for x in n if x.type == "OUTPUT_MATERIAL").inputs[0])
    _mats[nome] = m; return m


def mat_fogo(nome="fogo", forca=.52, cores=((1, .6, .07), (1, .22, .01), (.8, .035, .002))):
    if nome in _mats: return _mats[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    out = n.new("ShaderNodeOutputMaterial"); tc = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); r = n.new("ShaderNodeValToRGB"); e = n.new("ShaderNodeEmission")
    el = r.color_ramp.elements; el[0].color = (*cores[0], 1); el[1].color = (*cores[2], 1); k = el.new(.42); k.color = (*cores[1], 1)
    l.new(tc.outputs["Object"], s.inputs[0]); l.new(s.outputs["Z"], r.inputs[0]); l.new(r.outputs[0], e.inputs[0]); e.inputs[1].default_value = forca; l.new(e.outputs[0], out.inputs[0])
    _mats[nome] = m; return m


# ------------------------------------------------------------------ formas (malhas compartilhadas)
def _malha(nome, fn):
    if nome not in _malhas:
        me = bpy.data.meshes.new(nome); bm = bmesh.new(); fn(bm); bm.to_mesh(me); bm.free()
        me.materials.append(None)
        for p in me.polygons: p.use_smooth = True
        _malhas[nome] = me
    return _malhas[nome]


def _por(me, m, loc=(0, 0, 0), esc=(1, 1, 1), rot=(0, 0, 0), pai=None):
    o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.scale = (esc,) * 3 if isinstance(esc, (int, float)) else esc; o.rotation_euler = rot
    if m: o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m
    if pai: o.parent = pai
    return o


def bola(m, loc, esc, rot=(0, 0, 0), pai=None, seg=32):
    return _por(_malha(f"bola{seg}", lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1)), m, loc, esc, rot, pai)


def caixa(m, loc, esc, rot=(0, 0, 0), pai=None):
    def f(bm):
        bmesh.ops.create_cube(bm, size=1); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.06, segments=3, affect="EDGES", profile=.5)
    return _por(_malha("caixa", f), m, loc, esc, rot, pai)


def disco(m, loc, esc, rot=(0, 0, 0), pai=None):
    return _por(_malha("cil", lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=1, radius2=1, depth=1)), m, loc, esc, rot, pai)


def gota(m, loc, esc, rot=(0, 0, 0), pai=None):
    """Lingua de fogo: gorda embaixo (z=0) e fina na ponta (z=1), levemente curva."""
    def f(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=12, radius=1)
        for v in bm.verts:
            z = (v.co.z + 1) / 2; r = (sin(pi * z ** .55)) * (1 - z * .35); a = math.atan2(v.co.y, v.co.x)
            v.co = Vector((r * cos(a) + .35 * z * z, r * sin(a), z))
    return _por(_malha("gota", f), m, loc, esc, rot, pai)


def folha(m, loc, esc, rot=(0, 0, 0), pai=None):
    """Folha comprida que sai da origem em +Y e cai na ponta."""
    def f(bm):
        N = 9; L = []
        for i in range(N + 1):
            u = i / N; w = .16 * sin(pi * min(1, u * .93 + .07)) ** .8; z = .55 * u - .75 * u * u
            L.append([bm.verts.new((-w, u, z + .05 * (w / .16))), bm.verts.new((0, u, z)), bm.verts.new((w, u, z + .05 * (w / .16)))])
        for a, b in zip(L, L[1:]):
            bm.faces.new((a[0], a[1], b[1], b[0])); bm.faces.new((a[1], a[2], b[2], b[1]))
    return _por(_malha("folha", f), m, loc, esc, rot, pai)


def tubo(m, pts, raios, pai=None, res=6):
    c = bpy.data.curves.new("t", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 1; c.bevel_resolution = res; c.use_fill_caps = True; c.resolution_u = 8
    s = c.splines.new("NURBS"); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = min(3, len(pts))
    for p, q, r in zip(s.points, pts, raios): p.co = (*q, 1); p.radius = r
    o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); c.materials.append(m)
    if pai: o.parent = pai
    return o


def vazio(loc=(0, 0, 0), pai=None):
    o = bpy.data.objects.new("e", None); bpy.context.scene.collection.objects.link(o); o.location = loc
    if pai: o.parent = pai
    return o


def luz(tipo, loc, en, cor, tam=1, alvo=(0, 0, 0), pai=None):
    L = bpy.data.lights.new("l", tipo); L.energy = en; L.color = cor
    if tipo == "AREA": L.size = tam
    else: L.shadow_soft_size = tam
    o = bpy.data.objects.new("l", L); bpy.context.scene.collection.objects.link(o); o.location = loc
    if tipo == "AREA": o.rotation_euler = (Vector(alvo) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if pai: o.parent = pai
    return o


class Camera:
    def __init__(s, lente=35, foco=None, f=2.2):
        c = bpy.data.cameras.new("c"); c.lens = lente; c.sensor_fit = "VERTICAL"; c.sensor_height = 36; c.clip_end = 200
        s.o = bpy.data.objects.new("c", c); bpy.context.scene.collection.objects.link(s.o); bpy.context.scene.camera = s.o
        if foco: c.dof.use_dof = True; c.dof.focus_object = foco; c.dof.aperture_fstop = f

    def mira(s, p, alvo, giro=0):
        q = (Vector(alvo) - Vector(p)).to_track_quat("-Z", "Y"); e = q.to_euler(); s.o.location = p; s.o.rotation_euler = e
        if giro: s.o.rotation_euler.rotate_axis("Z", giro)

    def solta(s, p, alvo, t, amp=.012):      # camera na mao, bem de leve
        s.mira((p[0] + amp * sin(t * 1.7), p[1], p[2] + amp * sin(t * 2.3 + 1)), (alvo[0] + amp * sin(t * 1.3 + 2), alvo[1], alvo[2] + amp * cos(t * 1.9)))


# ------------------------------------------------------------------ gente
class Gente:
    """Boneco virado para -Y. esc = tamanho; pe=+1 vira os pes para tras (Curupira)."""

    def __init__(s, loc=(0, 0, 0), giro=0, esc=1, pele=(.36, .17, .085), roupa=(.05, .2, .36), calca=(.09, .07, .05), cabeca=1, pe=-1, descalco=True,
                 iris=(.09, .035, .012), brilho=0, corpo=1, nome="g", manga=True, sobr=(.018, .011, .008)):
        s.nome = nome; s.raiz = vazio(loc); s.raiz.rotation_euler = (0, 0, giro); s.raiz.scale = (esc,) * 3; s.giro = giro
        s.pele = mat(nome + "pele", pele, .46, sss=.28); s.pano = mat(nome + "pano", roupa, .9, bump=.35, escala=30); s.calca = mat(nome + "calca", calca, .9, bump=.35, escala=30)
        P = s.pele; g = corpo
        s.corpo = vazio((0, 0, .5), s.raiz)
        tubo(s.pano, [(0, 0, -.06), (0, 0, .12), (0, 0, .3), (0, 0, .47)], [.17 * g, .205 * g, .195 * g, .12], s.corpo, 10)
        tubo(P, [(0, 0, .42), (0, 0, .56)], [.075, .07], s.corpo)
        bola(s.pano, (0, 0, .4), (.165 * g, .125 * g, .09), pai=s.corpo, seg=24); s.cab = vazio((0, 0, .8), s.corpo); s.cab.scale = (cabeca,) * 3; C = s.cab
        bola(P, (0, 0, 0), (.375, .34, .36), pai=C, seg=48); bola(P, (0, -.03, -.13), (.33, .3, .24), pai=C, seg=48)
        bra = mat("branco", (.92, .9, .86), .18); pre = mat("preto", (.004,) * 3, .1); br = mat("brilho", (1, 1, 1), .1, emis=2.5); iri = mat(nome + "iris", iris, .2, emis=brilho)
        s.sob = mat(nome + "sob", sobr, .8); s.olhos, s.pup, s.sobr = [], [], []
        for k in (-1, 1):
            o = vazio((k * .145, -.262, .035), C); s.olhos.append(o); bola(bra, (0, 0, 0), (.112, .075, .125), pai=o)
            q = vazio((0, 0, 0), o); s.pup.append(q); bola(iri, (0, -.064, 0), (.052, .02, .057), pai=q); bola(pre, (0, -.077, 0), (.026, .014, .03), pai=q); bola(br, (-.02, -.09, .022), .01, pai=q, seg=12)
            w = vazio((k * .145, -.33, .2), C); s.sobr.append(w); tubo(s.sob, [(-.1, .02 if k > 0 else .055, 0), (0, -.012, .03), (.1, .055 if k > 0 else .02, 0)], [.013, .024, .013], w)
        bola(P, (0, -.35, -.07), (.045, .045, .035), pai=C)
        s.boca = bola(mat("boca", (.09, .012, .012), .5), (0, -.318, -.19), (.058, .03, .02), pai=C)
        s.sor = tubo(mat('boca', (.09, .012, .012), .5), [(-.115, -.268, -.135), (-.07, -.308, -.185), (0, -.322, -.205), (.07, -.308, -.185), (.115, -.268, -.135)], [.006, .02, .026, .02, .006], C); s.sor.scale = (.001,) * 3
        s.bracos, s.cotov, s.maos = [], [], []
        for k in (-1, 1):
            a = vazio((k * .19, 0, .4), s.corpo); a.rotation_euler = (0, -k * .18, 0); s.bracos.append(a)
            tubo(s.pano if manga else P, [(0, 0, .02), (k * .02, 0, -.2)], [.075, .055], a); bola(s.pano if manga else P, (0, 0, .02), .078, pai=a, seg=20); c = vazio((k * .02, 0, -.2), a); s.cotov.append(c)
            tubo(P, [(0, 0, 0), (0, 0, -.17)], [.052, .042], c); h = vazio((0, 0, -.21), c); s.maos.append(h); bola(P, (0, 0, 0), (.055, .05, .06), pai=h, seg=20)
            for j in range(3): bola(P, (-.03 + j * .03, -.02, -.055), (.017, .02, .036), pai=h, seg=12)
        s.pernas, s.joelhos = [], []
        for k in (-1, 1):
            a = vazio((k * .095, 0, .5), s.raiz); s.pernas.append(a); tubo(s.calca, [(0, 0, .04), (0, 0, -.23)], [.095, .072], a)
            j = vazio((0, 0, -.23), a); s.joelhos.append(j); tubo(P if descalco else s.calca, [(0, 0, 0), (0, 0, -.21)], [.062, .05], j)
            m = P if descalco else mat("bota", (.05, .03, .02), .5); d = pe
            bola(m, (0, d * .075, -.235), (.062, .125, .042), pai=j, seg=24)
            if descalco:
                for q in range(4): bola(P, (-.042 + q * .028, d * .19, -.243), (.017, .028, .02), pai=j, seg=12)
                bola(P, (0, -d * .045, -.225), (.05, .05, .05), pai=j, seg=16)

    def orelhas(s, ponta=False):
        for k in (-1, 1):
            if ponta: o = gota(s.pele, (k * .33, .03, -.04), (.075, .035, .3), (0, k * 1.05, 0), s.cab)
            else: bola(s.pele, (k * .37, .02, -.03), (.06, .045, .09), pai=s.cab)

    def cachos(s, cor=(.018, .011, .008), semente=1):
        r = random.Random(semente); m = mat(s.nome + "cab", cor, .7)
        for i in range(260):
            a = r.uniform(0, 2 * pi); z = r.uniform(.02, 1); q = math.sqrt(1 - z * z); p = Vector((q * cos(a), q * sin(a), z))
            if p.y < -.35 and z < .62: continue
            bola(m, (p.x * .385, p.y * .355 + .02, p.z * .385), r.uniform(.05, .075), pai=s.cab, seg=10)

    def olhar(s, x=0, z=0, abre=1, raiva=0, susto=0):
        for o, p, w, k in zip(s.olhos, s.pup, s.sobr, (-1, 1)):
            o.scale = (1, 1, max(.06, abre * (1 + .1 * susto))); p.location = (x * .045, 0, z * .05)
            w.location = (k * .145, -.33, .2 - .03 * raiva + .05 * susto - .06 * (1 - min(1, abre))); w.rotation_euler = (0, k * (-.35 * raiva + .15 * susto), 0)

    def falar(s, larg=.058, alt=.02, sorriso=False):
        s.boca.scale = (.001,) * 3 if sorriso else (larg, .03, alt); s.sor.scale = (1, 1, 1) if sorriso else (.001,) * 3

    def andar(s, fase, amp=.5, brac=.35):
        for i, k in enumerate((-1, 1)):
            f = fase + (0 if k < 0 else pi); s.pernas[i].rotation_euler.x = -amp * sin(f); s.joelhos[i].rotation_euler.x = amp * 1.3 * max(0, sin(f + 1.9)); s.bracos[i].rotation_euler.x = brac * sin(f)
            s.cotov[i].rotation_euler.x = -.35
        s.corpo.location.z = .5 + .018 * abs(sin(fase)) - .01


class Fogo:
    """Cabelo de fogo: linguas que dancam; ligar(t, vida) atualiza."""

    def __init__(s, pai, n=64, semente=3, m=None, luz_en=22, tam=1):
        r = random.Random(semente); m = m or mat_fogo(); s.l = []; s.tam = tam; s.en = luz_en
        for i in range(n):
            a = r.uniform(0, 2 * pi); z = r.uniform(.08, 1) ** .8; q = math.sqrt(1 - z * z); p = Vector((q * cos(a), q * sin(a), z))
            if p.y < -.45 and z < .55: continue
            o = gota(m, (p.x * .33, p.y * .3 + .03, p.z * .31), 1, pai=pai); alt = r.uniform(.24, .4) + .26 * z * z
            s.l.append((o, p, alt, r.uniform(.055, .095), r.uniform(0, 9), r.uniform(5, 9)))
        bola(mat_fogo("brasa", .5, ((1, .42, .03),) * 3), (0, .045, .06), (.375, .335, .34), pai=pai)
        s.luz = luz("POINT", (0, -.12, .75), luz_en, (1, .42, .1), .22, pai=pai)

    def ligar(s, t, vida=1, vento=0):
        for o, p, alt, g, f, v in s.l:
            d = Vector((p.x * .75 + .16 * sin(t * v + f) + vento, p.y * .55 + .25 + .12 * sin(t * v * .8 + f * 2), .55 + p.z)).normalized()
            o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); k = vida * s.tam * (1 + .22 * sin(t * v * 1.3 + f)); o.scale = (g * (.6 + .4 * vida), g * (.6 + .4 * vida), max(.02, alt * k))
        s.luz.data.energy = s.en * vida * (1 + .12 * sin(t * 13) + .08 * sin(t * 23.7))


def curupira(loc=(0, 0, 0), giro=0, esc=1, luz_en=22):
    g = Gente(loc, giro, esc, pele=(.42, .125, .045), roupa=(.42, .125, .045), calca=(.42, .125, .045), pe=1, iris=(.08, .8, .1), brilho=.55, nome="cur", manga=False, sobr=(.5, .06, .01))
    g.orelhas(True); g.fogo = Fogo(g.cab, luz_en=luz_en)
    fo = mat("tanga", (.05, .16, .025), .7, cor2=(.14, .27, .04), escala=6)
    for i in range(16):
        a = i / 16 * 2 * pi; folha(fo, (.15 * cos(a), .15 * sin(a), .02), (.75, .34, .3), (-1.25, 0, a - pi / 2), g.corpo)
    pin = mat("pintura", (.03, .008, .004), .7)
    for k in (-1, 1):
        for z in (-.07, -.115): tubo(pin, [(k * .17, -.312, z), (k * .24, -.275, z + .005), (k * .3, -.2, z + .015)], [.007, .011, .005], g.cab)
    dente = mat("branco", (.92, .9, .86), .18); g.dentes = [gota(dente, (k * .028, -.342, -.178), (.011, .009, .034), (pi, 0, 0), g.cab) for k in (-1, 1)]
    return g


def lanterna(pai, loc=(0, 0, 0), en=26):
    e = vazio(loc, pai); f = mat("ferro", (.05, .04, .035), .4); disco(f, (0, 0, 0), (.06, .06, .03), pai=e); disco(f, (0, 0, .17), (.05, .05, .03), pai=e)
    for i in range(4): a = i * pi / 2 + .4; tubo(f, [(.052 * cos(a), .052 * sin(a), 0), (.052 * cos(a), .052 * sin(a), .17)], [.005, .005], e, 2)
    bola(mat("chama", (1, .5, .12), .4, emis=26, nevoa=False), (0, 0, .085), (.026, .026, .05), pai=e, seg=16)
    tubo(f, [(-.05, 0, .18), (0, 0, .27), (.05, 0, .18)], [.005] * 3, e, 2); e2 = luz("POINT", (0, 0, .09), en, (1, .52, .2), .06, pai=e); return e, e2


def cacador(loc=(0, 0, 0), giro=0, esc=1.42, en=26):
    g = Gente(loc, giro, esc, pele=(.5, .27, .17), roupa=(.13, .15, .06), calca=(.1, .075, .045), cabeca=.74, descalco=False, corpo=1.28, nome="cac")
    g.orelhas(); C = g.cab; pa = mat("chap", (.2, .115, .05), .9, bump=.4, escala=24); ba = mat("barba", (.05, .025, .012), .9, bump=.8, escala=40)
    disco(pa, (0, .02, .2), (.56, .52, .035), (-.12, 0, 0), C); bola(pa, (0, .04, .24), (.36, .34, .26), pai=C); disco(mat("fita", (.05, .02, .01), .7), (0, .035, .25), (.366, .345, .06), (-.12, 0, 0), C)
    bola(ba, (0, -.09, -.24), (.31, .27, .2), pai=C)
    for k in (-1, 1): bola(ba, (k * .07, -.335, -.13), (.085, .035, .032), (0, k * .35, 0), C)
    g.boca.location = (0, -.352, -.185); m = mat("madeira", (.12, .055, .025), .5); f = mat("ferro", (.05, .04, .035), .4)
    tubo(m, [(-.2, .2, -.02), (-.1, .21, .17)], [.045, .03], g.corpo); tubo(f, [(-.1, .21, .17), (.24, .22, .8)], [.02, .018], g.corpo)
    tubo(mat("couro", (.09, .04, .02), .6), [(-.23, -.17, .08), (-.06, -.3, .24), (.1, -.25, .38), (.17, -.08, .47)], [.02] * 4, g.corpo, 3)
    g.lan, g.lanluz = lanterna(g.maos[0], (0, -.02, -.34), en); return g


def menino(loc=(0, 0, 0), giro=0, esc=1):
    g = Gente(loc, giro, esc, roupa=(.75, .5, .06), calca=(.04, .1, .22), nome="men"); g.orelhas(); g.cachos(); return g


def capivara(loc, giro=0, esc=1):
    e = vazio(loc); e.rotation_euler = (0, 0, giro); e.scale = (esc,) * 3; p = mat("capi", (.2, .1, .045), .9, bump=.9, escala=45, cor2=(.3, .17, .08)); s = mat("capf", (.06, .03, .02), .5); b = mat("preto", (.004,) * 3, .1)
    bola(p, (0, .25, .4), (.27, .46, .28), pai=e); bola(p, (0, -.22, .55), (.18, .22, .19), pai=e); bola(p, (0, -.4, .5), (.13, .16, .135), pai=e); bola(s, (0, -.54, .52), (.075, .03, .05), pai=e)
    for k in (-1, 1):
        bola(b, (k * .15, -.3, .63), .025, pai=e, seg=12); bola(p, (k * .12, -.12, .73), (.035, .03, .05), pai=e, seg=12)
        for y in (-.05, .5): tubo(p, [(k * .14, y, .3), (k * .14, y, .03)], [.08, .06], e)
    return e


# ------------------------------------------------------------------ mata
def chao(cor=(.075, .048, .024), cor2=(.045, .1, .025), tam=34, n=150):
    m = mat("chao", cor, .85, bump=.9, escala=3, cor2=cor2)
    def f(bm):
        bmesh.ops.create_grid(bm, x_segments=n, y_segments=n, size=tam / 2)
        for v in bm.verts: v.co.z = altura(v.co.x, v.co.y)
    return _por(_malha("chao", f), m)


def altura(x, y):
    d = math.hypot(x, y); return noise.noise(Vector((x * .35, y * .35, 1.5))) * .28 * suave(1.2, 5, d) + noise.noise(Vector((x * 1.8, y * 1.8, 7))) * .025


def arvore(x, y, r=.35, alt=9, rnd=random, cipo=True):
    m = mat("casca", (.075, .042, .022), .9, bump=1, escala=5, cor2=(.17, .12, .07), estica=(3, 3, .7)); z = altura(x, y); dx, dy = rnd.uniform(-.5, .5), rnd.uniform(-.5, .5)
    tubo(m, [(x, y, z - .3), (x, y, z + .5), (x + dx * .3, y + dy * .3, z + alt * .4), (x + dx, y + dy, z + alt)], [r * 1.5, r * 1.05, r * .85, r * .6], res=8)
    for i in range(5):
        a = i / 5 * 2 * pi + rnd.uniform(-.4, .4); L = r * rnd.uniform(2.2, 3.4)
        tubo(m, [(x + cos(a) * r * .5, y + sin(a) * r * .5, z + r * 1.9), (x + cos(a) * r * 1.3, y + sin(a) * r * 1.3, z + r * .5), (x + cos(a) * L, y + sin(a) * L, z - .06)], [r * .38, r * .33, r * .1], res=4)
    if cipo:
        c = mat("cipo", (.03, .06, .015), .9)
        for i in range(2): a = rnd.uniform(0, 6.28); tubo(c, [(x + cos(a) * r, y + sin(a) * r, 7), (x + cos(a) * r * 1.8, y + sin(a) * r * 1.8, 3 + rnd.random()), (x + cos(a) * r * 1.3, y + sin(a) * r * 1.3, rnd.uniform(.8, 2))], [.022] * 3, res=2)


def moita(x, y, esc=1, rnd=random, cor="v1"):
    m = mat("fol" + cor, *{"v1": ((.03, .12, .03), .5), "v2": ((.07, .19, .03), .5), "v3": ((.02, .1, .08), .45)}[cor], cor2={"v1": (.07, .22, .05), "v2": (.17, .33, .06), "v3": (.05, .21, .14)}[cor], escala=4, luz_dentro=.35)
    z = altura(x, y) - .03; k = rnd.randint(9, 13)
    for i in range(k):
        s = esc * rnd.uniform(.6, 1.1); folha(m, (x, y, z), (s * rnd.uniform(.8, 1.5), s, s * rnd.uniform(1, 1.8)), (rnd.uniform(.05, .6), 0, i / k * 2 * pi + rnd.uniform(-.3, .3)))


def mata(semente, livres, nev=((.02, .05, .09), .05), arv=26, moi=60, raio=11, ceu=(.012, .03, .06), forca=1.5, sombra=0):
    """livres: [(x0,y0,x1,y1,raio)] corredores sem arvore (personagens e camera)."""
    rnd = random.Random(semente); chao()
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; bg = next(q for q in w.node_tree.nodes if q.type == "BACKGROUND"); cinema.degrade(tuple(1.25 * c for c in mix(ceu, nev[0], .5)), tuple(.35 * c for c in ceu), forca); m_ = max(nev[0]) or 1; raios(tuple(c / m_ for c in nev[0]), min(.36, .13 + .9 * m_), semente=semente)
    def dist(x, y):
        d = 99
        for a, b, c, e, r in livres:
            v = Vector((c - a, e - b)); p = Vector((x - a, y - b)); L = v.length_squared; u = max(0, min(1, p.dot(v) / L)) if L else 0; d = min(d, (p - v * u).length - r)
        return d
    n = tent = 0
    while n < arv and tent < 900:
        tent += 1; x, y = rnd.uniform(-raio, raio), rnd.uniform(-raio, raio); r = rnd.uniform(.16, .5)
        if dist(x, y) < r + .25: continue
        arvore(x, y, r, rnd.uniform(7, 10), rnd); n += 1
    n = tent = 0
    while n < moi and tent < 900:
        tent += 1; x, y = rnd.uniform(-3.6, 3.6), rnd.uniform(-1.6, 6.5)
        if dist(x, y) < rnd.random() * .3 - .1: continue
        moita(x, y, rnd.uniform(.4, .8) + .09 * max(0, y), rnd, rnd.choice(("v1", "v2", "v2", "v3"))); n += 1
    for i in range(8): arvore(-4.4 + i * 1.25 + rnd.uniform(-.4, .4), rnd.uniform(6, 9), rnd.uniform(.25, .5), 10, rnd)
    g = mat("capim", (.035, .08, .015), .7, cor2=(.09, .15, .03), escala=5)
    for i in range(260):
        x, y = rnd.uniform(-3, 3), rnd.uniform(-3, 4.5); d = dist(x, y)
        if d < -.75: continue
        folha(g, (x, y, altura(x, y) - .01), (rnd.uniform(.12, .3), rnd.uniform(.12, .28), rnd.uniform(.4, .9)), (rnd.uniform(.5, 1.1), 0, rnd.uniform(0, 6.28)))
    return rnd


def ceu_lua(loc=(2.5, 22, 9), r=1.5, cor=(1, .93, .75), f=3):
    bola(mat("lua", cor, 1, emis=f, nevoa=False), loc, r)


def vagalumes(rnd, n=22, caixa_=(-3, 3, -1, 5, .3, 2.6)):
    m = mat("vaga", (.7, 1, .25), 1, emis=14, nevoa=False); L = []
    for i in range(n):
        a, b, c, d, e, f = caixa_; p = (rnd.uniform(a, b), rnd.uniform(c, d), rnd.uniform(e, f)); L.append((bola(m, p, rnd.uniform(.008, .016), seg=8), p, rnd.uniform(0, 9)))
    def anda(t):
        for o, p, f in L: o.location = (p[0] + .18 * sin(t * .9 + f), p[1] + .12 * cos(t * .7 + f), p[2] + .1 * sin(t * 1.3 + f * 2))
    return anda


def pegada(x, y, giro, esc=1, brilho=1.1):
    brilho *= .28
    """Pegada em brasa; os dedos apontam para -Y quando giro=0."""
    m = mat("pegada", (1, .13, .005), .7, emis=brilho); b = mat("lama", (.012, .008, .005), .35); e = vazio((x, y, altura(x, y) + .012)); e.rotation_euler = (0, 0, giro); e.scale = (esc,) * 3
    bola(b, (0, 0, -.004), (.1, .185, .012), pai=e, seg=24); bola(m, (0, -.045, .002), (.055, .075, .012), pai=e, seg=20); bola(m, (0, .09, .002), (.042, .05, .012), pai=e, seg=20)
    for q in range(4): bola(m, (-.045 + q * .03, -.15 + abs(q - 1.2) * .008, .002), (.015, .02, .01), pai=e, seg=10)
    return e


def olhos_no_escuro(rnd, pts, cor=(.9, .7, .1)):
    """Pares de olhos que acendem; devolve acender(u)."""
    m = mat("olhosesc", cor, .4, emis=1.1, nevoa=False); L = []
    for i, p in enumerate(pts):
        e = vazio(p); g = rnd.uniform(.7, 1.3)
        for k in (-1, 1): bola(m, (k * .085 * g, 0, 0), (.036 * g, .02, .042 * g), (0, k * .35, 0), e, 14)
        L.append((e, rnd.uniform(0, .75), rnd.uniform(0, 9)))
    def acender(u, t):
        for e, q, f in L:
            a = suave(q, q + .1, u); pisca = 0 if sin(t * 1.1 + f) > .985 else 1; e.scale = (1, 1, max(.001, a * pisca)) if a > 0 else (.001,) * 3
    return acender


def moldura(cam, semente=1, cor=(.0012, .004, .0025)):
    """Folhas desfocadas presas na camera, nos cantos: da profundidade."""
    r = random.Random(semente); m = mat("mold", cor, 1, nevoa=False, spec=0); L = []
    for sx, sy in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
        for i in range(5 if sy > 0 else 3):
            a = math.atan2(-sy * .62, -sx * .5) + r.uniform(-.7, .7); o = folha(m, (sx * .4, sy * (.64 if sy > 0 else .66), -1.05 + r.uniform(-.05, .05)), (r.uniform(.26, .4), r.uniform(.2, .34), .25), (0, 0, a - pi / 2), cam.o); L.append((o, a - pi / 2, r.uniform(0, 6)))
    def balanca(t):
        for o, a, f in L: o.rotation_euler.z = a + .05 * sin(t * 1.4 + f)
    return balanca
