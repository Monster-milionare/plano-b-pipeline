"""python palco3d/fila.py -> id=<proximo episodio a renderizar> (vazio = estoque cheio). Alvo: 4 do Plano B e 3 do Barraco na Geladeira prontos."""
import json, subprocess, sys
from pathlib import Path
B = Path(__file__).resolve().parent; RAIZ = B.parent; sys.path[:0] = [str(B), str(RAIZ)]
def ler(p, d):
    try: return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception: return d
def guardados():
    r = subprocess.run(["gh", "release", "view", "prontos3d", "--json", "assets", "-q", ".assets[].name"], capture_output=True, text=True); return {a[:-4] for a in r.stdout.split() if a.endswith(".mp4")}
def plano_b(ja):
    pub = {x["id"] for x in ler(RAIZ / "state" / "publicados.json", [])}; L = [ler(p, {}) for p in (RAIZ / "conteudo").glob("*.json")]
    L = [c for c in L if c.get("cidade2100") and c.get("id") and c["id"] not in pub and not c.get("desativado")]; L.sort(key=lambda c: (not c.get("continuacao_de"), c.get("ordem", 999), c["id"])); return [c["id"] for c in L if c["id"] not in ja], sum(c["id"] in ja for c in L)
def geladeira(ja):
    sys.path.insert(0, str(RAIZ / "geladeira"))
    from validar import erros
    ruins = {p.stem: e for p in (RAIZ / "geladeira").glob("gel-*.json") if (e := erros(p))}; ruins and print("com erro, pulados:", ruins, file=sys.stderr)
    usados = set(ler(RAIZ / "geladeira" / "usados.json", [])); L = [ler(p, {}) for p in (RAIZ / "geladeira").glob("gel-*.json")]; L = [c for c in L if c.get("id") and c["id"] not in usados and c["id"] not in ruins]
    r = sorted((c for c in L if c["tipo"] == "reality"), key=lambda c: c["ordem"]); b = sorted((c for c in L if c["tipo"] != "reality"), key=lambda c: c["ordem"]); m = [x for i in range(max(len(r), len(b))) for x in (r[i:i + 1] + b[i:i + 1])]; return [c["id"] for c in m if c["id"] not in ja], sum(c["id"] in ja for c in m)
if __name__ == "__main__":
    ja = guardados(); (fp, np_), (fg, ng) = plano_b(ja), geladeira(ja); print("prontos:", np_, "PB,", ng, "geladeira; faltam", fp[:3], fg[:3], file=sys.stderr)
    # quem estiver com menos estoque (proporcional ao alvo) vai primeiro
    op = [(np_ / 4, fp)] * (np_ < 4 and bool(fp)) + [(ng / 3 - .01, fg)] * bool(fg); print("id=" + (min(op, key=lambda x: x[0])[1][0] if op else ""))
