"""MM-07 · transcrição da faixa inteira SÓ para localizar palavras-chave (LOCAL, _isaac/).
Não grava a letra: o texto dos trechos só é impresso no console; o JSON guarda só palavras-chave e tempos.

Uso: python _isaac/scripts/mm07_transcricao.py <modelo: small|large-v3> <fonte: mono|centro> [t0 t1]
Saída: _isaac/work/mm07m/transc_<modelo>_<fonte>[_t0-t1].json
"""
import sys, json, re, unicodedata
from pathlib import Path
import numpy as np, librosa
from faster_whisper import WhisperModel

ROOT = Path(__file__).resolve().parents[2]
AUDIO = ROOT / "_isaac/audio/MM07_nasceu-em-belem_master.wav"
OUT = ROOT / "_isaac/work/mm07m"; OUT.mkdir(parents=True, exist_ok=True)
KEYS = ["nasceu", "menino", "salvador", "belem", "maravilhoso", "conselheiro", "principe", "paz", "emanuel",
        "jesus", "feliz", "natal", "esperanca", "manjedoura", "messias", "estrela", "luz", "rei", "deus", "senhor",
        "mundo", "maria", "jose", "crianca", "hospedagem", "lugar", "glorias", "gloria", "alegria", "amor", "oh"]
def norm(s): return re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())

def center(y2):
    """canal central: mantém o que está em fase nos dois lados (voz principal), atenua laterais."""
    L, R = [librosa.stft(c, n_fft=2048, hop_length=512) for c in y2]
    M = (L + R) / 2
    m = np.abs(L + R) / (np.abs(L) + np.abs(R) + 1e-9)       # 1 = em fase
    return librosa.istft(M * m ** 4, hop_length=512, length=y2.shape[1])

def load(src, t0=None, t1=None):
    y, sr = librosa.load(str(AUDIO), sr=16000, mono=False)
    if src == "centro": y = center(y)
    else: y = y.mean(0)
    if t0 is not None: y = y[int(t0 * sr):int(t1 * sr)]
    return y.astype(np.float32)

def main():
    model, src = sys.argv[1], sys.argv[2]
    t0 = float(sys.argv[3]) if len(sys.argv) > 3 else None; t1 = float(sys.argv[4]) if len(sys.argv) > 4 else None
    off = t0 or 0.0
    y = load(src, t0, t1)
    m = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=6)
    segs, info = m.transcribe(y, language="pt", word_timestamps=True, vad_filter=False, beam_size=5,
                              condition_on_previous_text=False)
    keys, spans = [], []
    for s in segs:
        print(f"[{s.start + off:7.2f}-{s.end + off:7.2f}] {s.text.strip()}", flush=True)   # console apenas
        spans.append([round(s.start + off, 2), round(s.end + off, 2)])
        for w in s.words or []:
            k = norm(w.word)
            if k in KEYS: keys.append({"k": k, "t": round(w.start + off, 2), "fim": round(w.end + off, 2), "p": round(w.probability, 2)})
    tag = f"transc_{model}_{src}" + (f"_{t0:.0f}-{t1:.0f}" if t0 is not None else "")
    json.dump({"modelo": model, "fonte": src, "chaves": keys, "trechos": spans, "nota": "só palavras-chave; sem letra"},
              open(OUT / f"{tag}.json", "w", encoding="utf8"), ensure_ascii=False, indent=0)
    print("ok", tag, len(keys))

if __name__ == "__main__":
    main()
