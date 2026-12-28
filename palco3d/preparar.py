"""python palco3d/preparar.py <id> <pasta> [partes]: monta ep.json (Plano B: converte o roteiro; geladeira: copia), grava a voz e divide o render."""
import json, subprocess, sys
from pathlib import Path
B = Path(__file__).resolve().parent; RAIZ = B.parent; sys.path.insert(0, str(B)); id_, D = sys.argv[1], Path(sys.argv[2]); D.mkdir(parents=True, exist_ok=True)
g = next((x for x in (RAIZ / "geladeira" / f"{id_}.json", RAIZ / "zelata" / f"{id_}.json") if x.exists()), RAIZ / "nada")
if g.exists(): ep = json.loads(g.read_text(encoding="utf-8"))
else:
    import pb
    c = next(json.loads(p.read_text(encoding="utf-8")) for p in (RAIZ / "conteudo").glob("*.json") if json.loads(p.read_text(encoding="utf-8")).get("id") == id_); ep = pb.converter(c)
(D / "ep.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1), encoding="utf-8"); subprocess.run([sys.executable, str(B / "voz.py"), str(D / "ep.json"), str(D)], check=True, stdout=sys.stderr)
import palco
T = json.loads((D / "tempos.json").read_text(encoding="utf-8")); P = palco.planos(ep, T); n = round(T["total"] * 24); k = int(sys.argv[3]) if len(sys.argv) > 3 else 18; assert 12 < T["total"] < 65, T["total"]; print(len(P), "planos,", T["total"], "s", file=sys.stderr)
print("partes=" + json.dumps([f"{n*i//k}-{n*(i+1)//k}" for i in range(k)]))
