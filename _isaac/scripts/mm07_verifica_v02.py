"""MM-07 v02 · verificação por amostragem de um MP4 (LOCAL).
  saltos: python mm07_verifica_v02.py saltos video.mp4 [t_offset]   → quadros com diferença/fluxo fora do normal, longe das trocas planejadas
  quadros: python mm07_verifica_v02.py quadros video.mp4 pasta t1,t2,... [t_offset]   → extrai quadros nos instantes (tempo da faixa)
"""
import sys, json, subprocess, numpy as np, cv2
from pathlib import Path
R = Path(__file__).resolve().parents[2]

def frames(path, w=320, h=180):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(w * h)
        if len(b) < w * h: break
        yield np.frombuffer(b, np.uint8).reshape(h, w).astype(np.float32)

def saltos(path, off=0.0):
    sys.path.insert(0, str(R / "_isaac/scripts"))
    import mm07_musica_v02 as X
    X.configure(0.5); mk = json.load(open(X.MK, encoding="utf8"))
    import mm07_plano_v02 as PL
    S, segs, trans, _, _ = PL.build(mk, X.Shot, X.M1.Flat)
    planned = [tr[1] for tr in trans if tr[0] != "xf_lento"]
    d, fl, prev = [], [], None
    for g in frames(path):
        if prev is not None:
            d.append(float(np.abs(g - prev).mean()))
            f = cv2.calcOpticalFlowFarneback(cv2.resize(prev, (160, 90)), cv2.resize(g, (160, 90)), None, .5, 2, 9, 2, 5, 1.1, 0)
            fl.append(float(np.median(np.linalg.norm(f, axis=2))))
        prev = g
    d, fl = np.array(d), np.array(fl)
    out = []
    for i in range(len(d)):
        lo, hi = max(0, i - 15), min(len(d), i + 16)
        md = np.median(d[lo:hi]) + 0.6; mf = np.median(fl[lo:hi]) + 0.4
        t = off + (i + 1) / 30
        if d[i] > 3.0 * md or fl[i] > 3.0 * mf:
            near = min(abs(t - p) for p in planned) if planned else 9
            out.append((t, d[i], fl[i], near))
    print(f"{len(d) + 1} quadros · diferença média {d.mean():.2f} · fluxo mediano {np.median(fl):.2f}")
    for t, a, b, n in out: print(f"  t={t:8.3f} dif={a:6.2f} fluxo={b:5.2f} {'(troca planejada a %.2fs)' % n if n < 0.5 else 'FORA DE TROCA'}")

def quadros(path, pasta, ts, off=0.0):
    Path(pasta).mkdir(parents=True, exist_ok=True)
    for t in ts:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t - off:.3f}", "-i", path, "-frames:v", "1", f"{pasta}/q_{t:08.3f}.png"])

if __name__ == "__main__":
    if sys.argv[1] == "saltos": saltos(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.0)
    else: quadros(sys.argv[2], sys.argv[3], [float(x) for x in sys.argv[4].split(",")], float(sys.argv[5]) if len(sys.argv) > 5 else 0.0)
