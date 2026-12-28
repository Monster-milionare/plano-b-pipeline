"""python palco3d/voz.py <ep.json> -> <pasta>/voz.wav + tempos.json. Uma voz fixa por personagem, tempo de cada palavra e abertura da boca a 24 fps."""
import asyncio, json, re, subprocess, sys, wave
from pathlib import Path
import numpy as np, edge_tts
import voz_ia
A, F, T = "pt-BR-AntonioNeural", "pt-BR-FranciscaNeural", "pt-BR-ThalitaMultilingualNeural"
VOZES = dict(estudante=(T, "+22Hz", "+20%"), robo=(A, "-22Hz", "+8%"), mae=(F, "-4Hz", "+18%"), cientista=(A, "+16Hz", "+22%"), entregador=(A, "+4Hz", "+20%"), dino=(T, "+40Hz", "+15%"), zelata=(A, "-10Hz", "+8%"), caramelo=(A, "+0Hz", "+16%"), narrador=(A, "-2Hz", "+20%"),
             pinguim=(A, "+6Hz", "+24%"), tomate=(A, "+24Hz", "+24%"), queijo=(A, "-20Hz", "+4%"), ovo=(A, "+38Hz", "+30%"), pudim=(T, "+8Hz", "+18%"), leite=(A, "-6Hz", "+14%"), pimenta=(F, "+24Hz", "+28%"), brocolis=(A, "+34Hz", "+12%"), cenoura=(F, "+6Hz", "+22%"))
ep, S = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2]); S.mkdir(parents=True, exist_ok=True)


NARRA = "narrador_gel" if ep.get("canal") == "gel" else "narrador_pb"      # vozes proprias: palco3d/vozes/<nome>.wav (ver elenco_vozes.py); a do edge-tts fica de reserva


def limpo(t): return t.replace("{", "").replace("}", "")
def hz(tom, k): return f"{int(tom[:-2]) + k:+d}Hz"


async def fala(txt, arq, voz, tom, rit, vol="+0%"):
    for k in range(5):
        pal = []; v = voz if k < 3 else {A: F, F: A, T: F}[voz]
        try:
            with open(arq, "wb") as f:
                async for x in edge_tts.Communicate(txt, v, rate=rit, pitch=tom, volume=vol, boundary="WordBoundary").stream():
                    if x["type"] == "audio": f.write(x["data"])
                    elif x["type"] == "WordBoundary": pal.append([x["text"], x["offset"] / 1e7, (x["offset"] + x["duration"]) / 1e7])
            if pal: return pal
        except Exception as e: print("falhou:", v, str(e)[:90])
        await asyncio.sleep(2 + 3 * k)
    raise SystemExit("sem voz")


t, falas, ent, PI = .12, [], [], []
for i, f in enumerate(ep["falas"]):
    a = S / f"f{i}.mp3"; v, tom, rit = VOZES[f["quem"]]; g = f.get("grito"); q = NARRA if f["quem"] == "narrador" else f["quem"]; p = voz_ia.falar(f["texto"], q, a, None, bool(g)) or asyncio.run(fala(limpo(f["texto"]), a, v, hz(tom, 14) if g else tom, rit, "+40%" if g else "+0%")); fim = max(x[2] for x in p) + .08
    falas.append(dict(i=i, quem=f["quem"], texto=f["texto"], ini=round(t, 3), fim=round(t + fim, 3), palavras=[[w, round(t + x, 3), round(t + y, 3)] for w, x, y in p])); ent.append((a, t, fim, bool(g)))
    feias = {w.strip(".,!?").lower() for x in re.findall(r"\{(.*?)\}", f["texto"]) for w in x.split()}
    # pedido do Andre (27/12/2026): bipe curtinho so no comeco da palavra, o resto do palavrao da pra ouvir
    PI += [[round(t + a1, 3), round(t + a1 + max(.09, min(.15, (b1 - a1) * .36)), 3)] for w, a1, b1 in p if w.strip(".,!?").lower() in feias]
    fimac = any(z.get("em", "fim") == "fim" for z in (f.get("acao") if isinstance(f.get("acao"), list) else [f["acao"]] if f.get("acao") else [])); t += fim + f.get("pausa", .95 if fimac else .1)
total = round(t + ep.get("cauda", .9), 3); cmd = ["ffmpeg", "-y", "-v", "error"]; fl = ""
for i, (a, ini, d, g) in enumerate(ent): cmd += ["-i", str(a)]; fl += f"[{i}]atrim=0:{d:.3f},afade=t=out:st={d-.05:.3f}:d=0.05,dynaudnorm=f=200:g=5:m=6{",volume=9dB,asoftclip=type=atan,volume=-1dB,aecho=0.8:0.6:38:0.18" if g else ""},adelay={int(ini*1000)}:all=1[a{i}];"
mudo = "+".join(f"between(t,{x},{y})" for x, y in PI) or "0"
fl += "".join(f"[a{i}]" for i in range(len(ent))) + f"amix={len(ent)}:normalize=0,apad=whole_dur={total},loudnorm=I=-16:TP=-1.5,aresample=48000,volume=0:enable='{mudo}'[s];sine=f=1000:r=48000:d={total},volume=0.42,volume=0:enable='not({mudo})'[b];[s][b]amix=2:normalize=0[o]"
subprocess.run(cmd + ["-filter_complex", fl, "-map", "[o]", "-t", str(total), "-ac", "1", str(S / "voz.wav")], check=True); [a.unlink() for a, *_ in ent]
w = wave.open(str(S / "voz.wav")); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768; n = round(total * 24); h = 2000; r = np.array([np.sqrt((x[i * h:(i + 1) * h] ** 2).mean()) if (i + 1) * h <= len(x) else 0 for i in range(n)]); r = np.clip((r / (np.percentile(r, 92) + 1e-6)), 0, 1.1); r = np.convolve(r, [.2, .6, .2], "same")
(S / "tempos.json").write_text(json.dumps(dict(total=total, pi=PI, falas=falas, boca=[round(float(q), 2) for q in r]), ensure_ascii=False), encoding="utf-8"); print("total", total, [(f["quem"], f["ini"], f["fim"]) for f in falas])
