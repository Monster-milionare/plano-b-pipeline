"""python palco3d/pb.py conteudo/<id>.json <pasta>: roteiro do Plano B -> episodio do palco 3D."""
import json, re, sys
from pathlib import Path
QUEM = {"prot": "estudante", "estudante": "estudante", "robo": "robo", "cientista": "cientista", "cidada-futuro": "mae", "entregador": "entregador", "dino": "dino", "narrador": "narrador"}
HUM = {"surpreso": "surpreso", "feliz": "feliz", "preocupado": "medo", "bravo": "bravo", "triste": "triste", "neutro": "neutro", "ironico": "ironico"}


def converter(c):
    from objetos_nome import objeto_do_texto
    el = c.get("elenco") or {}; f = el.get("f") or ["robo"]; am = el.get("amb") or {}; prot = QUEM.get(el.get("prot"), "estudante"); lei = (c.get("cidade2100") or {}).get("lei", 0); assunto = objeto_do_texto(" ".join([c.get("tema", ""), c["titulo"], (c.get("cidade2100") or {}).get("proposta", "")])); horas = ["tarde", "neon", "manha", "dia"]; F = []
    ruas = ["praca", "escola"] if assunto in ("livro", "lapis", "camisa", "apito", "celular") else ["praca"]
    for i, x in enumerate(c["cenas"]):
        for y in x["falas"]:
            q = y["quem"]; amb = x.get("amb", "cidade-futuro"); grupo = am.get(amb) or f
            if q == "prot": quem = prot
            elif q[0] == "f" and q[1:].isdigit(): quem = QUEM.get(grupo[min(int(q[1:]), len(grupo) - 1)], "robo")
            else: quem = QUEM.get(q, "narrador")
            txt = y["texto"]; g = dict(quem=quem, texto=txt, humor=HUM.get(x.get("emocao"), "neutro")); lab = amb == "laboratorio"; g["local"] = "gabinete" if lab and quem in ("robo", "narrador") else ruas[(i + lei) % len(ruas)]; g["hora"] = "neon" if g["local"] == "gabinete" and lei % 2 == 0 else ("tarde" if g["local"] == "gabinete" else "manha" if g["local"] == "escola" else horas[(lei + i // 3) % 3])
            if quem == "robo": g["humor"] = "bravo" if re.search(r"proib|obrig|decid", txt.lower()) else "ironico"
            if quem == "narrador": g["com"] = [["robo"], [prot, "robo"], [prot]][i % 3]
            elif quem == prot and i: g["com"] = ["robo"] if i % 2 else []
            if re.match(r"\s*(Fato|Sabia)", txt): g.update(local="gabinete", objeto=objeto_do_texto(txt) if objeto_do_texto(txt) != "voto" else assunto, com=[QUEM.get(next((z for z in f if z != "robo"), "cientista"), "cientista")], plano="objeto", hora="neon")
            elif re.search(r"\bA:|Comenta A", txt): g.update(local="praca", com=[prot, "robo"], humor="surpreso", humor_com={"robo": "ironico", prot: "medo"})
            elif quem == "narrador" and i == 1: g.update(objeto=assunto, local="gabinete", com=["robo"])
            F.append(g)
    if F and F[-1]["quem"] == "narrador" and "segue" not in F[-1]["texto"].lower(): F[-1]["texto"] = F[-1]["texto"].rstrip() + " Segue pra ver quem ganhou."
    v = c.get("votacao") or {}; rot = lambda k: re.sub(r"^\s*[AB]\s*[:)]\s*", "", (v.get(k) or {}).get("rotulo", "")).upper(); ct = c.get("thumb_texto") or c.get("titulo_curto", "")
    return dict(id=c["id"], canal="pb", clima="padrao", titulo=c["titulo"], falas=F, pergunta=["A: " + rot("A"), "B: " + rot("B")] if v else None, telao=["VOTE", "A ou B"], chama="COMENTA E SEGUE PRA VER QUEM GANHOU", selo=f"CIDADE 2100 • LEI Nº {lei}" if lei else "CIDADE 2100", capa_texto=[[f"LEI Nº {lei}" if lei else "CIDADE 2100", [255, 255, 255], 96], [ct.upper(), [255, 206, 40], 150]], semente_musica=lei * 7 + 3)


if __name__ == "__main__":
    d = Path(sys.argv[2]); d.mkdir(parents=True, exist_ok=True); (d / "ep.json").write_text(json.dumps(converter(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))), ensure_ascii=False, indent=1), encoding="utf-8"); print("ok", d)
