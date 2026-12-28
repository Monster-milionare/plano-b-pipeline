"""Pancadaria: acoes fisicas do palco. Na fala: "acao": {"tipo", "quem", "em", "de"}  (ou lista)
tipo: voa cai pula achata treme explode chinelo panela foge     quem: quem sofre a acao     em: "inicio", "fim" (depois da fala, na pausa) ou 0..1 da fala     de: -1 esquerda, 1 direita"""
import math, random
from base import *
from pecas import *
DUR = dict(voa=1.0, cai=.5, pula=.9, achata=1.1, treme=.8, explode=.9, chinelo=.75, panela=.75, foge=.9); SOM = dict(voa="whoosh", cai="impacto", pula="passos", achata="impacto", treme="susto", explode="impacto", chinelo="impacto", panela="impacto", foge="whoosh")


def quando(ac, fala, total=None):
    e = ac.get("em", "fim"); return fala["ini"] + .05 if e == "inicio" else fala["fim"] + .12 if e == "fim" else fala["ini"] + (fala["fim"] - fala["ini"]) * float(e)


def lista(f): a = f.get("acao") or []; return a if isinstance(a, list) else [a]
def _quica(x): return 1 - abs(math.cos(x * math.pi * 2.2)) * math.exp(-3.2 * x) if x < 2 else 1


def _chinelo():
    e = vazio((0, 0, -50)); s = mat("solach", (.04, .3, .75), .6, bump=.3, escala=30); bola(s, (0, 0, 0), (.13, .3, .035), pai=e, seg=32); t = mat("tirach", (.95, .95, .95), .4); [tubo(t, [(0, -.17, .03), (k * .05, -.08, .1), (k * .12, .06, .03)], [.022, .026, .022], e) for k in (-1, 1)]; return e


def _panela(): e = vazio((0, 0, -50)); m = mat("aluminio", (.75, .77, .8), .18, bump=.1); disco(m, (0, 0, 0), (.26, .26, .2), pai=e); tubo(mat("cabo", (.03, .03, .03), .4), [(.25, 0, .05), (.62, 0, .08)], [.035, .04], e); return e


class Gag:
    def __init__(s, ac, t0, ator, piso):
        s.ac = ac; s.t0 = t0; s.a = ator; s.k = ac.get("de", 1); s.tipo = ac["tipo"]; s.piso = piso; r = ator.raiz; s.loc = r.location.copy(); s.rot = r.rotation_euler.copy(); s.esc = r.scale.copy(); s.obj = _chinelo() if s.tipo == "chinelo" else _panela() if s.tipo == "panela" else None
        s.bate = .16 if s.obj else .22 if s.tipo == "cai" else .05 if s.tipo in ("achata", "explode") else None; R = random.Random(len(s.tipo) * 7 + int(t0 * 10)); s.po = []
        if s.bate is not None:
            m = mat("poeirag", (.86, .82, .76), 1, bump=.6, escala=5, sss=.2); n = 20 if s.tipo == "explode" else 14
            for i in range(n): an = i / n * 6.283 + R.random() * .5; s.po.append((bola(m, (0, 0, -50), .1, seg=20), an, R.uniform(.35, .85), R.uniform(.16, .3), R.uniform(0, 1)))

    def tremor(s, T):      # quanto a camera sacode agora
        x = T - s.t0 - (s.bate or 0); return 0 if s.bate is None or x < 0 or x > .45 else (1 - x / .45) ** 2 * (1.6 if s.tipo == "explode" else 1)

    def __call__(s, T):
        x = T - s.t0; r = s.a.raiz
        if x < 0: return
        r.location = s.loc; r.rotation_euler = s.rot; r.scale = s.esc
        k, h = s.k, s.a.altura
        if s.tipo == "voa": r.location = (s.loc.x + k * 5.2 * x, s.loc.y, s.loc.z + 5.4 * x - 4.2 * x * x); r.rotation_euler = (s.rot.x, s.rot.y + k * 11 * x, s.rot.z)
        elif s.tipo == "foge": e = max(0, x - .18); r.location = (s.loc.x + k * (-.18 * min(1, x / .18) + 6.5 * e * e * 2), s.loc.y, s.loc.z + abs(math.sin(x * 24)) * .06); r.rotation_euler = (s.rot.x, s.rot.y + k * .3 * min(1, x * 4), k * .9)
        elif s.tipo == "pula": r.location = (s.loc.x, s.loc.y, s.loc.z + abs(math.sin(x * 11)) * .42 * math.exp(-1.7 * x)); r.scale = (s.esc.x * (1 - .1 * math.sin(x * 22)), s.esc.y, s.esc.z * (1 + .14 * math.sin(x * 22) * math.exp(-2 * x)))
        elif s.tipo == "treme": r.location = (s.loc.x + .05 * math.sin(x * 70) * math.exp(-1.2 * x), s.loc.y, s.loc.z)
        elif s.tipo == "achata": q = 1 - .8 * min(1, x / .06) if x < .55 else .2 + .8 * _quica((x - .55) * 1.6); w = 1 + (1 - q) * .75; r.scale = (s.esc.x * w, s.esc.y * w, s.esc.z * max(.12, q))
        elif s.tipo == "explode": z = 0 if x > .05 else 1; r.scale = (max(.001, s.esc.x * z),) * 3
        elif s.tipo == "cai" or s.obj:
            y = x if s.tipo == "cai" else x - s.bate
            if s.obj:
                u = min(1, x / s.bate); al = (s.loc.x, s.loc.y - .28, s.piso + h * .72); ini = (s.loc.x - k * 3.2, s.loc.y - .7, s.piso + h * 1.25); v = max(0, x - s.bate); s.obj.location = tuple(a + (b - a) * u for a, b in zip(ini, al)) if v == 0 else (al[0] - k * 1.6 * v, al[1] - .5 * v, max(s.piso + .05, al[2] + 2.6 * v - 5.5 * v * v)); s.obj.rotation_euler = (x * 17, x * 9, 0)
            if y > 0: g = k * math.pi / 2 * min(1.0, _quica(min(2, y / .3))); r.rotation_euler = (s.rot.x, s.rot.y + g, s.rot.z); r.location = (s.loc.x + k * .15 * min(1, y / .3), s.loc.y, s.loc.z + .16 * min(1, y / .3))
        if s.bate is not None and x > s.bate:
            v = x - s.bate; cz = s.piso + (h * .5 if s.tipo == "explode" else .12)
            for o, an, d, tam, f in s.po: e = 1 - math.exp(-5 * v); o.location = (s.loc.x + math.cos(an) * d * e * (1.2 if s.tipo == "explode" else .8), s.loc.y - .1 + math.sin(an) * d * e * .5, cz + (math.sin(an) * d * e * .8 if s.tipo == "explode" else .25 * e * f + .05)); q = tam * min(1, v / .07) * max(.001, 1 - v / (.95 if s.tipo == "explode" else .7)); o.scale = (q,) * 3
