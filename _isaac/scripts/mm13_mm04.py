"""Ensaio MM-13 (Ó Noite Santa) e MM-04 (Jardim): parallax por profundidade + poeira/estrelas + pulso de luz.
Imagens realistas aprovadas, sem gravura, sem riscos. Uso: python mm13_mm04.py <mm13|mm04> <main|loop> [still 3,12]"""
import sys, os
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import gen

ST, BASES = gen.ST, gen.BASES
for k in ("Q01", "Q02", "Q03", "Q04", "Q09", "Q10"):
    gen.IMG[f"MM13_{k}"] = ST / "MM-13" / f"MM13-{k}.JPG"
for k in ("Q01", "Q02", "Q03", "Q04"):
    gen.IMG[f"MM04_{k}"] = BASES / f"MM04_{k}_crop.png"

_canvas = gen.canvas
def canvas(key):
    if not key.startswith("MM04"): return _canvas(key)
    im = cv2.cvtColor(cv2.imread(str(gen.IMG[key])), cv2.COLOR_BGR2RGB).astype(np.float32)
    h, w = im.shape[:2]; s = max(gen.NW / w, gen.NH / h)               # cobre o quadro (corta as laterais)
    r = np.clip(cv2.resize(im, (int(w * s + .5), int(h * s + .5)), interpolation=cv2.INTER_CUBIC), 0, 255)
    bl = cv2.GaussianBlur(r, (0, 0), 1.6); r = np.clip(r + 0.6 * (r - bl), 0, 255)   # recupera um pouco de nitidez
    x0 = (r.shape[1] - gen.NW) // 2; y0 = (r.shape[0] - gen.NH) // 2
    return r[y0:y0 + gen.NH, x0:x0 + gen.NW], s, -x0, -y0
gen.canvas = canvas

def finish(fr, rng, f, W, H, **kw):
    g = rng.normal(0, 3.0, (H, W, 1)).astype(np.float32)               # só grão leve
    return fr + cv2.GaussianBlur(g, (0, 0), 0.7).reshape(H, W, 1)
gen.finish = finish

S, M, E, PUL = gen.STARS, gen.MOTES, gen.EMBER, gen.PUL
gen.PIECES["mm13"] = dict(xf=1.5, segs=[
    dict(key="MM13_Q01", dur=14, dust=S, cam=dict(z=(1.0, 1.07), dz=(0, 0.04))),                                   # campo, noite
    dict(key="MM13_Q02", dur=12, dust=S, pulse=PUL, cam=dict(z=(1.0, 1.1), dz=(0, 0.05), off=((0, 0), (0, -0.03)))),  # a estrela
    dict(key="MM13_Q03", dur=16, dust=E, cam=dict(z=(1.0, 1.06), dx=(-0.012, 0.012), dz=(0, 0.03))),               # pastores à fogueira
    dict(key="MM13_Q04", dur=14, dust=E, pulse=PUL, cam=dict(z=(1.0, 1.06), dz=(0, 0.04), off=((0, 0), (0.01, 0)))),  # olhar para a estrela
    dict(key="MM13_Q09", dur=14, dust=S, cam=dict(z=(1.0, 1.05), dx=(-0.01, 0.014), dz=(0, 0.03))),                # a caminho
    dict(key="MM13_Q10", dur=16, dust=S, pulse=PUL, cam=dict(z=(1.06, 1.0), dz=(0.03, 0), off=((0, 0.03), (0, -0.02)))),  # céu sobre Belém (fica na estrela)
], loop=dict(key="MM13_Q10", dur=20, pulse=PUL, dust=S, cam=dict(zl=1.04, zk=0.03)))
gen.PIECES["mm04"] = dict(xf=3.0, segs=[
    dict(key="MM04_Q01", dur=16, dust=M, pulse=dict(amt=0.04, period=6.0), cam=dict(z=(1.0, 1.06), dz=(0, 0.04), dx=(-0.008, 0.008))),
    dict(key="MM04_Q02", dur=16, dust=M, pulse=dict(amt=0.04, period=6.0), cam=dict(z=(1.05, 1.0), dx=(0.01, -0.01), dz=(0.03, 0))),
    dict(key="MM04_Q03", dur=16, dust=M, pulse=dict(amt=0.04, period=6.0), cam=dict(z=(1.0, 1.06), dz=(0, 0.04), off=((0, 0), (0.01, 0)))),
    dict(key="MM04_Q04", dur=16, dust=M, pulse=dict(amt=0.04, period=6.0), cam=dict(z=(1.05, 1.0), dx=(-0.008, 0.008), dz=(0.03, 0))),
    dict(key="MM04_Q01", dur=16, dust=M, pulse=dict(amt=0.04, period=6.0), cam=dict(z=(1.0, 1.04), dz=(0, 0.03))),
], loop=dict(key="MM04_Q01", dur=20, pulse=dict(amt=0.04, period=5.0), dust=M, cam=dict(zl=1.04, zk=0.03)))

if __name__ == "__main__":
    piece, mode = sys.argv[1], sys.argv[2]
    if len(sys.argv) > 3 and sys.argv[3] == "still":
        want = {int(round(float(x) * gen.FPS)) for x in sys.argv[4].split(",")}
        out = gen.WORK / "stills"; out.mkdir(exist_ok=True)
        for fr, f in gen.frames(piece, mode):
            if f in want:
                cv2.imwrite(str(out / f"{piece}_{mode}_{f / gen.FPS:06.2f}.jpg"), cv2.cvtColor(np.clip(fr, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
            if f >= max(want): break
    else:
        o = sys.stdout.buffer
        for fr, _ in gen.frames(piece, mode):
            o.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
