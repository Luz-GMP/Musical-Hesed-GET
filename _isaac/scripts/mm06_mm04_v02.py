"""Ensaio 28/11 (noite): MM-06 em GRAVURA (cruz -> milagre -> menino no templo -> bebê, com 'rebobinar')
e MM-04 v02 (base única do jardim; Q02/Q03 por reenquadramento; Q04 = Q01).
Uso: python mm06_mm04_v02.py <mm06|mm04v2> <main|loop> [still 3,12]
     python mm06_mm04_v02.py mm06 lastframe <saida.png>   (último quadro limpo do bebê, sem selo)
Tudo prévia/ENSAIO. Imagens: _isaac/bases/MM06_Q0X_gravura.png e MM04_Q01_base.png (ChatGPT, 1672x941)."""
import sys, os, math
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import gen, mm13_mm04  # mm13_mm04 registra o canvas 'cover + nitidez' para chaves MM04*
from mm05_a import finish as _finish

W, H, FPS = gen.W, gen.H, gen.FPS
BASES = gen.BASES
ease = gen.ease

for q in (1, 2, 3, 4):
    gen.IMG[f"MM06_Q0{q}"] = BASES / f"MM06_Q0{q}_gravura.png"
gen.IMG["MM04B_Q01"] = BASES / "MM04_Q01_base.png"

S, M, E, PUL = gen.STARS, gen.MOTES, gen.EMBER, gen.PUL
SOFT = dict(amt=0.045, period=6.0)

# ---------------------------------------------------------------- MM-06
XF6 = 2.2
gen.PIECES["mm06"] = dict(xf=XF6, segs=[
    # 1. cruz: cai lentamente sobre o monte; o feixe pulsa de leve
    dict(key="MM06_Q01", dur=17, dust=M, pulse=dict(amt=0.05, period=6.0),
         cam=dict(z=(1.0, 1.08), dz=(0, 0.04), dx=(-0.008, 0.01), off=((0, 0), (0.02, -0.01)))),
    # 2. milagre: luz da manhã pela esquerda; câmera vai ao gesto da mão
    dict(key="MM06_Q02", dur=17, dust=M, pulse=SOFT,
         cam=dict(z=(1.0, 1.1), dz=(0, 0.05), dx=(-0.01, 0.01), off=((0, 0), (0.03, 0.0)))),
    # 3. menino no templo: aproxima do rosto, feixe de luz respira
    dict(key="MM06_Q03", dur=17, dust=M, pulse=dict(amt=0.06, period=5.0),
         cam=dict(z=(1.0, 1.09), dz=(0, 0.04), dx=(0.008, -0.008), off=((0, 0), (0.025, 0.0)))),
    # 4. bebê: aproximação mínima até pousar; é o quadro que fica durante a fala
    dict(key="MM06_Q04", dur=20, dust=E, pulse=dict(amt=0.06, period=5.0),
         cam=dict(z=(1.07, 1.0), dz=(0.03, 0), off=((0, 0.01), (0, 0)))),
], loop=dict(key="MM06_Q04", dur=20, pulse=dict(amt=0.06, period=5.0), dust=E, cam=dict(zl=1.03, zk=0.025)))

def bump(u):  # 0 nas pontas, 1 no meio
    return math.sin(math.pi * u) ** 2

def rewind(a, b, u, f):
    """Rebobinar: fusão + faixas horizontais deslocadas (fita) + riscos verticais claros + fantasma que recua + dessaturação.
    O desenho muda a cada quadro (ferve). a = quadro que sai, b = quadro que entra."""
    rng = np.random.default_rng(1000 + f)
    e = ease(u); k = bump(u)
    # ghost que recua: o quadro de saída 'afasta' (zoom out) enquanto some
    z = 1.0 + 0.10 * k
    M_ = cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 / z)
    a_g = cv2.warpAffine(a, M_, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    mix = a_g * (1 - e) + b * e
    # faixas horizontais deslocadas
    out = mix.copy(); y = 0
    amp = 70 * k
    while y < H:
        bh = int(rng.integers(6, 46))
        if rng.random() < 0.55 * k + 0.05:
            sh = int(rng.normal(0, amp))
            out[y:y + bh] = np.roll(mix[y:y + bh], sh, axis=1)
        y += bh
    # riscos verticais claros (quanto mais no meio, mais riscos)
    n = int(60 * k)
    for _ in range(n):
        x = int(rng.integers(0, W)); wd = int(rng.integers(1, 4))
        out[:, x:x + wd] = out[:, x:x + wd] * (1 - 0.5 * k) + 255 * 0.5 * k * rng.random()
    # dessaturação em direção a sépia no pico
    g = out.mean(axis=2, keepdims=True) * np.array([1.05, 0.95, 0.78], np.float32)
    out = out * (1 - 0.40 * k) + g * (0.40 * k)
    # tremor vertical curto
    if k > 0.2:
        out = np.roll(out, int(rng.normal(0, 5 * k)), axis=0)
    return out

def frames_mm06():
    P = gen.PIECES["mm06"]; segs, xf = P["segs"], P["xf"]
    rng = np.random.default_rng(5)
    starts, t = [], 0.0
    for i, sg in enumerate(segs):
        starts.append(t); t += sg["dur"] - (xf if i < len(segs) - 1 else 0)
    at = lambda tt, i: gen.scene_frame(segs[i], max(tt - starts[i], 0), min(max((tt - starts[i]) / segs[i]["dur"], 0), 1))
    for f in range(int(t * FPS)):
        tt = f / FPS
        i = max(k for k in range(len(segs)) if starts[k] <= tt)
        if i > 0 and tt < starts[i] + xf:
            fr = rewind(at(tt, i - 1), at(tt, i), (tt - starts[i]) / xf, f)
        else:
            fr = at(tt, i)
        yield _finish(fr, rng, f, W, H), f

# ---------------------------------------------------------------- MM-04 v02
# Uma única base (MM04B_Q01). Q02/Q03 = reenquadramentos (zoom + deslocamento) da mesma imagem; Q04 = Q01.
gen.PIECES["mm04v2"] = dict(xf=3.0, segs=[
    dict(key="MM04B_Q01", dur=16, dust=M, pulse=SOFT, cam=dict(z=(1.0, 1.05), dz=(0, 0.04), dx=(-0.008, 0.008))),                          # Q01 plano aberto
    dict(key="MM04B_Q01", dur=16, dust=M, pulse=SOFT, cam=dict(z=(1.26, 1.32), dx=(0.01, -0.01), dz=(0.02, 0.04), off=((0.09, 0.03), (0.075, 0.025)))),  # Q02 mais perto, árvore
    dict(key="MM04B_Q01", dur=16, dust=M, pulse=SOFT, cam=dict(z=(1.3, 1.24), dx=(-0.008, 0.008), dz=(0.03, 0.0), off=((-0.08, 0.0), (-0.06, 0.01)))),  # Q03 rio/colinas
    dict(key="MM04B_Q01", dur=16, dust=M, pulse=SOFT, cam=dict(z=(1.1, 1.0), dx=(0.008, -0.008), dz=(0.03, 0))),                           # Q04 volta ao Q01
], loop=dict(key="MM04B_Q01", dur=20, pulse=dict(amt=0.045, period=5.0), dust=M, cam=dict(zl=1.04, zk=0.03)))

# ---------------------------------------------------------------- execução
def out_frames(piece, mode):
    if piece == "mm06" and mode == "main":
        yield from frames_mm06()
    else:
        yield from gen.frames(piece, mode)

if __name__ == "__main__":
    piece, mode = sys.argv[1], sys.argv[2]
    if mode == "lastframe":
        # último quadro limpo do bebê: sem grão nem selo; resolução 1920x1080
        seg = gen.PIECES["mm06"]["segs"][-1]
        fr = gen.scene_frame(seg, seg["dur"], 1.0)
        cv2.imwrite(sys.argv[3], cv2.cvtColor(np.clip(fr, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    elif len(sys.argv) > 3 and sys.argv[3] == "still":
        want = {int(round(float(x) * FPS)) for x in sys.argv[4].split(",")}
        out = gen.WORK / "stills"; out.mkdir(exist_ok=True)
        for fr, f in out_frames(piece, mode):
            if f in want:
                cv2.imwrite(str(out / f"{piece}_{mode}_{f / FPS:06.2f}.jpg"),
                            cv2.cvtColor(np.clip(fr, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
            if f >= max(want): break
    else:
        o = sys.stdout.buffer
        for fr, _ in out_frames(piece, mode):
            o.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
