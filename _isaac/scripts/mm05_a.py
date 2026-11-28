"""MM-05 · Queda · versão A (código local). Gravura colorida + parallax 2.5D por profundidade.
Uso: python mm05_a.py main|loop <W> <saida_raw>   (RGB cru no stdout; ver mm05_a.sh)"""
import sys, math, os
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
from parallax import prep, render
import montage
from depth import depth_map
import fx

ROOT = montage.ROOT
B = ROOT / "_isaac" / "bases"; D = ROOT / "_isaac" / "out" / "depth"
FPS = 30
IMGS = {"Q01": "MM05_Q01_gravura", "Q02": "MM05_Q02_gravura", "Q03": "MM05_Q03_gravura",
        "Q04": "MM05_Q04ou05_gravura", "Q05": "MM05_Q05_gravura", "Q06": "MM05_Q06_gravura"}
ease = lambda u: (lambda v: v * v * (3 - 2 * v))(min(max(u, 0.0), 1.0))
lerp = lambda a, b, u: a + (b - a) * u

def load(W, H):
    out = {}
    for q, n in IMGS.items():
        dp = D / f"{n}_depth.png"
        if not dp.exists():
            cv2.imwrite(str(dp), (depth_map(str(B / f"{n}.png")) * 255).astype(np.uint8))
        out[q] = prep(str(B / f"{n}.png"), str(dp), W, H)
    return out

# câmera por quadro: u (0..1) -> (cam=(dx,dy,dz), zoom, off=(ox,oy))
def cam_Q01(u): e = ease(u); return (lerp(-0.012, 0.014, e), 0, lerp(0, 0.07, e)), 1.0, (0, 0)
def cam_Q02(u): e = ease(u); return (lerp(-0.03, 0.03, e), 0, 0), 1.05, (0, 0)
def cam_Q03(u): e = ease(u); return (lerp(0.0, -0.012, e), 0, 0.02), lerp(1.0, 1.35, e), (lerp(0, -0.12, e), lerp(0, -0.09, e))
def cam_Q04(u): e = ease(u); return (lerp(0.012, -0.012, e), 0, 0), lerp(1.25, 1.0, e), (0, lerp(0.05, -0.06, e))
def cam_Q05(u): e = ease(u); return (lerp(-0.008, 0.008, e), 0, lerp(0, 0.05, e)), lerp(1.0, 1.1, e), (0, 0)
# olhos (coords da imagem 1670×942): (cx, cy, rx, ry, [instantes de piscada, s]); piscam juntos por pessoa
EYES = {
    "Q05": [(627, 245, 22, 11, [1.9, 4.4]), (1027, 310, 22, 11, [2.9, 5.1])],
    "Q06": [(500, 351, 34, 17, [1.3, 4.9, 8.0, 12.4, 12.62, 16.1, 18.9]), (571, 372, 16, 12, [1.3, 4.9, 8.0, 12.4, 12.62, 16.1, 18.9]),
            (886, 474, 32, 16, [2.4, 6.2, 10.1, 14.0, 17.3]), (957, 471, 30, 15, [2.4, 6.2, 10.1, 14.0, 17.3])],
}
def blinked(imgs, q, t):
    im, d = imgs[q]
    sc = im.shape[1] / 1670.0
    eyes = [(cx * sc, cy * sc, rx * sc, ry * sc, ts) for (cx, cy, rx, ry, ts) in EYES.get(q, [])]
    return fx.apply_blinks(im, t, eyes), d

def cam_Q06(u):
    e = ease(u); w = math.sin(2 * math.pi * u)
    return (0.004 * w, 0.003 * w, lerp(0, 0.03, e)), lerp(1.0, 1.12, e), (0.004 * w, 0.003 * math.sin(2 * math.pi * 2 * u))

SEGS = [("K", 3.5), ("Q01", 6), ("Q02", 6), ("Q03", 6.5), ("Q04", 6), ("Q05", 5.5), ("Q06", 6)]
CAMS = {"Q01": cam_Q01, "Q02": cam_Q02, "Q03": cam_Q03, "Q04": cam_Q04, "Q05": cam_Q05, "Q06": cam_Q06}
XF = 2.0
IMPACT_U = 0.52                                   # mordida: dentro do Q03

def kitchen(u, W, H):
    fr = montage.view("COZINHA", 1.0 + 0.04 * u)
    return cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA) if W != 1920 else fr

def page_turn(a, b, u, rng_noise):
    """cozinha (a) -> gravura (b): a página vira da esquerda p/ a direita, borda de tinta irregular."""
    H, W = rng_noise.shape
    xn = np.linspace(0, 1, W, dtype=np.float32)[None, :].repeat(H, 0)
    v = xn * 0.72 + rng_noise * 0.28                  # 0..1: onde a frente chega primeiro
    p = ease(u) * 1.12 - 0.06
    m = p - v                                          # >0 já virou
    w = np.clip(m * 40 + 0.5, 0, 1)[..., None]
    band = np.clip(1 - np.abs(m) * 28, 0, 1)[..., None]
    ink = np.array([16, 22, 50], np.float32); paper = np.array([240, 228, 192], np.float32)
    fr = a * (1 - w) + b * w
    return fr * (1 - band * 0.85) + np.where(m[..., None] > 0, ink, paper) * band * 0.85

def finish(fr, rng, f, W, H, impact=False, shake=0.0):
    """grão que ferve + riscos finos + vinheta leve; impact = quadro em negativo."""
    if shake > 0:
        M = np.float32([[1, 0, rng.normal(0, 7 * shake)], [0, 1, rng.normal(0, 5 * shake)]])
        fr = cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    if impact:
        fr = 255 - fr
    g = rng.normal(0, 5.5, (H, W, 1)).astype(np.float32)
    fr = fr + cv2.GaussianBlur(g, (0, 0), 0.7).reshape(H, W, 1) * 1.3
    for _ in range(int(rng.integers(0, 3))):       # riscos verticais finos, aleatórios por quadro
        x = int(rng.integers(0, W)); fr[:, x:x + 1] *= float(rng.uniform(0.82, 0.93))
    return fr

def frames(mode, W, H):
    imgs = load(W, H)
    rng = np.random.default_rng(5)
    nz = cv2.GaussianBlur(rng.random((H // 8, W // 8)).astype(np.float32), (0, 0), 3)
    nz = cv2.resize((nz - nz.min()) / (nz.max() - nz.min()), (W, H), interpolation=cv2.INTER_CUBIC)
    if mode == "loop":
        n = 20 * FPS
        for f in range(n):
            ph = f / n; k = (1 - math.cos(2 * math.pi * ph)) / 2
            dx = 0.004 * math.sin(2 * math.pi * ph); dy = 0.003 * math.sin(2 * math.pi * ph)
            cam, z, off = ((0.004 * 0 + dx, dy, 0.03), 1.12 + 0.025 * k, (dx, 0.003 * math.sin(4 * math.pi * ph)))
            fr = render(*blinked(imgs, "Q06", f / FPS), cam, W, H, zoom=z, off=off) * (1 - 0.05 * k)
            yield finish(fr, rng, f, W, H)
        return
    starts, t = [], 0.0
    for i, (_, d) in enumerate(SEGS):
        starts.append(t); t += d - (XF if i < len(SEGS) - 1 else 0)
    def at(tt, i):
        q, d = SEGS[i]; u = (tt - starts[i]) / d
        if q == "K": return kitchen(min(max(u, 0), 1), W, H)
        cam, z, off = CAMS[q](min(max(u, 0), 1))
        return render(*blinked(imgs, q, max(tt - starts[i], 0.0)), cam, W, H, zoom=z, off=off)
    bite_t = starts[3] + IMPACT_U * SEGS[3][1]
    for f in range(int(t * FPS)):
        tt = f / FPS
        i = max(k for k in range(len(SEGS)) if starts[k] <= tt)
        if i > 0 and tt < starts[i] + XF:
            u = (tt - starts[i]) / XF
            a, b = at(tt, i - 1), at(tt, i)
            fr = page_turn(a, b, u, nz) if i == 1 else a * (1 - ease(u)) + b * ease(u)
        else:
            fr = at(tt, i)
        dtb = tt - bite_t
        impact = 0 <= dtb * FPS < 2
        shake = max(0.0, 1 - abs(dtb) / 0.4) if abs(dtb) < 0.4 else 0.0
        yield finish(fr, rng, f, W, H, impact=impact, shake=shake)

if __name__ == "__main__":
    mode, W = sys.argv[1], int(sys.argv[2]); H = W * 9 // 16
    for fr in frames(mode, W, H):
        sys.stdout.buffer.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
