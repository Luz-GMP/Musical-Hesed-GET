"""Folhas de contato para conferência (LOCAL). Renderiza quadros pelo motor (paralelo) ou extrai do MP4.
  python mm07_folha.py motor <saida.png> <t0> <t1> <passo> [colunas] [largura_miniatura]
  python mm07_folha.py mp4 <video.mp4> <saida.png> <t0> <t1> <passo> [colunas] [largura]
  python mm07_folha.py lista <saida.png> t1,t2,... [colunas] [largura]        (motor)
"""
import sys, math, subprocess
from pathlib import Path
import numpy as np, cv2
sys.path.insert(0, str(Path(__file__).parent))

def job(fis):
    import json, mm07_musica_v01 as E
    cv2.setNumThreads(1); E.configure(0.5)
    mk = json.load(open(E.MK, encoding="utf8")); C = E.Clip(E.build(mk, E.Shot, E.Flat, E.Word))
    return [(fi, C.frame(fi, impact=E.impact_of(mk, fi))) for fi in fis]

def sheet(items, out, cols, tw):
    th = int(tw * 9 / 16); rows = math.ceil(len(items) / cols)
    S = np.zeros((rows * (th + 16), cols * tw, 3), np.uint8)
    for k, (lab, im) in enumerate(items):
        r, c = divmod(k, cols); y, x = r * (th + 16), c * tw
        S[y + 16:y + 16 + th, x:x + tw] = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
        cv2.putText(S, lab, (x + 3, y + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1)
    cv2.imwrite(out, cv2.cvtColor(S, cv2.COLOR_RGB2BGR))

def main():
    mode = sys.argv[1]
    if mode in ("motor", "lista"):
        out = sys.argv[2]
        if mode == "motor":
            t0, t1, st = map(float, sys.argv[3:6]); rest = sys.argv[6:]
            ts = list(np.arange(t0, t1 + 1e-6, st))
        else:
            ts = [float(x) for x in sys.argv[3].split(",")]; rest = sys.argv[4:]
        cols = int(rest[0]) if rest else 6; tw = int(rest[1]) if len(rest) > 1 else 320
        fis = [int(round(t * 30)) for t in ts]
        import multiprocessing as mp
        chunks = [fis[i::8] for i in range(8)]
        with mp.Pool(8) as p: res = dict(x for r in p.map(job, [c for c in chunks if c]) for x in r)
        sheet([(f"{fi / 30:.2f}", res[fi]) for fi in fis], out, cols, tw)
    else:
        vid, out = sys.argv[2], sys.argv[3]; t0, t1, st = map(float, sys.argv[4:7]); rest = sys.argv[7:]
        cols = int(rest[0]) if rest else 6; tw = int(rest[1]) if len(rest) > 1 else 320
        cap = cv2.VideoCapture(vid); items = []
        for t in np.arange(t0, t1 + 1e-6, st):
            fi = int(round(t * 30)); cap.set(cv2.CAP_PROP_POS_FRAMES, fi); ok, im = cap.read()
            if ok: items.append((f"{fi / 30:.2f}", cv2.cvtColor(im, cv2.COLOR_BGR2RGB)))
        sheet(items, out, cols, tw)
    print("ok", out)

if __name__ == "__main__":
    main()
