"""Elenco do palco 3D. Todo ator tem: raiz, olhar(x, z, abre, raiva, susto), falar(boca 0..1, sorriso), gesto(t, tipo, k), altura (onde fica o rosto)."""
from pecas import *
import bpy
from base import _por, _malha


class Rosto:
    """Olhos, sobrancelhas, palpebras e boca para por em qualquer coisa (comida, objeto). Virado para -Y."""

    def __init__(s, pai, loc=(0, 0, 0), tam=1, dist=.2, iris=(.1, .045, .015), cor=(.5, .1, .05), cor_boca=(.12, .01, .015), sobr=(.03, .015, .01), cilios=False, nome="r"):
        s.e = vazio(loc, pai); s.e.scale = (tam,) * 3; s.d = dist; E = s.e; s.olhos, s.pup, s.sobr, s.palp = [], [], [], []
        bra = mat("branco", (.93, .92, .9), .12, liso=True); pre = mat("preto", (.004,) * 3, .06, liso=True); br = mat("brilho", (1, 1, 1), .1, emis=2.5); ir = mat(nome + "iris", iris, .12, emis=.05); pele = mat(nome + "palp", cor, .5, sss=.15); so = mat(nome + "sob", sobr, .7)
        for k in (-1, 1):
            o = vazio((k * dist, 0, 0), E); s.olhos.append(o); bola(bra, (0, 0, 0), (.155, .1, .175), pai=o, seg=36); q = vazio((0, 0, 0), o); s.pup.append(q)
            bola(ir, (0, -.076, 0), (.088, .036, .095), pai=q, seg=28); bola(pre, (0, -.096, 0), (.05, .024, .056), pai=q, seg=20); bola(br, (-.03, -.118, .035), .017, pai=q, seg=12); bola(br, (.028, -.116, -.03), .008, pai=q, seg=8)
            p = vazio((k * dist, 0, 0), E); s.palp.append(p); bola(pele, (0, .012, .0), (.17, .105, .19), pai=p, seg=28)
            w = vazio((k * dist, -.075, .245), E); s.sobr.append(w); tubo(so, [(-.13, .025, -.005), (0, 0, .025), (.13, .025, -.005)], [.018, .034, .018], w)
            if cilios:
                for j in (-1, 0, 1): tubo(so, [(j * .06 + k * .05, -.05, .16), (j * .085 + k * .085, -.09, .215)], [.011, .005], o, 3)
        B = s.b = vazio((0, -.02, -.27), E); s.fundo = bola(mat("bocaf", cor_boca, .5), (0, 0, 0), (.14, .035, .02), pai=B, seg=32); s.dente = caixa(mat("dentes", (.93, .92, .88), .2, liso=True), (0, -.012, .06), (.17, .04, .05), pai=B); s.lingua = bola(mat("linguaf", (.75, .12, .14), .4, sss=.2), (0, -.012, -.07), (.075, .035, .035), pai=B, seg=20)
        la = mat(nome + "labio", mix(cor, (.05, .005, .005), .55), .45); s.sor = tubo(la, [(-.17, .02, .05), (-.09, -.015, -.02), (0, -.028, -.042), (.09, -.015, -.02), (.17, .02, .05)], [.006, .021, .027, .021, .006], B); s.tri = tubo(la, [(-.12, .01, -.05), (0, -.022, .012), (.12, .01, -.05)], [.007, .024, .007], B); s.falar(0)

    def olhar(s, x=0, z=0, abre=1, raiva=0, susto=0):
        for o, p, q, w, k in zip(s.olhos, s.pup, s.palp, s.sobr, (-1, 1)):
            g = 1 + .16 * susto; o.scale = (g, 1, g); p.location = (x * .05, 0, z * .055); f = 1 / (1 + .35 * susto); p.scale = (f, 1, f)
            a = max(0, min(1, abre - .12 * raiva)); q.location = (k * s.d, .012 + .02 * a, .17 * a ** .8 * 1.12); q.scale = (1, 1, 1) if a < .95 else (.0001,) * 3; w.location = (k * s.d, -.075, .245 + .06 * susto - .055 * raiva - .05 * (1 - min(1, abre))); w.rotation_euler = (0, k * (-.42 * raiva + .22 * susto), 0)

    def falar(s, b=0, humor=0, larg=1):
        """b: abertura 0..1; humor: 1 sorri, -1 triste"""
        if b < .06:
            s.fundo.scale = s.dente.scale = s.lingua.scale = (.0001,) * 3; s.sor.scale = (1, 1, 1) if humor >= 0 else (.0001,) * 3; s.tri.scale = (1, 1, 1) if humor < 0 else (.0001,) * 3
        else:
            s.sor.scale = s.tri.scale = (.0001,) * 3; g = max(0, b - .85); h = .03 + .125 * min(b, .95) + .05 * g; w = (.125 + .025 * max(0, humor) - .025 * min(b, .85) + .16 * g) * larg; s.fundo.scale = (w, .035, h); s.dente.location.z = h * .72; s.dente.scale = (w * 1.25, .04, min(.045, h * .5)); s.lingua.location.z = -h * .55; s.lingua.scale = (w * .6, .034, h * .38)


class Ator:
    """Base: respira, pula, gesticula. Bracinhos e perninhas de tubo servem para qualquer comida."""

    def __init__(s, loc, giro, esc, nome, cor, cor_membro=None, larg=.45, ombro=.62, quadril=.12, alto=.9):
        s.nome = nome; s.raiz = vazio(loc); s.raiz.rotation_euler = (0, 0, giro); s.raiz.scale = (esc,) * 3; s.giro = giro; s.esc = esc; s.corpo = vazio((0, 0, quadril), s.raiz); s.zc = quadril; s.altura = alto; s.larg = larg; s.loc = Vector(loc)
        m = mat(nome + "membro", cor_membro or mix(cor, (0, 0, 0), .35), .5, sss=.12); s.bracos, s.cotov = [], []; lu = mat("luva", (.92, .9, .86), .5, sss=.12)
        for k in (-1, 1):
            a = vazio((k * larg, -.02, ombro - quadril), s.corpo); s.bracos.append(a); tubo(m, [(0, 0, 0), (k * .06, 0, -.1), (k * .07, 0, -.2)], [.04, .035, .033], a); c = vazio((k * .07, 0, -.2), a); s.cotov.append(c); tubo(m, [(0, 0, 0), (0, 0, -.18)], [.033, .03], c)
            h = vazio((0, 0, -.22), c); bola(lu, (0, 0, 0), (.068, .055, .07), pai=h, seg=20); bola(lu, (-k * .055, -.03, .02), (.026, .026, .042), (0, -k * .7, 0), h, 12)
            for j in range(3): bola(lu, (-.04 + j * .04, -.012, -.065), (.022, .026, .036), pai=h, seg=12)
            tubo(m, [(k * larg * .42, 0, quadril + .08), (k * larg * .42, 0, .04)], [.045, .04], s.raiz); bola(mat(nome + "pe", mix(cor, (0, 0, 0), .6), .4), (k * larg * .42, -.05, .035), (.075, .115, .045), pai=s.raiz, seg=20)

    def olhar(s, *a, **k): s.rosto.olhar(*a, **k)
    def falar(s, *a, **k): s.rosto.falar(*a, **k)

    def gesto(s, t, tipo="parado", k=0, fala=0):
        """tipo: parado, explica, bravo, medo, festa, triste, aponta, pensa"""
        r = sin(t * 2.1 + len(s.nome)); f = fala; e = s.corpo; pulo = 0; inc = .02 * r; est = 1 + .012 * r + .035 * f
        L, R = (.12 + .04 * r, 0), (.12 - .04 * r, 0); cl = cr = -.25
        if tipo == "explica": a = sin(t * 5.2); L = (.35 + .2 * a, -.7 - .25 * a); R = (.35 - .2 * a, -.55 + .3 * a); cl = cr = -1.1; inc = .05 * sin(t * 2.6)
        elif tipo == "bravo": a = sin(t * 11); L = (.75, .2 + .1 * a); R = (.75, .2 - .1 * a); cl = cr = -1.7; inc = .03 * a; est += .02 * a; pulo = .02 * abs(a)
        elif tipo == "medo": a = sin(t * 26); L = (.1, -1.5 + .05 * a); R = (.1, -1.5 - .05 * a); cl = cr = -1.3; inc = .012 * a; est -= .05
        elif tipo == "festa": a = sin(t * 9); L = (2.5 + .25 * a, 0); R = (2.5 - .25 * a, 0); cl = cr = -.3; pulo = .13 * abs(sin(t * 6)); inc = .07 * sin(t * 6)
        elif tipo == "triste": L = R = (.03, .1); cl = cr = 0; inc = .02 * r; est -= .05
        elif tipo == "aponta": L = (.12, 0); R = (.5, -1.45 + .06 * sin(t * 7)); cr = -.1
        elif tipo == "pensa": L = (.15, -.5); cl = -1.2; R = (-.15, -1.0); cr = -2.0
        for b, c, (ab, fr), cc, q in zip(s.bracos, s.cotov, (L, R), (cl, cr), (-1, 1)): b.rotation_euler = (fr, -q * ab, 0); c.rotation_euler = (cc, 0, 0)
        e.rotation_euler = (0, inc, 0); v = est; e.scale = (1 / math.sqrt(v), 1 / math.sqrt(v), v); s.raiz.location.z = s.loc.z + pulo * s.esc


def _molda(m, f, pai, seg=56, nome="m", loc=(0, 0, 0)):
    """Esfera deformada por f(direcao) -> ponto. Serve para fruta, legume, pudim."""
    me = bpy.data.meshes.new(nome); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg * 2 // 3, radius=1)
    for v in bm.verts: v.co = Vector(f(v.co.copy()))
    bm.to_mesh(me); bm.free(); me.materials.append(None)
    for p in me.polygons: p.use_smooth = True
    return _por(me, m, loc, 1, (0, 0, 0), pai)


# ================================================================= REALITY DA GELADEIRA
def tomate(loc=(0, 0, 0), giro=0, esc=1):
    s = Ator(loc, giro, esc, "tomate", (.8, .03, .015), (.09, .22, .03), .5, .5, .16, .62); m = mat("tomate", (.78, .028, .012), .16, sss=.25, cor2=(.86, .07, .015), escala=2)
    def f(v): a = math.atan2(v.y, v.x); r = 1 + .045 * cos(5 * a) * (1 - abs(v.z)) ** .4; z = v.z * .84 - .13 * math.exp(-((v.x ** 2 + v.y ** 2) / .05)) * (1 if v.z > 0 else -.5); return (v.x * .52 * r, v.y * .48 * r, z * .5 + .45)
    _molda(m, f, s.corpo); v = mat("cabinho", (.05, .2, .02), .6, luz_dentro=.2); tubo(v, [(0, 0, .8), (.02, 0, .92), (.07, 0, .98)], [.035, .026, .03], s.corpo)
    for i in range(6): folha(v, (0, 0, .82), (.62, .36, .3), (.12, 0, i * pi / 3 + .3), s.corpo)
    s.rosto = Rosto(s.corpo, (0, -.45, .5), .95, .17, (.12, .05, .01), (.78, .03, .015), nome="tomate"); return s


def queijo(loc=(0, 0, 0), giro=0, esc=1):
    """Gorgo, o gorgonzola veterano: fatia triangular em pe, miolo creme com veios azuis e casca marrom."""
    s = Ator(loc, giro, esc, "queijo", (.86, .82, .7), (.42, .3, .2), .36, .42, .16, .62); m = mat("queijo", (.9, .86, .74), .55, bump=.6, escala=5, sss=.35, cor2=(.8, .78, .7)); ca = mat("casca", (.34, .19, .09), .8, bump=.9, escala=9, cor2=(.46, .3, .16)); ve = mat("veio", (.08, .2, .3), .8, bump=.6, escala=20, cor2=(.16, .34, .38))
    def prisma(P, y0, y1, bev, mt, nome):
        me = bpy.data.meshes.new(nome); bm = bmesh.new(); A = [bm.verts.new((x, y0, z)) for x, z in P]; B = [bm.verts.new((x, y1, z)) for x, z in P]; bm.faces.new(A); bm.faces.new(B[::-1]); n = len(P)
        for i in range(n): bm.faces.new((A[(i + 1) % n], A[i], B[i], B[(i + 1) % n]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=5, affect="EDGES", profile=.5); bm.to_mesh(me); bm.free(); me.materials.append(None)
        for p in me.polygons: p.use_smooth = True
        return _por(me, mt, pai=s.corpo)
    prisma([(-.56, 0), (.56, 0), (.16, 1.18), (-.02, 1.24)], -.27, .27, .07, m, "fatia"); prisma([(-.6, -.03), (.6, -.03), (.57, .13), (-.57, .13)], -.3, .3, .05, ca, "casca")
    for P in (((-.36, .2), (-.28, .28), (-.3, .36)), ((.38, .22), (.32, .32), (.33, .42), (.28, .5)), ((.0, 1.04), (.06, .97), (.03, .9)), ((.1, .2), (.2, .24), (.3, .2))): tubo(ve, [(x, -.268, z) for x, z in P], [.016, .03, .022, .012][:len(P)], s.corpo, 4)
    [bola(ve, (x, -.262, z), (r, .02, r * .7), pai=s.corpo, seg=16) for x, z, r in ((-.2, .22, .03), (.2, .8, .025), (.02, .26, .03))]; ch = mat("chapeuq", (.12, .1, .16), .8, bump=.4, escala=30); disco(ch, (.07, 0, 1.17), (.27, .24, .03), (0, .12, 0), s.corpo); disco(ch, (.085, 0, 1.27), (.16, .15, .18), (0, .12, 0), s.corpo); disco(mat("fitaq", (.6, .06, .08), .6), (.075, 0, 1.2), (.166, .156, .05), (0, .12, 0), s.corpo)
    bi = mat("bigodeq", (.2, .28, .34), .8, bump=.5, escala=40); s.rosto = Rosto(s.corpo, (.02, -.285, .66), .74, .15, (.05, .2, .12), (.84, .8, .68), sobr=(.16, .24, .3), nome="queijo"); [tubo(bi, [(.02 + k * .02, -.36, .535), (.02 + k * .12, -.355, .555), (.02 + k * .23, -.31, .515), (.02 + k * .27, -.3, .56)], [.03, .036, .02, .006], s.corpo, 5) for k in (-1, 1)]; s.rosto.b.location.z = -.31; return s


def ovo(loc=(0, 0, 0), giro=0, esc=1):
    s = Ator(loc, giro, esc, "ovo", (.85, .62, .45), (.6, .4, .28), .36, .45, .16, .62); m = mat("ovo", (.86, .64, .47), .42, sss=.35)
    _molda(m, lambda v: (v.x * .37 * (1 - .16 * v.z), v.y * .36 * (1 - .16 * v.z), v.z * .5 + .48), s.corpo); s.rosto = Rosto(s.corpo, (0, -.33, .52), .85, .165, (.08, .16, .3), (.86, .64, .47), nome="ovo"); ra = mat("rachado", (.3, .18, .1), .8)
    tubo(ra, [(.1, -.25, .84), (.16, -.29, .77), (.12, -.31, .73), (.2, -.31, .66)], [.004, .009, .007, .003], s.corpo, 3); return s


def pudim(loc=(0, 0, 0), giro=0, esc=1):
    """A influencer da casa: treme inteira."""
    s = Ator(loc, giro, esc, "pudim", (.85, .5, .12), (.45, .2, .03), .52, .42, .16, .5); m = mat("pudim", (.9, .56, .16), .14, sss=.55, cor2=(.95, .66, .24), escala=3); c = mat("calda", (.23, .055, .004), .05, sss=.1)
    def forma(v, inch=0):
        z = max(-1, min(1, v.z)); r = .54 - .13 * (z + 1) / 2 + inch; q = (1 - abs(z) ** 9) ** .25 if abs(z) < 1 else 0; a = math.atan2(v.y, v.x); r *= 1 + .02 * cos(12 * a); return (r * q * cos(a), r * q * sin(a), z * .36 + .37)
    s.p = _molda(m, forma, s.corpo)
    def cal(v): a = math.atan2(v.y, v.x); e = .17 + .11 * sin(4 * a + 1) + .07 * sin(7 * a); z = v.z; x, y, zz = forma(Vector((v.x, v.y, z)), .014); piso = .73 - e; return (x, y, max(zz, piso) + .012 if zz < piso else zz + .014)
    _molda(c, cal, s.corpo); disco(mat("prato", (.75, .8, .86), .12, liso=True), (0, 0, .0), (.68, .66, .035), pai=s.corpo); bola(mat("cereja", (.6, .005, .02), .08, sss=.2), (0, 0, .82), .085, pai=s.corpo); tubo(mat("cabinho", (.05, .2, .02), .6), [(0, 0, .88), (.05, 0, 1.0), (.12, 0, 1.06)], [.01, .009, .012], s.corpo, 3)
    s.rosto = Rosto(s.corpo, (0, -.5, .4), .82, .175, (.12, .3, .06), (.85, .5, .14), cilios=True, nome="pudim"); base_ = s.gesto
    def g(t, tipo="parado", k=0, fala=0): base_(t, tipo, k, fala); w = .035 * sin(t * 9) + .05 * fala * sin(t * 21); s.p.scale = (1 + w * .5, 1 + w * .5, 1 - w)
    s.gesto = g; return s


def leite(loc=(0, 0, 0), giro=0, esc=1):
    s = Ator(loc, giro, esc, "leite", (.85, .9, .95), (.1, .28, .6), .4, .72, .16, .85); a = mat("caixal", (.9, .92, .94), .32); b = mat("caixaz", (.03, .2, .62), .3); caixa(a, (0, 0, .5), (.7, .56, 1.0), pai=s.corpo); caixa(b, (0, 0, .13), (.715, .575, .26), pai=s.corpo)
    me = bpy.data.meshes.new("telh"); bm = bmesh.new(); P = [(-.35, -.28, 1), (.35, -.28, 1), (.35, .28, 1), (-.35, .28, 1), (-.35, 0, 1.26), (.35, 0, 1.26)]; V = [bm.verts.new(p) for p in P]
    for q in ((0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)): bm.faces.new([V[i] for i in q])
    bm.to_mesh(me); bm.free(); me.materials.append(None); _por(me, b, pai=s.corpo); caixa(a, (0, 0, 1.3), (.7, .05, .14), pai=s.corpo); disco(mat("tampa", (.85, .06, .03), .3), (.12, -.17, 1.16), (.085, .085, .1), (.75, 0, 0), s.corpo)
    letra("VENCE AMANHÃ", (0, -.295, .13), .092, mat("letrab", (1, 1, 1), .5, liso=True), pai=s.corpo); s.rosto = Rosto(s.corpo, (0, -.285, .68), .88, .165, (.04, .14, .4), (.88, .9, .93), sobr=(.03, .12, .4), nome="leite"); return s


def pimenta(loc=(0, 0, 0), giro=0, esc=1):
    s = Ator(loc, giro, esc, "pimenta", (.8, .02, .01), (.5, .01, .01), .3, .6, .16, .78); m = mat("pimenta", (.74, .012, .008), .07, sss=.2, cor2=(.85, .06, .01), escala=2)
    def f(v): z = (v.z + 1) / 2; r = .3 * (sin(pi * min(1, z * .82 + .16)) ** .7); a = math.atan2(v.y, v.x); return (r * cos(a) * 1.05 + .1 * (1 - z) ** 2 * -1, r * sin(a), z * 1.08 - .02)
    _molda(m, f, s.corpo); v = mat("cabinho", (.05, .2, .02), .6, luz_dentro=.2); bola(v, (0, 0, 1.0), (.2, .19, .09), pai=s.corpo, seg=24); tubo(v, [(0, 0, 1.03), (.02, 0, 1.18), (.12, 0, 1.28)], [.04, .03, .036], s.corpo)
    s.rosto = Rosto(s.corpo, (0, -.29, .64), .78, .15, (.3, .12, .01), (.74, .012, .008), cilios=True, nome="pimenta"); return s


def brocolis(loc=(0, 0, 0), giro=0, esc=1):
    s = Ator(loc, giro, esc, "brocolis", (.1, .35, .06), (.2, .42, .1), .3, .42, .16, .45); c = mat("caule", (.3, .5, .16), .5, sss=.25, cor2=(.4, .6, .24), escala=4); m = mat("florete", (.035, .2, .03), .85, bump=1, escala=34, cor2=(.09, .32, .06)); tubo(c, [(0, 0, 0), (0, 0, .3), (0, 0, .62)], [.27, .25, .33], s.corpo, 12); R = random.Random(2)
    for i in range(46):
        a = R.uniform(0, 2 * pi); z = R.uniform(-.2, 1); q = math.sqrt(max(0, 1 - z * z)); p = Vector((q * cos(a) * .5, q * sin(a) * .44, .84 + z * .34))
        if p.y < -.24 and p.z < .74: continue
        bola(m, p, R.uniform(.12, .18), pai=s.corpo, seg=18)
    s.rosto = Rosto(s.corpo, (0, -.265, .38), .74, .15, (.12, .06, .015), (.32, .52, .18), sobr=(.03, .12, .02), nome="brocolis"); return s


def cenoura(loc=(0, 0, 0), giro=0, esc=1):
    s = Ator(loc, giro, esc, "cenoura", (.9, .3, .02), (.75, .22, .02), .28, .7, .16, .92); m = mat("cenoura", (.88, .26, .015), .4, bump=.35, escala=3, sss=.3, cor2=(.95, .38, .04), estica=(.4, .4, 7))
    def f(v): z = (v.z + 1) / 2; r = (.1 + .23 * z ** .7) * (1 - max(0, abs(v.z) - .9) * 6 if abs(v.z) > .9 else 1); a = math.atan2(v.y, v.x); return (r * cos(a), r * sin(a), z * 1.12)
    _molda(m, f, s.corpo); v = mat("rama", (.06, .28, .03), .5, luz_dentro=.35); R = random.Random(3)
    for i in range(13): folha(v, (0, 0, 1.08), (.5, .52, 1.5), (R.uniform(.75, 1.25), 0, R.uniform(0, 6.28)), s.corpo)
    fa = mat("faixa", (.05, .45, .75), .8, bump=.4, escala=40); tubo(fa, [(.335 * cos(i / 14 * 2 * pi), .335 * sin(i / 14 * 2 * pi), 1.0) for i in range(16)], [.045] * 16, s.corpo); s.rosto = Rosto(s.corpo, (0, -.3, .72), .8, .15, (.05, .22, .1), (.88, .28, .02), nome="cenoura"); return s


def pinguim(loc=(0, 0, 0), giro=0, esc=1):
    """O apresentador: o pinguim de louca que mora em cima da geladeira."""
    s = Ator(loc, giro, esc, "pinguim", (.02, .025, .04), (.02, .025, .04), .37, .72, .1, .92); p = mat("louca", (.012, .016, .03), .05, liso=True); b = mat("loucab", (.92, .92, .9), .06, liso=True); l = mat("loucal", (.95, .42, .02), .12, liso=True)
    _molda(p, lambda v: (v.x * (.4 - .05 * v.z), v.y * .36, v.z * .46 + .46), s.corpo); _molda(b, lambda v: (v.x * .31, v.y * .25 - .135, v.z * .39 + .42), s.corpo); bola(p, (0, 0, .98), (.33, .31, .31), pai=s.corpo, seg=48); bola(b, (0, -.09, .93), (.27, .245, .23), pai=s.corpo, seg=40)
    g = mat("gravata", (.75, .02, .05), .5)
    for k in (-1, 1): gota(g, (0, -.35, .66), (.07, .045, .17), (0, k * pi / 2, 0), s.corpo)
    bola(g, (0, -.37, .66), .042, pai=s.corpo, seg=16); disco(p, (0, 0, 1.24), (.3, .3, .03), (.0, .08, 0), s.corpo); disco(p, (.01, 0, 1.38), (.2, .2, .28), (0, .08, 0), s.corpo); disco(g, (0, 0, 1.29), (.205, .205, .06), (0, .08, 0), s.corpo)
    s.rosto = Rosto(s.corpo, (0, -.29, 1.02), .62, .16, (.03, .02, .015), (.9, .9, .88), nome="pinguim"); R = s.rosto; s.bico = [gota(l, (0, -.31, .9), (.085, .05, .2), (pi / 2 + .08, 0, 0), s.corpo), gota(l, (0, -.31, .885), (.075, .04, .16), (pi / 2 - .02, 0, 0), s.corpo)]
    def falar(b=0, humor=0, larg=1): R.falar(0, 0); R.sor.scale = R.tri.scale = (.0001,) * 3; s.bico[1].rotation_euler.x = pi / 2 - .02 + .55 * b * -1; s.bico[0].rotation_euler.x = pi / 2 + .08 + .1 * b
    s.falar = falar; falar(); m = mat("microf", (.05, .05, .06), .3); h = s.cotov[1]; tubo(m, [(0, -.03, -.27), (0, -.03, -.08)], [.022, .026], h); bola(mat("microb", (.4, .42, .45), .35, bump=.8, escala=60), (0, -.03, -.05), .05, pai=h, seg=20); return s


def letra(txt, loc, tam, m, rot=(pi / 2, 0, 0), pai=None, prof=.012, fonte=None):
    c = bpy.data.curves.new("txt", "FONT"); c.body = txt; c.size = tam; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = prof; c.bevel_depth = min(prof * .3, tam * .012)
    try: c.font = bpy.data.fonts.load(fonte or FONTE, check_existing=True)
    except Exception: pass
    o = bpy.data.objects.new("txt", c); bpy.context.scene.collection.objects.link(o); c.materials.append(m); o.location = loc; o.rotation_euler = rot
    if pai: o.parent = pai
    return o


import os
FONTE = next((p for p in (os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fontes", n) for n in ("Anton-Regular.ttf", "Anton.ttf")) if os.path.exists(p)), "")


# ================================================================= CIDADE 2100
class Pessoa(Gente):
    """Gente do kit com a interface de Ator."""

    def __init__(s, loc, giro, esc, alto=1.3, **k): super().__init__(loc, giro, esc, **k); s.loc = Vector(loc); s.esc = esc; s.altura = alto; s.larg = .3; s.orelhas(); s.piso = loc[2]
    def falar(s, b=0, humor=0, larg=1):
        if b < .06: Gente.falar(s, .05, .012, humor >= 0)
        else: Gente.falar(s, .052 + .012 * humor, .014 + .05 * b, False)
    gesto = Ator.gesto

    def _g(s): pass


def _pessoa(s):
    g0 = Ator.gesto
    def g(t, tipo="parado", k=0, fala=0):
        z = s.raiz.location.z; g0(s, t, tipo, k, fala); s.cab.rotation_euler = (.05 * sin(t * 1.7) - .05 * fala, .05 * sin(t * 1.3), .06 * sin(t * .9))
    s.gesto = g; return s


def neonm(nome, cor, f=2.2): return mat("neon" + nome, cor, .4, emis=f, nevoa=False)


def estudante(loc=(0, 0, 0), giro=0, esc=1):
    s = _pessoa(Pessoa(loc, giro, esc, 1.3, pele=(.4, .2, .11), roupa=(.03, .32, .42), calca=(.05, .06, .13), descalco=False, nome="est")); s.cachos(semente=6); n = neonm("ciano", (.1, .9, 1), 1.6); m = mat("mochila", (.85, .3, .03), .6, bump=.3, escala=20)
    caixa(m, (0, .2, .25), (.34, .2, .42), pai=s.corpo); [tubo(m, [(k * .12, .14, .44), (k * .13, -.05, .46), (k * .13, -.2, .3), (k * .15, -.12, .08)], [.022] * 4, s.corpo, 3) for k in (-1, 1)]; tubo(n, [(0, -.208, .02), (0, -.213, .36)], [.012, .012], s.corpo, 4)
    for k in (-1, 1): bola(n, (k * .375, .02, -.03), (.035, .055, .055), pai=s.cab, seg=14)
    return s


def mae(loc=(0, 0, 0), giro=0, esc=1.18):
    s = _pessoa(Pessoa(loc, giro, esc, 1.42, pele=(.42, .2, .1), roupa=(.62, .12, .34), calca=(.08, .07, .2), cabeca=.86, descalco=False, nome="mae")); m = mat("maecab", (.035, .015, .01), .55); bola(m, (0, .07, .1), (.4, .35, .34), pai=s.cab, seg=40); bola(m, (0, .16, .43), (.17, .16, .15), pai=s.cab, seg=28); br = neonm("rosa", (1, .2, .55), 1.4); [bola(br, (k * .39, 0, -.13), .035, pai=s.cab, seg=12) for k in (-1, 1)]; return s


def cientista(loc=(0, 0, 0), giro=0, esc=1.2):
    s = _pessoa(Pessoa(loc, giro, esc, 1.44, pele=(.5, .28, .18), roupa=(.82, .85, .88), calca=(.1, .12, .16), cabeca=.84, descalco=False, corpo=1.1, nome="cie", sobr=(.6, .6, .62))); m = mat("ciecab", (.75, .76, .8), .8, bump=.6, escala=30); R = random.Random(5)
    for i in range(60): a = R.uniform(0, 2 * pi); z = R.uniform(-.15, .75); q = math.sqrt(1 - z * z); p = (q * cos(a) * .42, q * sin(a) * .38 + .07, z * .4); (p[1] > -.16 or z > .72) and bola(m, p, R.uniform(.07, .12), pai=s.cab, seg=12)
    o = mat("oculosc", (.1, .8, .9), .1, emis=.25); ar = mat("aroc", (.05, .05, .06), .3)
    for k in (-1, 1): tubo(ar, [(k * .145 + .14 * cos(i / 12 * 2 * pi), -.355, .035 + .145 * sin(i / 12 * 2 * pi)) for i in range(14)], [.016] * 14, s.cab, 4)
    return s


def entregador(loc=(0, 0, 0), giro=0, esc=1.15):
    s = _pessoa(Pessoa(loc, giro, esc, 1.4, pele=(.3, .14, .07), roupa=(.85, .5, .03), calca=(.06, .07, .1), cabeca=.86, descalco=False, nome="ent")); m = mat("boneent", (.85, .5, .03), .7); bola(m, (0, .04, .16), (.385, .35, .27), pai=s.cab); disco(m, (0, -.34, .2), (.24, .2, .025), (.08, 0, 0), s.cab); return s


class Robo:
    """Prefeito Robo: cabeca de tela, cartola, faixa, uma roda so."""

    def __init__(s, loc=(0, 0, 0), giro=0, esc=1, casa=False):
        s.nome = "zelata" if casa else "robo"; s.raiz = vazio(loc); s.raiz.rotation_euler = (0, 0, giro); s.raiz.scale = (esc,) * 3; s.loc = Vector(loc); s.esc = esc; s.altura = 1.62; s.larg = .55; s.giro = giro
        a = mat("rmetal", (.62, .66, .72), .22, spec=.8); a.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .55; o = mat("rouro", (.85, .5, .08), .2); o.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .85; p = mat("rpreto", (.01, .012, .018), .06, liso=True); bo = mat("rborra", (.02, .02, .024), .8)
        s.roda = vazio((0, 0, .24), s.raiz); disco(bo, (0, 0, 0), (.24, .24, .2), (0, pi / 2, 0), s.roda); disco(o, (0, 0, 0), (.13, .13, .22), (0, pi / 2, 0), s.roda); [caixa(a, (0, .16 * cos(i * pi / 3), .16 * sin(i * pi / 3)), (.21, .04, .04), (i * pi / 3, 0, 0), s.roda) for i in range(6)]
        for k in (-1, 1): tubo(a, [(k * .16, 0, .24), (k * .17, 0, .42), (k * .08, 0, .56)], [.035, .04, .05], s.raiz)
        s.corpo = vazio((0, 0, .55), s.raiz); C = s.corpo; caixa(a, (0, 0, .3), (.74, .5, .62), pai=C); caixa(p, (.0, -.245, .38), (.36, .04, .2), pai=C); s.graf = [caixa(neonm("ambar", (1, .55, .06), 2), (-.13 + i * .052, -.268, .38), (.034, .012, .1), pai=C) for i in range(6)]
        fx = mat("rfaixa", (.34, .03, .5), .6, bump=.3, escala=40)
        if casa:
            av = mat("avental", (.9, .22, .3), .85, bump=.35, escala=40); caixa(av, (0, -.262, .06), (.62, .03, .42), pai=C); caixa(av, (0, -.29, -.15), (.7, .05, .06), (.25, 0, 0), C); [tubo(av, [(k * .29, -.27, .26), (k * .33, -.2, .5), (k * .2, 0, .66)], [.022] * 3, C, 4) for k in (-1, 1)]; pt = mat("petala", (.95, .92, .85), .8); mi = mat("miolof", (.95, .65, .08), .7)
            for x, z in ((-.2, .14), (.02, .04), (.22, .15), (-.1, -.08), (.18, -.07), (-.24, -.03)): [disco(pt, (x + .034 * cos(q), -.282, z + .034 * sin(q)), (.024, .024, .01), (pi / 2, 0, 0), C) for q in [j * 2 * pi / 5 for j in range(5)]]; disco(mi, (x, -.286, z), (.018, .018, .014), (pi / 2, 0, 0), C)
            fe = mat("ferrugem", (.33, .12, .03), .95, bump=.9, escala=18, cor2=(.5, .22, .06)); [bola(fe, q, e, pai=C, seg=16) for q, e in (((.33, -.25, .53), (.05, .012, .06)), ((-.35, -.25, .02), (.03, .012, .08)))]; caixa(mat("fitaiso", (.03, .03, .035), .5), (-.27, -.255, .5), (.2, .012, .045), (0, .6, 0), C); caixa(mat("fitaiso2", (.8, .75, .1), .6), (.3, -.255, .42), (.13, .012, .04), (0, -.5, 0), C)
        else: tubo(fx, [(-.36, -.2, .6), (-.12, -.285, .4), (.14, -.285, .2), (.37, -.2, .02)], [.055] * 4, C, 4); bola(o, (.2, -.31, .15), (.07, .03, .07), pai=C, seg=20)
        tubo(a, [(0, 0, .6), (0, 0, .76)], [.075, .075], C)
        s.cab = vazio((0, 0, 1.0), C); H = s.cab; caixa(a, (0, 0, 0), (.82, .56, .6), pai=H); caixa(p, (0, -.262, 0), (.7, .07, .48), pai=H)
        for k in (-1, 1): disco(o, (k * .43, 0, 0), (.1, .1, .07), (0, pi / 2, 0), H)
        ca = mat("cartola", (.02, .02, .03), .5, bump=.2, escala=50); s.car = vazio((0, .02, .3), H)
        if casa: al = mat("aluminio", (.75, .77, .8), .18, bump=.1); disco(al, (.03, 0, .13), (.33, .3, .24), (0, .1, 0), s.car); disco(al, (0, 0, .02), (.36, .33, .03), (0, .1, 0), s.car); tubo(mat("cabo", (.03, .03, .03), .4), [(.33, -.03, .06), (.5, -.08, .05), (.72, -.12, .09)], [.03, .038, .042], s.car); tubo(a, [(-.12, 0, .25), (-.12, 0, .42)], [.012, .01], s.car); bola(neonm("antena", (1, .15, .1), 2), (-.12, 0, .45), .04, pai=s.car, seg=14)
        else: disco(ca, (0, 0, .02), (.4, .36, .035), pai=s.car); disco(ca, (0, 0, .2), (.26, .24, .36), pai=s.car); disco(fx, (0, 0, .08), (.267, .247, .07), pai=s.car)
        s.mo = bpy.data.materials.new("rolho"); s.mo.use_nodes = True; b = next(x for x in s.mo.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); s.b = b; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Strength"].default_value = 1.15
        s.olhos = [bola(s.mo, (k * .17, -.3, .07), (.085, .012, .105), pai=H, seg=28) for k in (-1, 1)]; s.palp = [caixa(p, (k * .17, -.312, .19), (.24, .02, .1), pai=H) for k in (-1, 1)]; s.led = [caixa(s.mo, (-.18 + i * .06, -.3, -.13), (.04, .014, .03), pai=H) for i in range(7)]
        s.bracos, s.cotov = [], []
        for k in (-1, 1):
            q = vazio((k * .44, 0, .5), C); s.bracos.append(q); bola(o, (0, 0, 0), .09, pai=q, seg=20); tubo(bo, [(0, 0, 0), (k * .05, 0, -.12), (k * .05, 0, -.26)], [.05, .048, .046], q); c = vazio((k * .05, 0, -.26), q); s.cotov.append(c); bola(a, (0, 0, 0), .062, pai=c, seg=16); tubo(a, [(0, 0, 0), (0, 0, -.22)], [.05, .062], c)
            [tubo(o, [(j * .03, -.0, -.22), (j * .07, -.02, -.3), (j * .03, -.02, -.37)], [.022, .02, .014], c, 4) for j in (-1, 1)]; tubo(o, [(0, .03, -.22), (0, .07, -.3), (0, .03, -.36)], [.022, .02, .014], c, 4)
        s.cor(0)

    def cor(s, raiva): s.b.inputs["Emission Color"].default_value = (*((.06, .8, 1) if raiva < .2 else (1, .5, .02) if raiva < .7 else (1, .04, .02)), 1)
    def olhar(s, x=0, z=0, abre=1, raiva=0, susto=0):
        s.cor(raiva)
        for o, p, k in zip(s.olhos, s.palp, (-1, 1)): o.location.x = k * .17 + x * .05; o.location.z = .07 + z * .04; o.scale = (.085 * (1 + .2 * susto), .012, .105 * max(.08, abre) * (1 + .25 * susto)); p.rotation_euler.y = k * -.45 * raiva; p.location.z = .235 - .05 * raiva - .04 * (1 - abre) + .06 * susto
    def falar(s, b=0, humor=0, larg=1):
        for i, l in enumerate(s.led): d = 1 - abs(i - 3) / 4.2; l.scale = (.044, .014, .022 + .16 * b * d); l.location.z = -.13 + (0 if b > .06 else humor * .03 * (abs(i - 3) / 3) ** 2)
    def gesto(s, t, tipo="parado", k=0, fala=0):
        Ator.gesto(s, t, tipo, k, fala); s.corpo.scale = (1, 1, 1); s.roda.rotation_euler.x = .3 * sin(t * 1.2); s.cab.rotation_euler = (.04 * sin(t * 1.4), .05 * sin(t * 1.9), .1 * sin(t * .8)); s.car.rotation_euler.y = .03 * sin(t * 2.4)
        for i, g in enumerate(s.graf): g.scale = (.034, .012, .03 + .13 * abs(sin(t * (2 + i * .7) + i)))


def dino(loc=(0, 0, 0), giro=0, esc=1):
    """Mini T-rex de estimacao."""
    s = Ator(loc, giro, esc, "dino", (.12, .45, .2), (.08, .34, .14), .3, .62, .3, 1.02); m = mat("dino", (.1, .42, .17), .5, bump=.7, escala=18, sss=.15, cor2=(.2, .55, .2)); b = mat("dinob", (.75, .72, .35), .55); C = s.corpo; bola(m, (0, .08, .22), (.32, .36, .36), pai=C, seg=40); bola(b, (0, -.12, .18), (.24, .2, .29), pai=C, seg=32); tubo(m, [(0, .3, .15), (0, .7, .05), (.1, 1.05, .12)], [.2, .11, .03], C); tubo(m, [(0, .02, .4), (0, -.05, .65)], [.2, .19], C)
    bola(m, (0, -.05, .78), (.32, .33, .27), pai=C, seg=40); bola(m, (0, -.32, .7), (.25, .24, .16), pai=C, seg=36); ro = mat("dinoc", (.85, .3, .05), .6); [gota(ro, (0, .1 + i * .13, .98 - i * .16), (.06, .05, .15), (-.5, 0, 0), C) for i in range(5)]; s.rosto = Rosto(C, (0, -.32, .92), .72, .19, (.7, .4, .02), (.1, .42, .17), nome="dino"); s.rosto.b.location = (0, -.27, -.33); return s


def caramelo(loc=(0, 0, 0), giro=0, esc=.92):
    """Vira-lata caramelo, de pe: o unico inteligente da casa."""
    c = (.55, .25, .06); s = Ator(loc, giro, esc, "caramelo", c, c, .3, .6, .3, 1.12); C = s.corpo; m = mat("caramelo", c, .85, bump=.7, escala=38, sss=.12, cor2=(.66, .33, .1)); b = mat("caramelob", (.85, .68, .45), .85, bump=.6, escala=38, sss=.12); e = mat("carameloe", (.24, .1, .03), .85, bump=.6, escala=30)
    bola(m, (0, .06, .2), (.31, .31, .35), pai=C, seg=40); bola(b, (0, -.13, .2), (.22, .16, .27), pai=C, seg=32); tubo(m, [(0, .02, .4), (0, -.02, .62)], [.19, .18], C); s.rabo = vazio((0, .3, .12), C); tubo(m, [(0, 0, 0), (.02, .2, .1), (.05, .26, .32), (.02, .16, .46)], [.075, .07, .055, .02], s.rabo)
    bola(m, (0, -.02, .82), (.36, .33, .3), pai=C, seg=44); bola(b, (0, -.3, .7), (.21, .2, .14), pai=C, seg=36); bola(mat("focinhoc", (.02, .015, .015), .15), (0, -.49, .78), (.075, .05, .055), pai=C, seg=24); s.orelha = []
    for k in (-1, 1): o = vazio((k * .27, 0, 1.0), C); s.orelha.append(o); _molda(e, lambda v, k=k: (k * (.1 + .1 * v.z * -.4) + v.x * .1, v.y * .05 - .06 * max(0, -v.z), v.z * .19 - .13), o)
    tubo(mat("coleira", (.75, .04, .03), .5), [(.19 * cos(a), -.01 + .19 * sin(a), .5) for a in [i * pi / 8 for i in range(17)]], [.028] * 17, C, 5); disco(mat("medalha", (.95, .7, .15), .15), (0, -.23, .45), (.05, .05, .02), (pi / 2, 0, 0), C)
    s.rosto = Rosto(C, (0, -.3, .95), .74, .17, (.12, .05, .01), c, sobr=(.2, .08, .02), nome="caramelo"); s.rosto.b.location = (0, -.22, -.36); g0 = s.gesto
    def gesto(t, tipo="parado", k=0, fala=0):
        g0(t, tipo, k, fala); s.rabo.rotation_euler = (0, .5 * sin(t * (16 if tipo == "festa" else 5)), 0)
        for q, o in zip((-1, 1), s.orelha): o.rotation_euler = (0, -q * (.12 + .1 * abs(sin(t * 3 + q)) + (.9 if tipo == "medo" else 0) + .25 * fala), 0)
    s.olhar = lambda x=0, z=0, abre=1, raiva=0, susto=0: s.rosto.olhar(x, z, 1.15 if abre > .9 else abre, raiva, susto)      # palpebra nao aparece por cima da cabeca
    s.gesto = gesto; return s


def zelata(loc=(0, 0, 0), giro=0, esc=.98):
    """Ze Lata, o robo domestico de promocao: panela na cabeca, avental florido, ferrugem e fita isolante."""
    s = Robo(loc, giro, esc, casa=True); return s


ELENCO = dict(tomate=tomate, queijo=queijo, ovo=ovo, pudim=pudim, leite=leite, pimenta=pimenta, brocolis=brocolis, cenoura=cenoura, pinguim=pinguim, estudante=estudante, mae=mae, cientista=cientista, entregador=entregador, robo=Robo, dino=dino, caramelo=caramelo, zelata=zelata)
