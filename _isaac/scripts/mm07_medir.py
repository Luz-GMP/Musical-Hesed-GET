"""MM-07 · medição fina do início de palavras-chave (LOCAL, _isaac/). Método do v02:
1) consenso dos modelos numa janela larga; 2) janelas cortadas progressivamente: a palavra deixa de ser
reconhecida quando a janela começa depois do início dela; 3) ataque vocal no canal central (fluxo espectral 250-4000 Hz).
Não grava letra: só a palavra procurada e tempos.

Uso: python _isaac/scripts/mm07_medir.py <lista.json> <saida.json> [modelo=small]
lista.json: [{"id":..., "k": "nasceu", "t": 116.4}, ...]  (t aproximado)
"""
import sys, json, re, unicodedata
from pathlib import Path
import numpy as np, librosa
from faster_whisper import WhisperModel
sys.path.insert(0, str(Path(__file__).parent))
from mm07_transcricao import load, norm

SR = 16000
def flux_onsets(y):
    S = np.abs(librosa.stft(y, n_fft=1024, hop_length=160))
    f = librosa.fft_frequencies(sr=SR, n_fft=1024); b = (f > 250) & (f < 4000)
    L = np.log1p(S[b] * 10)
    fl = np.maximum(0, np.diff(L, axis=1)).sum(0)
    fl = np.concatenate([[0], fl]); t = np.arange(len(fl)) * 160 / SR
    pk = librosa.util.peak_pick(fl, pre_max=3, post_max=3, pre_avg=10, post_avg=10, delta=np.percentile(fl, 75) * 0.5, wait=5)
    return t, fl, t[pk], fl[pk]

def main():
    items = json.load(open(sys.argv[1], encoding="utf8")); outp = sys.argv[2]
    model = sys.argv[3] if len(sys.argv) > 3 else "small"
    yc = load("centro"); ym = load("mono")
    m = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=10)
    ft, fl, ot, ov = flux_onsets(yc)
    res = []
    for it in items:
        k, ta = it["k"], it["t"]; kk = norm(k)
        def find(y, a, b, beam=5):
            seg, _ = m.transcribe(y[int(a * SR):int(b * SR)], language="pt", word_timestamps=True, vad_filter=False,
                                  beam_size=beam, condition_on_previous_text=False)
            hits = []
            for s in seg:
                for w in s.words or []:
                    if norm(w.word).startswith(kk[:5]) or norm(w.word) == kk: hits.append(round(a + w.start, 2))
            return hits
        wide = {}
        for nm, y in (("centro", yc),):
            h = find(y, ta - 5.0, ta + 4.0); wide[nm] = [x for x in h if abs(x - ta) < 1.6]
        # janelas cortadas: de ta-0.4 a ta+0.4 a cada 0.1 (busca gulosa)
        cut = []
        for s in np.arange(ta - 0.4, ta + 0.41, 0.1):
            h = find(yc, s, ta + 2.2, beam=1); ok = any(abs(x - ta) < 1.2 for x in h)
            cut.append((round(float(s), 2), ok))
        last_ok = max([s for s, ok in cut if ok], default=None)
        first_no = min([s for s, ok in cut if not ok and (last_ok is None or s > last_ok - 0.05)], default=None)
        near = [(round(float(o), 2), round(float(v), 1)) for o, v in zip(ot, ov) if ta - 0.8 <= o <= ta + 0.8]
        r = dict(it, largo=wide, janelas=cut, ultima_ok=last_ok, primeira_falha=first_no, ataques=near)
        print(json.dumps(r, ensure_ascii=False), flush=True); res.append(r)
    json.dump(res, open(outp, "w", encoding="utf8"), ensure_ascii=False, indent=0)

if __name__ == "__main__":
    main()
