"""MM-04 · Há Muito Tempo Atrás · análise de sinal (sem Whisper, sem letra). LOCAL (_isaac/), não vai para o repo.
Reproduz os números usados em _isaac/edicao/MM04_letra_refroes_tempos.json (PROVISÓRIO; conferir de ouvido).
Uso: python _isaac/scripts/mm04_analise_v01.py            -> imprime pulso, tabela por compasso e repetições
Precisa de ffmpeg no PATH e numpy/scipy."""
import subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import stft
from scipy.ndimage import uniform_filter1d

ROOT = Path(__file__).resolve().parents[2]
AUD = ROOT / "_isaac/audio/Ha-Muito-Tempo-Atras_CDT.mp3"
SR = 22050

def decode():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(AUD), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)

def flux(x, n=1024, hop=128):
    f, t, Z = stft(x, SR, nperseg=n, noverlap=n - hop, boundary=None, padded=False)
    L = np.log1p(100 * np.abs(Z)); fl = np.r_[0, np.maximum(0, np.diff(L, axis=1)).sum(0)]
    fps = SR / hop
    return np.maximum(fl - uniform_filter1d(fl, int(fps)), 0), fps

def comb(fl, fps, bpm):
    P = 60 / bpm * fps; best = (0, 0)
    for ph in np.linspace(0, P, 48, endpoint=False):
        idx = np.round(ph + np.arange(0, (len(fl) - ph - 1) / P) * P).astype(int); s = fl[idx].mean()
        if s > best[0]: best = (s, ph / fps)
    return best

def main():
    st = decode(); mono = st.mean(1)
    fl, ffps = flux(mono)
    sc = [(b, *comb(fl, ffps, b)) for b in np.arange(70, 200, 0.25)]
    base = np.mean([s for _, s, _ in sc])
    print("pulso (pente sobre o fluxo espectral): melhores candidatos")
    for b, s, p in sorted(sc, key=lambda v: -v[1])[:6]: print(f"  {b:7.2f} bpm  força {s / base:.2f}  fase {p:.3f} s")
    # tabela por compasso de 3 tempos a 160 bpm
    BAR, T0 = 1.125, 1.09 - 1.125
    n, hop = 2048, 512
    f, t, ZM = stft(mono, SR, nperseg=n, noverlap=n - hop, boundary=None, padded=False)
    _, _, ZS = stft((st[:, 0] - st[:, 1]) / 2, SR, nperseg=n, noverlap=n - hop, boundary=None, padded=False)
    fps = SR / hop; P = np.abs(ZM) ** 2; PS = np.abs(ZS) ** 2
    band = lambda lo, hi: P[(f >= lo) & (f < hi)].sum(0)
    m = (f > 300) & (f < 3400)
    cen = (P[m] * (P[m] > 4 * PS[m])).sum(0) / (P[m].sum(0) + PS[m].sum(0) + 1e-9)
    tot, low = P.sum(0), band(30, 120)
    nb = int((239 - T0) / BAR)
    print("\ncompasso  t0(s)   total  grave  centro(voz?)")
    rows = []
    for k in range(nb):
        a, b = int(max(T0 + k * BAR, 0) * fps), int((T0 + (k + 1) * BAR) * fps)
        rows.append((10 * np.log10(tot[a:b].mean() + 1e-12), 10 * np.log10(low[a:b].mean() + 1e-12), cen[a:b].mean()))
    R = np.array(rows); R[:, 0] -= R[:, 0].max(); R[:, 1] -= R[:, 1].max()
    for k, (a, b, c) in enumerate(R):
        print(f"{k:4d}  {T0 + k * BAR:7.2f}  {a:6.1f} {b:6.1f}   {c:4.2f} {'#' * int(c * 30)}")
    # repetições harmônicas (croma por compasso)
    mm = (f > 80) & (f < 2000); pc = np.round(12 * np.log2(f[mm] / 440)) % 12; A = np.sqrt(P[mm])
    Cr = np.stack([A[pc == k].sum(0) for k in range(12)]); Cr /= Cr.sum(0, keepdims=True) + 1e-9
    B = np.stack([Cr[:, int(max(T0 + k * BAR, 0) * fps):int((T0 + (k + 1) * BAR) * fps)].mean(1) for k in range(nb)], 1)
    B -= B.mean(0, keepdims=True); B /= np.linalg.norm(B, axis=0, keepdims=True) + 1e-9; SS = B.T @ B
    print("\nblocos de 8 compassos: trecho mais parecido (fora do vizinho)")
    for s0 in range(0, nb - 8, 8):
        best = max((np.mean([SS[s0 + j, s1 + j] for j in range(8)]), s1) for s1 in range(nb - 8) if abs(s1 - s0) >= 8)
        print(f"  {T0 + s0 * BAR:6.1f} s  ~  {T0 + best[1] * BAR:6.1f} s  ({best[0]:.2f})")

if __name__ == "__main__":
    main()
