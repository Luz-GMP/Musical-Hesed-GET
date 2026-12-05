"""MM-11 · Luz do Mundo (Fernandinho) · análise de sinal (sem Whisper, sem ouvir). LOCAL (_isaac/), não vai para o repo.
Adaptado de mm04_analise_v01.py. Reproduz os números usados em _isaac/edicao/MM11_letra_refroes_tempos.json
(PROVISÓRIO; conferir de ouvido). O áudio é um CORTE (3m38s com fade) da gravação, não o master de palco (P-02).
Uso: python _isaac/scripts/mm11_analise_v01.py [bpm]   -> pulso, tabela por compasso (4/4), fade, repetições e novidade
Precisa de ffmpeg no PATH e numpy/scipy."""
import subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import stft
from scipy.ndimage import uniform_filter1d

ROOT = Path(__file__).resolve().parents[2]
AUD = ROOT / "_isaac/audio/Luz-do-Mundo_cortada-3m38s-fade.mp3"
SR = 22050

def decode():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(AUD), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)

def flux(x, n=1024, hop=128):
    f, t, Z = stft(x, SR, nperseg=n, noverlap=n - hop, boundary=None, padded=False)
    L = np.log1p(100 * np.abs(Z)); fl = np.r_[0, np.maximum(0, np.diff(L, axis=1)).sum(0)]
    fps = SR / hop
    return np.maximum(fl - uniform_filter1d(fl, int(fps)), 0), fps

def comb(fl, fps, bpm, a=0, b=None):
    P = 60 / bpm * fps; best = (0, 0); b = len(fl) - 1 if b is None else b
    for ph in np.linspace(0, P, 48, endpoint=False):
        idx = np.round(a + ph + np.arange(0, (b - a - ph - 1) / P) * P).astype(int); s = fl[idx].mean()
        if s > best[0]: best = (s, (a + ph) / fps)
    return best

def main():
    st = decode(); mono = st.mean(1); dur = len(mono) / SR
    print(f"duração {dur:.2f} s")
    fl, ffps = flux(mono)
    sc = [(b, *comb(fl, ffps, b)) for b in np.arange(60, 180, 0.25)]
    base = np.mean([s for _, s, _ in sc])
    print("pulso (pente sobre o fluxo espectral, faixa toda): melhores candidatos")
    for b, s, p in sorted(sc, key=lambda v: -v[1])[:8]: print(f"  {b:7.2f} bpm  força {s / base:.2f}  fase {p:.3f} s")
    bpm = float(sys.argv[1]) if len(sys.argv) > 1 else sorted(sc, key=lambda v: -v[1])[0][0]
    # estabilidade da fase em janelas de 30 s
    print(f"\nfase do pulso a {bpm} bpm por janela de 30 s (deriva = andamento não fixo / corte)")
    beat = 60 / bpm
    for w0 in range(0, int(dur) - 20, 30):
        s, p = comb(fl, ffps, bpm, int(w0 * ffps), int(min(w0 + 30, dur) * ffps))
        print(f"  {w0:4d}-{w0 + 30:4d} s  fase mod batida {p % beat:.3f} s  força {s / base:.2f}")
    # tempos fortes: maior soma de graves nos 4 tempos possíveis
    n, hop = 2048, 512
    f, t, ZM = stft(mono, SR, nperseg=n, noverlap=n - hop, boundary=None, padded=False)
    _, _, ZS = stft((st[:, 0] - st[:, 1]) / 2, SR, nperseg=n, noverlap=n - hop, boundary=None, padded=False)
    fps = SR / hop; P = np.abs(ZM) ** 2; PS = np.abs(ZS) ** 2
    band = lambda lo, hi: P[(f >= lo) & (f < hi)].sum(0)
    _, ph0 = comb(fl, ffps, bpm)
    low = band(30, 120); kick = []
    for k in range(4):
        idx = (np.arange(ph0 + k * beat, dur, 4 * beat) * fps).astype(int); idx = idx[idx < len(low)]
        kick.append(low[idx].mean())
    k0 = int(np.argmax(kick)); BAR = 4 * beat; T0 = (ph0 + k0 * beat) % BAR - BAR
    print(f"\ncompasso 4/4 = {BAR:.3f} s; tempo forte provável em {T0 + BAR:.3f} + n×{BAR:.3f} (graves por tempo: {np.round(np.array(kick) / max(kick), 2)})")
    m = (f > 300) & (f < 3400)
    cen = (P[m] * (P[m] > 4 * PS[m])).sum(0) / (P[m].sum(0) + PS[m].sum(0) + 1e-9)
    tot, lo, hi, pres = P.sum(0), band(30, 120), band(6000, 11000), band(2000, 4500)
    nb = int((dur - T0) / BAR)
    rows = []
    for k in range(nb):
        a, b = int(max(T0 + k * BAR, 0) * fps), int(min(T0 + (k + 1) * BAR, dur) * fps)
        if b <= a: continue
        rows.append((k, T0 + k * BAR, 10 * np.log10(tot[a:b].mean() + 1e-12), 10 * np.log10(lo[a:b].mean() + 1e-12),
                     10 * np.log10(hi[a:b].mean() + 1e-12), 10 * np.log10(pres[a:b].mean() + 1e-12), cen[a:b].mean()))
    R = np.array(rows); mx = R[:, 2:6].max(0); R[:, 2:6] -= mx
    print("\ncomp   t0(s)  total grave agudo pres  centro(voz?)")
    for k, t0, a, b, c, d, e in R:
        print(f"{int(k):4d} {t0:7.2f} {a:6.1f} {b:5.1f} {c:5.1f} {d:5.1f}  {e:4.2f} {'#' * int(e * 30)}")
    # fade final: RMS por segundo nos últimos 25 s
    rms = [20 * np.log10(np.sqrt((mono[int(s * SR):int((s + 1) * SR)] ** 2).mean()) + 1e-9) for s in range(int(dur))]
    ref = np.median(rms[-60:-25])
    print("\nRMS (dB rel. à mediana 158–193 s) nos últimos 25 s:")
    print("  " + " ".join(f"{int(dur) - 25 + i}:{rms[-25 + i] - ref:+.0f}" for i in range(25)))
    # repetições harmônicas (croma por compasso) e novidade (Foote, núcleo 4 compassos)
    mm = (f > 80) & (f < 2000); pc = np.round(12 * np.log2(f[mm] / 440)) % 12; A = np.sqrt(P[mm])
    Cr = np.stack([A[pc == k].sum(0) for k in range(12)]); Cr /= Cr.sum(0, keepdims=True) + 1e-9
    B = np.stack([Cr[:, int(max(T0 + k * BAR, 0) * fps):int(min(T0 + (k + 1) * BAR, dur) * fps) + 1].mean(1) for k in range(nb)], 1)
    B -= B.mean(0, keepdims=True); B /= np.linalg.norm(B, axis=0, keepdims=True) + 1e-9; SS = B.T @ B
    print("\nblocos de 4 compassos: trecho mais parecido (fora do vizinho)")
    for s0 in range(0, nb - 4, 4):
        best = max((np.mean([SS[s0 + j, s1 + j] for j in range(4)]), s1) for s1 in range(nb - 4) if abs(s1 - s0) >= 4)
        print(f"  comp {s0:3d} {T0 + s0 * BAR:6.1f} s  ~  comp {best[1]:3d} {T0 + best[1] * BAR:6.1f} s  ({best[0]:.2f})")
    K = 4; ker = np.kron(np.array([[1, -1], [-1, 1]]), np.ones((K, K)))
    nov = [(SS[i - K:i + K, i - K:i + K] * ker).sum() if K <= i < nb - K else 0 for i in range(nb)]
    top = sorted(range(nb), key=lambda i: -nov[i])[:14]
    print("\nnovidade harmônica (fronteiras prováveis):", ", ".join(f"{T0 + i * BAR:.1f}s" for i in sorted(top)))
    # tom provável por janela de 16 compassos (perfil maior de Krumhansl)
    prof = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
    names = ["A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#"]
    print("\ntom maior provável por janela (mudança de tom = modulação):")
    for s0 in range(0, nb, 8):
        v = Cr[:, int(max(T0 + s0 * BAR, 0) * fps):int(min(T0 + (s0 + 8) * BAR, dur) * fps)].mean(1)
        cc = [np.corrcoef(v, np.roll(prof, k))[0, 1] for k in range(12)]
        print(f"  {T0 + s0 * BAR:6.1f} s  {names[int(np.argmax(cc))]}  ({max(cc):.2f})")

if __name__ == "__main__":
    main()
