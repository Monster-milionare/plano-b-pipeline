"""Comando 12, correcao de cor: o quadro do 3D vira cinema (brilho que vaza, curva de filme, sombra fria x luz quente, saturacao, grao, vinheta)."""
import cv2, numpy as np
CLIMAS = {  # curva, tom da sombra (RGB), tom da luz (RGB), saturacao, brilho que vaza
    "padrao": (.24, (-6, 1, 9), (9, 3, -7), 1.10, .34), "noite": (.24, (-7, 0, 13), (9, 4, -8), 1.12, .42), "tarde": (.26, (3, -3, 7), (12, 4, -12), 1.12, .38),
    "frio": (.22, (-9, 2, 13), (2, 4, 4), 1.08, .4), "neon": (.28, (2, -5, 14), (6, 0, 6), 1.18, .5), "claro": (.18, (-3, 1, 5), (6, 3, -4), 1.12, .24)}


class Cor:
    def __init__(s, W, H, clima="padrao", semente=3):
        c, so, lu, s.sat, s.vaza = CLIMAS.get(clima, CLIMAS["padrao"]); x = np.linspace(0, 1, 256); curva = x * (1 - c) + (x * x * (3 - 2 * x)) * c
        s.lut = np.stack([np.clip(curva * 255 + a * (1 - x) ** 2 * np.minimum(1, x * 7) + b * x ** 1.6 * np.minimum(1, (1 - x) * 5), 0, 255) for a, b in zip(so, lu)], 1).astype(np.uint8)[None]
        yy, xx = np.mgrid[0:H, 0:W]; v = np.clip(1.05 - .4 * (((xx - W / 2) / (W * .78)) ** 2 + ((yy - H / 2) / (H * .72)) ** 2), .55, 1); s.vin = (v * 255).astype(np.uint8)[:, :, None].repeat(3, 2)
        r = np.random.default_rng(semente); s.grao = [cv2.GaussianBlur(r.normal(128, 26, (H + 64, W + 64)).clip(0, 255).astype(np.uint8), (0, 0), .8) for _ in range(3)]; s.W, s.H, s.i = W, H, 0

    def __call__(s, fr):
        """fr: RGB uint8 HxWx3"""
        p = cv2.resize(fr, (s.W // 4, s.H // 4), interpolation=cv2.INTER_AREA); p = cv2.subtract(p, (150, 150, 150, 0)); p = cv2.addWeighted(cv2.GaussianBlur(p, (0, 0), 5), 1.1, cv2.GaussianBlur(p, (0, 0), 20), 1.3, 0)
        fr = cv2.addWeighted(fr, 1, cv2.resize(p, (s.W, s.H), interpolation=cv2.INTER_LINEAR), s.vaza * 1.15, 0)
        fr = cv2.LUT(fr, s.lut); g = cv2.cvtColor(cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB); fr = cv2.addWeighted(fr, s.sat, g, 1 - s.sat, 0); fr = cv2.multiply(fr, s.vin, scale=1 / 255)
        s.i += 1; a, b = (s.i * 37) % 60, (s.i * 23) % 60; n = cv2.cvtColor(s.grao[s.i % 3][a:a + s.H, b:b + s.W], cv2.COLOR_GRAY2RGB); return cv2.addWeighted(fr, 1, n, .09, -128 * .09)
