"""python palco3d/vozes_sotaque.py <saida> <nome>...: mede se a voz tem sotaque do Brasil e, se nao tiver, inventa outra e escolhe a mais brasileira.
Como mede: no Brasil "ti/di/te/de" no fim viram "tchi/dji"; em Portugal nao. Um reconhecedor de fonemas (wav2vec2 espeak, Apache 2.0) conta isso.
Nome com ! no fim = refazer de qualquer jeito."""
import gc, json, re, shutil, sys, time
from pathlib import Path
import numpy as np, soundfile as sf, torch
from huggingface_hub import hf_hub_download
from transformers import Wav2Vec2ForCTC
from qwen_tts import Qwen3TTSModel
import voz_ia
from elenco_vozes import ELENCO, FALAS_BR
S = Path(sys.argv[1]); S.mkdir(parents=True, exist_ok=True); torch.set_num_threads(4); V = Path(__file__).resolve().parent / "vozes"; NOMES = [n.rstrip("!") for n in sys.argv[2:]]; FORCA = {n[:-1] for n in sys.argv[2:] if n.endswith("!")}
TESTE = "Gente, de verdade: que dia quente na cidade! De noite, a tia disse que o leite estava diferente. Entende?"
SOT = " She/he was born and raised in São Paulo, Brazil. Strong BRAZILIAN Portuguese accent, the way people speak on Brazilian TV soap operas. NOT from Portugal, never European Portuguese."
MF = "facebook/wav2vec2-lv-60-espeak-cv-ft"; F = Wav2Vec2ForCTC.from_pretrained(MF).eval(); VOC = {i: t for t, i in json.load(open(hf_hub_download(MF, "vocab.json"))).items()}


def fones(p):
    x, sr = sf.read(p, dtype="float32"); x = x if x.ndim == 1 else x.mean(1); y = np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype(np.float32); y = (y - y.mean()) / (y.std() + 1e-6)
    with torch.no_grad(): ids = F(torch.tensor(y)[None]).logits[0].argmax(-1).tolist()
    o = []; u = None
    for i in ids:
        if i != u and not VOC[i].startswith("<"): o.append(VOC[i])
        u = i
    return o


def nota(p, texto):
    f = fones(p); t = texto.lower(); esp = len(re.findall(r"[td]i(?!v)|[td]es?\b", t)) or 1; br = sum(x.startswith(("tʃ", "dʒ")) for x in f); chiado = sum(x.startswith("ʃ") for x in f) - len(re.findall(r"ch|x", t)); return round(min(1.2, br / esp), 2), dict(br=br, esperado=esp, chiado=chiado, fones=" ".join(f))


def base(): return Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32)
def falar(m, ref, txt, dst, seed=7):
    torch.manual_seed(seed); w, sr = m.generate_voice_clone(text=TESTE, language="Portuguese", ref_audio=str(ref), ref_text=txt, max_new_tokens=260); sf.write(dst, np.asarray(w[0], dtype=np.float32), sr)


R = {}; m = base()
for n in NOMES:
    falar(m, V / f"{n}.mp3", (V / f"{n}.txt").read_text(encoding="utf-8").strip(), S / f"{n}_atual.wav"); a, d = nota(S / f"{n}_atual.wav", TESTE); R[n] = dict(atual=a, det=d); print(n, a, d, flush=True)
del m; gc.collect()
fazer = [n for n in NOMES if n in FORCA or R[n]["atual"] < .55]; print("refazer:", fazer, flush=True)
if fazer:
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
    for n in fazer:
        t = FALAS_BR[n]; R[n]["novas"] = []
        for k in range(1, 6):
            torch.manual_seed(1000 + 77 * k + len(n)); w, sr = m.generate_voice_design(text=t, language="Portuguese", instruct=ELENCO[n][0] + SOT, max_new_tokens=300); p = S / f"{n}_nova{k}.wav"; sf.write(p, np.asarray(w[0], dtype=np.float32), sr); a, d = nota(p, t); R[n]["novas"].append(dict(k=k, nota=a, dur=round(len(w[0]) / sr, 1), **d)); print(n, k, a, d, flush=True)
    del m; gc.collect(); m = base()
    for n in fazer:
        top = sorted(R[n]["novas"], key=lambda r: (-r["nota"], r["chiado"]))[:2]
        for r in top: falar(m, S / f"{n}_nova{r['k']}.wav", FALAS_BR[n], S / f"{n}_teste{r['k']}.wav"); r["teste"], d = nota(S / f"{n}_teste{r['k']}.wav", TESTE); print(n, "teste", r["k"], r["teste"], d, flush=True)
        R[n]["melhor"] = max(top, key=lambda r: (r["teste"], r["nota"]))["k"]
(S / f"{NOMES[0]}.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
