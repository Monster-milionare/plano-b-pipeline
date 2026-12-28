"""So para testar a imagem sem internet: mesmo tempos.json, tempo estimado pelo tamanho das palavras."""
import json, sys, math
from pathlib import Path
ep, S = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2]); t = .12; F = []; bo = {}
for i, f in enumerate(ep["falas"]):
    a = t; P = []
    for w in f["texto"].split(): d = .11 + .045 * len(w); P.append([w.strip(".,!?:"), round(t, 3), round(t + d, 3)]); t += d + (.22 if w[-1] in ".!?:" else .02)
    F.append(dict(i=i, quem=f["quem"], texto=f["texto"], ini=round(a, 3), fim=round(t, 3), palavras=P)); t += f.get("pausa", 1.15 if f.get("acao") else .1)
tot = round(t + .9, 3); B = [0] * round(tot * 24)
for f in F:
    for w, a, b in f["palavras"]:
        for q in range(int(a * 24), min(len(B), int(b * 24) + 1)): B[q] = round(.35 + .6 * abs(math.sin(q * 1.3)), 2)
(S / "tempos.json").write_text(json.dumps(dict(total=tot, pi=[], falas=F, boca=B), ensure_ascii=False), encoding="utf-8"); print("total", tot)
