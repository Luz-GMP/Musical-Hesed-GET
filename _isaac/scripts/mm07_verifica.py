"""Verificação do MP4 da prévia (LOCAL): diferença e fluxo ótico entre quadros vizinhos em TODO o vídeo,
saltos fora do padrão, emendas dos trechos do render, e folhas de contato das palavras no tempo medido.
  python _isaac/scripts/mm07_verifica.py <video.mp4>
"""
import sys, json, math
from pathlib import Path
import numpy as np, cv2
sys.path.insert(0, str(Path(__file__).parent))
import mm07_musica_v01 as E

def main():
    vid = sys.argv[1]; out = E.ROOT / "_isaac/work/mm07m/verif"; out.mkdir(parents=True, exist_ok=True)
    mk = json.load(open(E.MK, encoding="utf8"))
    cap = cv2.VideoCapture(vid); prev = None; D, F = [], []
    keep = {}
    want = {}
    for w in mk["palavras"]:
        for k, dt in enumerate((-0.10, 0.0, 0.10, 0.25, 0.50)):
            want.setdefault(int(round((w["t_inicio"] + dt) * 30)), []).append((w["id"], k))
    fi = 0
    while True:
        ok, im = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(im, (240, 135), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        if prev is not None:
            D.append(float(np.abs(g.astype(np.float32) - prev).mean()))
            fl = cv2.calcOpticalFlowFarneback(prev.astype(np.uint8), g, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            F.append(float(np.median(np.linalg.norm(fl, axis=2))) * 4)    # px em 960
        else: D.append(0.0); F.append(0.0)
        prev = g.astype(np.float32)
        if fi in want: keep[fi] = cv2.resize(im, (240, 135), interpolation=cv2.INTER_AREA)
        fi += 1
    n = fi; D, F = np.array(D), np.array(F)
    np.save(out / "diff.npy", D); np.save(out / "flow.npy", F)
    # saltos: diferença muito acima da vizinhança (janela de ±8 quadros) sem acompanhar o fluxo
    sus = []
    for i in range(2, n - 2):
        loc = np.r_[D[max(0, i - 8):i], D[i + 1:i + 9]]
        base = np.median(loc) + 1e-3
        if D[i] > 2.5 * base and D[i] > 4.0: sus.append((i, D[i], base, F[i]))
    trans = [(tr["t"], tr["tipo"]) for tr in mk.get("transicoes", [])]
    print(f"quadros lidos: {n}  · diferença média {D.mean():.2f}  · máx {D.max():.2f} em {D.argmax() / 30:.2f}s")
    print("suspeitos (quadro, t, dif, base, fluxo, transição mais próxima):")
    for i, d, b, f in sus:
        tt = i / 30; near = min(trans, key=lambda x: abs(x[0] - tt)) if trans else (0, "")
        print(f"  {i:5d} {tt:8.3f} dif={d:6.2f} base={b:5.2f} fluxo={f:6.2f}  {near[1]} {near[0]:.2f} (Δ {tt - near[0]:+.2f})")
    # folha das palavras
    rows = []
    for w in mk["palavras"]:
        ims = []
        for k, dt in enumerate((-0.10, 0.0, 0.10, 0.25, 0.50)):
            f2 = int(round((w["t_inicio"] + dt) * 30)); im = keep.get(f2, np.zeros((135, 240, 3), np.uint8)).copy()
            cv2.putText(im, f"{w['palavra'][:12]} {w['t_inicio']:.2f}{dt:+.2f}", (3, 11), cv2.FONT_HERSHEY_SIMPLEX, 0.33, (0, 255, 255), 1)
            ims.append(im)
        rows.append(np.hstack(ims))
    for p in range(0, len(rows), 16):
        cv2.imwrite(str(out / f"palavras_{p // 16 + 1}.png"), np.vstack(rows[p:p + 16]))
    print("folhas de palavras:", math.ceil(len(rows) / 16))

if __name__ == "__main__":
    main()
