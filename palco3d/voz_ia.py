"""Vozes proprias dos canais (Qwen3-TTS, Apache 2.0, roda de graca no GitHub). Serve pra todos os motores.
Cada personagem tem vozes/<nome>.mp3 + .txt (amostra aprovada, voz inventada por descricao); aqui a mesma voz fala qualquer texto.
falar(texto, nome, arq) -> [[palavra, ini, fim], ...] no mesmo formato do edge-tts, ou None se nao ficou bom (ai o motor usa a voz antiga)."""
import difflib, os, re, subprocess, unicodedata
from pathlib import Path
B = Path(__file__).resolve().parent; PASTA = next((p for p in (B / "vozes", B.parent / "vozes_ia", B / "vozes_ia") if p.is_dir()), B / "vozes")
MODELO = os.environ.get("VOZ_IA_MODELO", "Qwen/Qwen3-TTS-12Hz-1.7B-Base"); _m = _w = None; _p = {}


def tem(nome): return bool(nome) and (PASTA / f"{nome}.mp3").exists() and (PASTA / f"{nome}.txt").exists() and not os.environ.get("SEM_VOZ_IA")
def _n(s): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())


def _motor():
    global _m, _w
    if _m is None:
        import torch
        from qwen_tts import Qwen3TTSModel
        from faster_whisper import WhisperModel
        torch.set_num_threads(os.cpu_count() or 4); _m = Qwen3TTSModel.from_pretrained(MODELO, device_map="cpu", dtype=torch.float32); _w = WhisperModel("small", device="cpu", compute_type="int8")
    return _m, _w


def _tempos(texto, x, sr, w):
    """alinha o texto certo com o que o reconhecedor ouviu; o que ele errar entra por interpolacao."""
    import numpy as np
    toks = texto.split(); env = np.abs(x); lim = max(.012, env.max() * .035); on = np.where(env > lim)[0]
    if not len(on): return None, 0, 0, 0
    a0, b0 = max(0, on[0] / sr - .03), min(len(x) / sr, on[-1] / sr + .06)
    y = np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype(np.float32); g, _ = w.transcribe(y, language="pt", word_timestamps=True, beam_size=3, initial_prompt=texto, condition_on_previous_text=False)
    O = [(_n(p.word), p.start, p.end) for z in g for p in (z.words or []) if _n(p.word)]; A = [_n(t) for t in toks]; T = [None] * len(toks); ok = 0
    for i, j, n in difflib.SequenceMatcher(None, A, [o[0] for o in O], autojunk=False).get_matching_blocks():
        for k in range(n): T[i + k] = [O[j + k][1], O[j + k][2]]; ok += 1
    i = 0
    while i < len(T):
        if T[i] is None:
            j = i
            while j < len(T) and T[j] is None: j += 1
            a = T[i - 1][1] if i else a0; b = T[j][0] if j < len(T) else b0; b = max(b, a + .06 * (j - i)); c = [len(A[k]) + 2 for k in range(i, j)]; s = sum(c); t = a
            for k in range(i, j): d = (b - a) * c[k - i] / s; T[k] = [t, t + d * .95]; t += d
            i = j
        else: i += 1
    P = []; t = a0
    for tk, (a, b) in zip(toks, T): a = max(a, t); b = max(b, a + .05); P.append([tk, round(float(a - a0), 3), round(float(b - a0), 3)]); t = b
    return P, ok / max(1, len(toks)), float(a0), float(b0)


# letras por segundo de cada personagem (o resto usa 15.5): o Andre nao gosta de fala arrastada
PASSO = dict(queijo=12.5, brocolis=12, leite=13.5, robo=13, criatura=12.5, vovo=14, iara=13.5, pescador=14, cenoura=16.5, ovo=16.5, narrador_ma=17, narradora_ma=17, narrador_pb=17, narrador_gel=17)


def falar(texto, nome, arq, ritmo=None, forca=False, tentativas=3):
    if not tem(nome): return None
    try:
        import numpy as np, soundfile as sf, torch
        m, w = _motor()
        if nome not in _p: _p[nome] = m.create_voice_clone_prompt(ref_audio=str(PASTA / f"{nome}.mp3"), ref_text=(PASTA / f"{nome}.txt").read_text(encoding="utf-8").strip())
        limpo = re.sub(r"\s+", " ", texto.replace("{", "").replace("}", "")).strip(); fala = limpo[:-1] + "!" if forca and limpo[-1] == "." else limpo; esperado = .35 + len(limpo) / 15; melhor = None
        for k in range(tentativas):
            torch.manual_seed(7 + 31 * k + sum(map(ord, limpo)) % 999); o, sr = m.generate_voice_clone(text=fala, language="Portuguese", voice_clone_prompt=_p[nome], max_new_tokens=int(12.5 * esperado * 2.6) + 30, temperature=.9 if k == 0 else .75)
            x = np.asarray(o[0], dtype=np.float32); P, nota, a, b = _tempos(limpo, x, sr, w)
            if P is None: continue
            dur = b - a; nota -= .4 * (dur > esperado * 2.1 or dur < esperado * .4)
            if melhor is None or nota > melhor[0]: melhor = (nota, x[int(a * sr):int(b * sr)], sr, P)
            if nota >= .85: break
        if melhor is None or melhor[0] < .55: print(f"[voz_ia] {nome}: nao ficou claro, vai a voz antiga: {limpo[:50]}", flush=True); return None
        nota, x, sr, P = melhor; ritmo = ritmo or min(1.3, max(.95, (len(x) / sr) * PASSO.get(nome, 15.5) / max(12, len(limpo)))); tmp = str(arq) + ".tmp.wav"; sf.write(tmp, x, sr); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-af", f"atempo={ritmo:.4f},apad=pad_dur=0.15", "-ac", "1", "-ar", "24000", "-b:a", "128k", str(arq)], check=True); os.unlink(tmp)
        print(f"[voz_ia] {nome}: {nota:.2f} {len(x)/sr/ritmo:.1f}s (tentativa {k+1})", flush=True); return [[p, round(i / ritmo, 3), round(f / ritmo, 3)] for p, i, f in P]
    except Exception as e: print("[voz_ia] falhou, voz antiga:", str(e)[:200], flush=True); return None
