"""Os 12 comandos de cinema (pedido do Andre, 27/12/2026). Valem para TODO episodio, sem a cena precisar pedir:
 1 ruido procedural  2 mapa de normais  3 mapa de rugosidade  -> acabamento(): aplicado em todo mat()
 4 oclusao de ambiente -> AO no material + 2 rebatidas de luz     5 ceu HDRI -> ceu(hora)       6 sombras suaves -> sol(hora) e luzes largas
 7 reflexo planar -> agua(), piso_molhado(), poca()               8 luz por dentro -> sss e folha translucida
 9 particulas -> particulas(tipo) + poeira automatica             10 luz volumetrica -> facho(), raios(), halo()
11 desfoque de movimento -> render.py (obturador)                 12 correcao de cor -> montar.py: cor(quadro, clima)"""
import math, random
import bpy
from mathutils import Vector

sin, cos, pi = math.sin, math.cos, math.pi
USOU = set()          # o que a cena ja colocou por conta propria (render.py completa o que faltar)


# ------------------------------------------------------------ 1, 2, 3, 4: acabamento de todo material
def acabamento(m, b, escala=8, rug=.6, bump=0, forca=1):
    """Variacao grande de cor, grao fino no relevo, rugosidade irregular e sombra de contato."""
    n, l = m.node_tree.nodes, m.node_tree.links; I = b.inputs
    tc = n.new("ShaderNodeTexCoord")
    g = n.new("ShaderNodeTexNoise"); g.inputs["Scale"].default_value = max(1.2, escala * .3); g.inputs["Detail"].default_value = 3
    f = n.new("ShaderNodeTexNoise"); f.inputs["Scale"].default_value = max(18, escala * 6); f.inputs["Detail"].default_value = 2
    l.new(tc.outputs["Object"], g.inputs["Vector"]); l.new(tc.outputs["Object"], f.inputs["Vector"])
    # 1: a cor nunca e chapada
    r = n.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .3; r.inputs["From Max"].default_value = .7; r.inputs["To Min"].default_value = 1 - .2 * forca; r.inputs["To Max"].default_value = 1 + .14 * forca
    l.new(g.outputs[0], r.inputs["Value"])
    ao = n.new("ShaderNodeAmbientOcclusion"); ao.samples = 3; ao.inputs["Distance"].default_value = .22                     # 4
    ra = n.new("ShaderNodeMapRange"); ra.inputs["To Min"].default_value = .42; ra.inputs["To Max"].default_value = 1; l.new(ao.outputs["AO"], ra.inputs["Value"])
    mu = n.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; l.new(r.outputs[0], mu.inputs[0]); l.new(ra.outputs[0], mu.inputs[1])
    x = n.new("ShaderNodeVectorMath"); x.operation = "SCALE"; l.new(mu.outputs[0], x.inputs["Scale"])
    if I["Base Color"].is_linked:
        s = I["Base Color"].links[0].from_socket; l.new(s, x.inputs[0])
    else: x.inputs[0].default_value = I["Base Color"].default_value[:3]
    l.new(x.outputs[0], I["Base Color"])
    # 3: partes mais gastas e partes mais lisas
    q = n.new("ShaderNodeMapRange"); a = .16 * forca; q.inputs["From Min"].default_value = .3; q.inputs["From Max"].default_value = .7
    q.inputs["To Min"].default_value = max(.03, rug - a); q.inputs["To Max"].default_value = min(1, rug + a * .7); l.new(g.outputs[0], q.inputs["Value"]); l.new(q.outputs[0], I["Roughness"])
    # 2: microrrelevo por cima do relevo que a cena pediu
    u = n.new("ShaderNodeBump"); u.inputs["Strength"].default_value = (.05 if rug < .35 else .13) * forca; u.inputs["Distance"].default_value = .012; l.new(f.outputs[0], u.inputs["Height"])
    if I["Normal"].is_linked: l.new(I["Normal"].links[0].from_socket, u.inputs["Normal"])
    l.new(u.outputs[0], I["Normal"])


def translucido(m, b, cor, quanto=.45):
    """8: a luz atravessa folha, asa, orelha, gelatina. Devolve a saida para ligar no lugar do BSDF."""
    n, l = m.node_tree.nodes, m.node_tree.links; t = n.new("ShaderNodeBsdfTranslucent"); t.inputs["Color"].default_value = (*[min(1, c * 1.8) for c in cor], 1)
    x = n.new("ShaderNodeMixShader"); x.inputs[0].default_value = quanto; l.new(b.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); return x.outputs[0]


# ------------------------------------------------------------ 5: ceu com degrade, nuvens e brilho do sol (faz o papel do HDRI)
CEUS = {   # chao, horizonte, meio, topo, sol(cor), forca do ceu, sol: (energia, cor, altura, giro), nuvens
    "dia": ((.3, .33, .3), (.72, .86, .95), (.3, .58, .92), (.09, .27, .72), (1, .95, .8), .9, (3.2, (1, .93, .78), .85, .6), .6),
    "tarde": ((.22, .12, .08), (1, .52, .2), (.86, .33, .26), (.2, .16, .45), (1, .6, .2), .85, (3.4, (1, .56, .24), .28, .75), .55),
    "manha": ((.3, .24, .2), (1, .76, .52), (.62, .68, .84), (.24, .42, .78), (1, .82, .55), .85, (2.8, (1, .8, .56), .42, -.7), .5),
    "noite": ((.012, .018, .03), (.05, .1, .19), (.022, .05, .125), (.008, .018, .06), (.5, .65, 1), 1.15, (.75, (.55, .7, 1), .75, -.6), .35),
    "neon": ((.03, .02, .06), (.55, .12, .42), (.16, .08, .36), (.03, .03, .13), (.3, .8, 1), .9, (.7, (.6, .6, 1), .8, .5), .4)}


def ceu(hora="noite", forca=1, com_sol=True):
    USOU.add("ceu"); ch, ho, me, to, cs, fo, (en, corsol, alt, gi), nu = CEUS[hora]
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; bg = next(q for q in n if q.type == "BACKGROUND")
    tc = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], s.inputs[0])
    r = n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[0].color = 0, (*ch, 1); e[1].position, e[1].color = 1, (*to, 1)
    for p, c in ((.485, ch), (.505, ho), (.62, me)): k = e.new(p); k.color = (*c, 1)
    a = n.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = .5; a.inputs[2].default_value = .5; l.new(s.outputs["Z"], a.inputs[0]); l.new(a.outputs[0], r.inputs[0])
    # nuvens
    mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2, 2, 7); l.new(tc.outputs["Generated"], mp.inputs[0]); t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 1.7; t.inputs["Detail"].default_value = 6; l.new(mp.outputs[0], t.inputs["Vector"])
    q = n.new("ShaderNodeMapRange"); q.inputs["From Min"].default_value = .5; q.inputs["From Max"].default_value = .74; q.inputs["To Max"].default_value = nu; l.new(t.outputs[0], q.inputs["Value"])
    x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; l.new(q.outputs[0], x.inputs["Factor"]); l.new(r.outputs[0], x.inputs[6]); x.inputs[7].default_value = (*[min(1.4, (h + 1 * c) * .62) for h, c in zip(ho, cs)], 1)
    # brilho em volta do sol
    d = Vector((sin(gi) * cos(alt), cos(gi) * cos(alt), sin(alt))); v = n.new("ShaderNodeVectorMath"); v.operation = "DOT_PRODUCT"; v.inputs[1].default_value = d; nm = n.new("ShaderNodeVectorMath"); nm.operation = "NORMALIZE"
    l.new(tc.outputs["Generated"], nm.inputs[0]); l.new(nm.outputs[0], v.inputs[0]); pw = n.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 26; mx = n.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; mx.inputs[1].default_value = 0
    l.new(v.outputs["Value"], mx.inputs[0]); l.new(mx.outputs[0], pw.inputs[0]); y = n.new("ShaderNodeMix"); y.data_type = "RGBA"; y.blend_type = "ADD"; l.new(pw.outputs[0], y.inputs["Factor"]); l.new(x.outputs[2], y.inputs[6]); y.inputs[7].default_value = (*[c * (.8 if hora != "noite" else .12) for c in cs], 1)
    l.new(y.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = fo * forca
    if com_sol: sol(hora)
    return hora


def degrade(baixo, alto, forca, topo=.75):
    """Ceu simples em degrade para cenas de mata/campo que ja tem a sua luz (nunca fundo chapado)."""
    USOU.add("ceu"); w = bpy.context.scene.world; n, l = w.node_tree.nodes, w.node_tree.links; bg = next(q for q in n if q.type == "BACKGROUND"); tc = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); r = n.new("ShaderNodeValToRGB"); l.new(tc.outputs["Generated"], s.inputs[0])
    e = r.color_ramp.elements; e[0].position, e[0].color = 0, (*baixo, 1); e[1].position, e[1].color = topo, (*alto, 1); l.new(s.outputs["Z"], r.inputs[0])
    t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 2.2; t.inputs["Detail"].default_value = 5; mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.5, 1.5, 6); l.new(tc.outputs["Generated"], mp.inputs[0]); l.new(mp.outputs[0], t.inputs["Vector"])
    q = n.new("ShaderNodeMapRange"); q.inputs["From Min"].default_value = .35; q.inputs["From Max"].default_value = .72; q.inputs["To Min"].default_value = .72; q.inputs["To Max"].default_value = 1.35; l.new(t.outputs[0], q.inputs["Value"])
    x = n.new("ShaderNodeVectorMath"); x.operation = "SCALE"; l.new(r.outputs[0], x.inputs[0]); l.new(q.outputs[0], x.inputs["Scale"]); l.new(x.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = forca


def sol(hora="tarde", forca=1, macio=.12):
    """6: sol (ou lua) de borda macia; quanto maior 'macio', mais suave a sombra."""
    USOU.add("sol"); en, c, alt, gi = CEUS[hora][6]; L = bpy.data.lights.new("sol", "SUN"); L.energy = en * forca; L.color = c; L.angle = macio
    o = bpy.data.objects.new("sol", L); bpy.context.scene.collection.objects.link(o); g = gi + pi * .82      # vem de tras/lado: contorna o personagem e deita a sombra na direcao da camera
    d = Vector((sin(g) * cos(alt), -cos(g) * cos(alt), sin(alt))) * (-1 if False else 1); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); return o


# ------------------------------------------------------------ 7: espelhos
def _mat_espelho(nome, cor, rug, onda, escala, spec=.8, mistura=None):
    m = bpy.data.materials.new(nome); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); I = b.inputs
    I["Base Color"].default_value = (*cor, 1); I["Roughness"].default_value = rug; I["Specular IOR Level"].default_value = spec; I["Coat Weight"].default_value = .6; I["Coat Roughness"].default_value = rug * .6
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 2.4, 1); t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = escala; t.inputs["Detail"].default_value = 3
    l.new(tc.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], t.inputs["Vector"]); u = n.new("ShaderNodeBump"); u.inputs["Strength"].default_value = onda; u.inputs["Distance"].default_value = .05; l.new(t.outputs[0], u.inputs["Height"]); l.new(u.outputs[0], I["Normal"])
    return m, mp, b


def agua(loc=(0, 0, .02), tam=(8, 8), cor=(.01, .05, .06), onda=.18, rug=.05):
    """Lago/rio que reflete a cena. Devolve corre(t) para as ondas andarem."""
    USOU.add("espelho"); m, mp, _ = _mat_espelho("agua", cor, rug, onda, 2.2, 1); bpy.ops.mesh.primitive_plane_add(size=1, location=loc); o = bpy.context.object; o.scale = (*tam, 1); o.data.materials.append(m)
    def corre(t): mp.inputs["Location"].default_value = (.12 * t, .3 * t, .05 * t)
    return corre


def piso_molhado(loc=(0, 0, 0), tam=(12, 12), cor=(.05, .055, .07), rug=.12, nome="piso"):
    """Chao liso que espelha os personagens (rua molhada, laboratorio, prateleira de vidro)."""
    USOU.add("espelho"); m, mp, b = _mat_espelho(nome, cor, rug, .05, 3); n, l = m.node_tree.nodes, m.node_tree.links; t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = .9; tc = n.new("ShaderNodeTexCoord"); l.new(tc.outputs["Object"], t.inputs["Vector"])
    q = n.new("ShaderNodeMapRange"); q.inputs["From Min"].default_value = .42; q.inputs["From Max"].default_value = .58; q.inputs["To Min"].default_value = rug * .5; q.inputs["To Max"].default_value = min(1, rug * 3.2); l.new(t.outputs[0], q.inputs["Value"]); l.new(q.outputs[0], b.inputs["Roughness"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); o = bpy.context.object; o.scale = (*tam, 1); o.data.materials.append(m); return o


def poca(x, y, z=.03, r=.6, cor=(.012, .02, .03)):
    USOU.add("espelho"); m = bpy.data.materials.get("poca") or _mat_espelho("poca", cor, .03, .04, 5, 1)[0]; import bmesh; me = bpy.data.meshes.new("poca"); bm = bmesh.new(); R = random.Random(int(x * 97 + y * 31))
    k = [R.uniform(0, 6) for _ in range(3)]; bm.faces.new([bm.verts.new((r * (1 + .16 * sin(3 * a + k[0]) + .1 * sin(5 * a + k[1])) * cos(a), r * .6 * (1 + .16 * sin(3 * a + k[0]) + .1 * sin(4 * a + k[2])) * sin(a), 0)) for a in [i / 40 * 2 * pi for i in range(40)]])
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("poca", me); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); me.materials.append(m); return o


# ------------------------------------------------------------ 9: particulas
TIPOS = {"poeira": ((1, .9, .7), .5, (.0025, .006), (.05, .02, .03), 0), "polen": ((1, .85, .4), 1.6, (.006, .012), (.09, .03, .06), 0), "brasa": ((1, .3, .03), 9, (.006, .013), (.14, .05, .55), 0),
         "neve": ((.9, .95, 1), .7, (.008, .02), (.12, .04, -.5), 0), "gelo": ((.8, .93, 1), 1.3, (.004, .01), (.06, .02, -.09), 0), "faisca": ((.4, .9, 1), 7, (.005, .01), (.1, .05, .25), 0), "chuva": ((.7, .8, .95), .35, (.004, .007), (0, 0, -7), 1)}


def particulas(tipo="poeira", n=70, area=(-2.2, 2.2, -2.2, 3, 0, 3.2), semente=8, pai=None):
    """Coisas no ar. Devolve anda(t)."""
    USOU.add("particulas"); cor, em, (r0, r1), (dx, dy, dz), risco = TIPOS[tipo]; R = random.Random(semente); nome = "part" + tipo; m = bpy.data.materials.get(nome)
    if not m: m = bpy.data.materials.new(nome); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*cor, 1); b.inputs["Emission Color"].default_value = (*cor, 1); b.inputs["Emission Strength"].default_value = em
    import bmesh; me = bpy.data.meshes.new(nome); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bm.to_mesh(me); bm.free(); me.materials.append(m); L = []; a, b, c, d, e, f = area
    for i in range(n):
        o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); r = R.uniform(r0, r1); o.scale = (r * .5, r * .5, r * 26) if risco else (r,) * 3; o.visible_shadow = False
        if pai: o.parent = pai
        L.append((o, R.uniform(a, b), R.uniform(c, d), R.uniform(e, f), R.uniform(0, 9), R.uniform(.6, 1.4)))
    def anda(t):
        for o, x, y, z, k, v in L: o.location = (a + (x - a + dx * v * t + .14 * sin(t * .8 * v + k)) % (b - a), c + (y - c + dy * v * t + .1 * cos(t * .6 * v + k)) % (d - c), e + (z - e + dz * v * t + .05 * sin(t * 1.1 + k)) % (f - e))
    return anda


# ------------------------------------------------------------ 10: luz que aparece no ar
def _mat_facho(nome, cor, forca, comp):
    m = bpy.data.materials.new(nome); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); out = n.new("ShaderNodeOutputMaterial"); e = n.new("ShaderNodeEmission"); e.inputs[0].default_value = (*cor, 1); tr = n.new("ShaderNodeBsdfTransparent"); ad = n.new("ShaderNodeAddShader")
    tc = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], s.inputs[0]); q = n.new("ShaderNodeMapRange"); q.inputs["From Min"].default_value = 0; q.inputs["From Max"].default_value = 1; q.inputs["To Min"].default_value = 1; q.inputs["To Max"].default_value = 0; l.new(s.outputs["Z"], q.inputs["Value"])
    lw = n.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; i = n.new("ShaderNodeMath"); i.operation = "SUBTRACT"; i.inputs[0].default_value = 1; l.new(lw.outputs["Facing"], i.inputs[1]); p = n.new("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = 2.2; l.new(i.outputs[0], p.inputs[0])
    t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 2.5; mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (3, 3, .5); l.new(tc.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], t.inputs["Vector"])
    x = n.new("ShaderNodeMath"); x.operation = "MULTIPLY"; l.new(q.outputs[0], x.inputs[0]); l.new(p.outputs[0], x.inputs[1]); y = n.new("ShaderNodeMath"); y.operation = "MULTIPLY"; l.new(x.outputs[0], y.inputs[0]); l.new(t.outputs[0], y.inputs[1]); z = n.new("ShaderNodeMath"); z.operation = "MULTIPLY"; z.inputs[1].default_value = forca * 2; l.new(y.outputs[0], z.inputs[0]); l.new(z.outputs[0], e.inputs[1])
    l.new(e.outputs[0], ad.inputs[0]); l.new(tr.outputs[0], ad.inputs[1]); l.new(ad.outputs[0], out.inputs[0]); return m


def facho(de, para, r0=.05, r1=.6, cor=(1, .8, .5), forca=.35, pai=None):
    """Cone de luz visivel no ar (lanterna, farol, porta aberta, projetor)."""
    USOU.add("facho"); import bmesh; me = bpy.data.meshes.new("facho"); bm = bmesh.new(); N = 40
    A = [bm.verts.new((r0 * cos(i / N * 2 * pi), r0 * sin(i / N * 2 * pi), 0)) for i in range(N)]; B = [bm.verts.new((r1 * cos(i / N * 2 * pi), r1 * sin(i / N * 2 * pi), 1)) for i in range(N)]
    for i in range(N): bm.faces.new((A[i], A[(i + 1) % N], B[(i + 1) % N], B[i]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new("facho", me); bpy.context.scene.collection.objects.link(o); d = Vector(para) - Vector(de); me.materials.append(_mat_facho("facho", cor, forca, d.length)); o.location = de; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.scale = (1, 1, d.length)
    for v in ("visible_shadow", "visible_diffuse", "visible_glossy"): setattr(o, v, False)
    if pai: o.parent = pai
    return o


def raios(cor=(.55, .75, 1), forca=.1, n=4, x=(-2.4, 2.4), y=(1.2, 4), alto=6.5, inclina=1.6, semente=5):
    """Raios de lua/sol descendo entre as arvores, atras do personagem."""
    R = random.Random(semente); return [facho((a + inclina, b, alto), (a - inclina * .4, b - .3, -.2), .12, R.uniform(.35, .7), cor, forca * R.uniform(.7, 1.3)) for a, b in ((x[0] + (x[1] - x[0]) * (i + R.uniform(.1, .9)) / n, R.uniform(*y)) for i in range(n))]


def limpar_marcas(): USOU.clear()
