"""python geladeira/validar.py [arquivo.json ...] -> confere os roteiros do Barraco na Geladeira. A fabrica usa erros() e pula arquivo quebrado."""
import json, re, sys
from pathlib import Path
B = Path(__file__).resolve().parent
COMIDAS = {"tomate", "queijo", "ovo", "pudim", "leite", "pimenta", "brocolis", "cenoura", "pinguim"}
LOCAIS = {"prateleira", "confessionario", "paredao", "porta"}; HUMORES = {"neutro", "feliz", "bravo", "medo", "triste", "surpreso", "ironico"}
FEIAS = r"\b(porra|caralho|merda|cacete|puta|fod\w+|foda|cu|bosta|buceta|viado|arrombad\w+|pariu|desgraça)\b"


def erros(p):
    p = Path(p)
    try: c = json.loads(p.read_text(encoding="utf-8"))
    except Exception as e: return [f"json quebrado: {e}"]
    E = []; ok = lambda x, m: None if x else E.append(m)
    ok(c.get("id") == p.stem and re.fullmatch(r"gel-[rb]\d+-[a-z0-9-]+", p.stem), "id diferente do nome do arquivo ou fora do padrao"); ok(c.get("canal") == "gel", "canal precisa ser gel"); ok(c.get("tipo") in ("reality", "bronca"), "tipo"); ok(isinstance(c.get("ordem"), int), "ordem")
    ok(0 < len(c.get("titulo_youtube", "")) <= 95, "titulo_youtube de 1 a 95 letras"); ok(not re.search(FEIAS, c.get("titulo_youtube", "").lower()), "palavrao no titulo"); ok(c.get("titulo") and c.get("descricao"), "falta titulo ou descricao")
    ct = c.get("capa_texto"); ok(isinstance(ct, list) and ct and all(isinstance(x, list) and len(x) == 3 and len(x[1]) == 3 for x in ct), "capa_texto: [[texto, [r,g,b], tamanho], ...]")
    F = c.get("falas") or []; ok(5 <= len(F) <= 10, "de 5 a 10 falas"); n = sum(len(f.get("texto", "").split()) for f in F); ok(55 <= n <= 125, f"{n} palavras (55 a 125)"); ok(any(f.get("grito") for f in F), "falta um grito")
    for i, f in enumerate(F, 1):
        ok(f.get("quem") in COMIDAS | {"narrador"}, f"fala {i}: quem"); ok(f.get("local") in LOCAIS, f"fala {i}: local"); ok(f.get("humor", "neutro") in HUMORES, f"fala {i}: humor"); ok(set(f.get("com", [])) <= COMIDAS and len(f.get("com", [])) <= 2, f"fala {i}: com")
        ok(set(f.get("humor_com", {}).values()) <= HUMORES, f"fala {i}: humor_com"); t = f.get("texto", ""); ok(t.strip() and t.count("{") == t.count("}"), f"fala {i}: texto ou chaves"); ok(not re.search(FEIAS, re.sub(r"\{.*?\}", "", t).lower()), f"fala {i}: palavrao sem chaves")
    k = sum(len(re.findall(r"\{.*?\}", f.get("texto", ""))) for f in F); ok(4 <= k <= 9, f"{k} palavroes com bipe (o Andre quer de 5 a 7)") if c.get("ordem", 0) > 1 or c.get("tipo") == "bronca" else None
    P = c.get("pergunta") or []; ok(len(P) == 2 and P[0].startswith("A: ") and P[1].startswith("B: ") and all(len(x) <= 26 for x in P), "pergunta: ['A: ...', 'B: ...'] curtas")
    if F: ok(F[-1].get("quem") == "narrador" and "segue" in F[-1].get("texto", "").lower(), "a ultima fala e do narrador e pede pra seguir")
    return E


if __name__ == "__main__":
    ruim = 0
    for p in [Path(x) for x in sys.argv[1:]] or sorted(B.glob("gel-*.json")): e = erros(p); ruim += bool(e); print("ERRO" if e else "ok  ", p.name, "; ".join(e))
    sys.exit(1 if ruim else 0)
