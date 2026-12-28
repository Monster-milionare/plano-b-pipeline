"""python palco3d/fila.py -> id=<proximo episodio a renderizar> (vazio = estoque cheio). Alvo: 4 do Plano B e 3 do Barraco na Geladeira prontos."""
import json, os, subprocess, sys
from pathlib import Path
B = Path(__file__).resolve().parent; RAIZ = B.parent; sys.path[:0] = [str(B), str(RAIZ)]
def ler(p, d):
    try: return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception: return d
VOZES_NOVAS = "2026-12-28T18:40:00Z"
def guardados():
    # so conta o que foi feito depois das vozes novas: o que e mais velho entra de novo na fila e e refeito
    r = subprocess.run(["gh", "release", "view", "prontos3d", "--json", "assets"], capture_output=True, text=True)
    try: L = json.loads(r.stdout)["assets"]
    except Exception: raise SystemExit("nao consegui ler a release prontos3d: " + r.stderr[:200])
    return {a["name"][:-4] for a in L if a["name"].endswith(".mp4") and a.get("updatedAt", "9") >= VOZES_NOVAS}
def plano_b(ja):
    if not os.environ.get("CIDADE_2100"):      # desde 28/12/2026 o canal e o Ze Lata (zelata/zl-*.json)
        pub = {x["id"] for x in ler(RAIZ / "state" / "publicados.json", [])}; L = [ler(p, {}) for p in (RAIZ / "zelata").glob("zl-*.json")]; L = sorted((c for c in L if c.get("id") and c["id"] not in pub and not c.get("desativado")), key=lambda c: (c.get("ordem", 999), c["id"])); return [c["id"] for c in L if c["id"] not in ja], sum(c["id"] in ja for c in L)
    pub = {x["id"] for x in ler(RAIZ / "state" / "publicados.json", [])}; L = [ler(p, {}) for p in (RAIZ / "conteudo").glob("*.json")]
    L = [c for c in L if c.get("cidade2100") and c.get("id") and c["id"] not in pub and not c.get("desativado")]; L.sort(key=lambda c: (not c.get("continuacao_de"), c.get("ordem", 999), c["id"])); return [c["id"] for c in L if c["id"] not in ja], sum(c["id"] in ja for c in L)
def geladeira(ja):
    sys.path.insert(0, str(RAIZ / "geladeira"))
    from validar import erros
    ruins = {p.stem: e for p in (RAIZ / "geladeira").glob("gel-*.json") if (e := erros(p))}; ruins and print("com erro, pulados:", ruins, file=sys.stderr)
    usados = set(ler(RAIZ / "geladeira" / "usados.json", [])); L = [ler(p, {}) for p in (RAIZ / "geladeira").glob("gel-*.json")]; L = [c for c in L if c.get("id") and c["id"] not in usados and c["id"] not in ruins]
    r = sorted((c for c in L if c["tipo"] == "reality"), key=lambda c: c["ordem"]); b = sorted((c for c in L if c["tipo"] != "reality"), key=lambda c: c["ordem"]); m = [x for i in range(max(len(r), len(b))) for x in (r[i:i + 1] + b[i:i + 1])]; return [c["id"] for c in m if c["id"] not in ja], sum(c["id"] in ja for c in m)
if __name__ == "__main__":
    ja = guardados(); usados_pb = {x["id"] for x in ler(RAIZ / "state" / "publicados.json", [])}
    for i in ler(B / "prioridade.json", []):          # estes primeiro, na ordem (o que ja foi feito ou publicado e pulado)
        if i not in ja and i not in usados_pb and ((RAIZ / "geladeira" / f"{i}.json").exists() or (RAIZ / "zelata" / f"{i}.json").exists() or any(ler(p, {}).get("id") == i for p in (RAIZ / "conteudo").glob("*.json"))): print("id=" + i); sys.exit()
    (fp, np_), (fg, ng) = plano_b(ja), geladeira(ja); print("prontos:", np_, "PB,", ng, "geladeira; faltam", fp[:3], fg[:3], file=sys.stderr)
    # quem estiver com menos estoque (proporcional ao alvo) vai primeiro
    op = [(np_ / 4, fp)] * (np_ < 4 and bool(fp)) + [(ng / 3 - .01, fg)] * bool(fg); print("id=" + (min(op, key=lambda x: x[0])[1][0] if op else ""))
