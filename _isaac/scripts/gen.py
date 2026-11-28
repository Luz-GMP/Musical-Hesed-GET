"""Gerador de ensaio (Isaac): MM-09, MM-10 e cozinha com vida. Gravura (look.engrave) + parallax por
profundidade + piscadas + poeira + pulso de luz + grão que ferve.
Uso:  python gen.py <peça> <main|loop>                 -> RGB cru no stdout (ver gen.sh)
      python gen.py <peça> <main|loop> still 3,12,20   -> PNGs de conferência em _isaac/work/stills
Peças: mm09, mm10, cozinha (só loop)."""
import sys, os, math
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import look, montage, fx
from parallax import render
from depth import depth_map
from mm05_a import page_turn, finish

ROOT = montage.ROOT; WORK = ROOT / "_isaac" / "work"; (WORK / "depth").mkdir(parents=True, exist_ok=True)
W, H, FPS, M = 1920, 1080, 30, 1.12
NW, NH = int(W * M), int(H * M)
ease = lambda u: (lambda v: v * v * (3 - 2 * v))(min(max(u, 0.0), 1.0))
lerp = lambda a, b, u: a + (b - a) * u
BASES = ROOT / "_isaac" / "bases"; ST = ROOT / "storyboards"

# ---------- imagens ----------
GR = ST / "_gravura-ensaio"                      # gravuras geradas pelo Codex (1672×941), já no estilo final
IMG = {f"MM09_Q0{i}": GR / "MM-09" / f"MM09-Q0{i}-gravura.png" for i in range(1, 5)}
IMG.update({f"MM10_Q{i:02d}": GR / "MM-10" / f"MM10-Q{i:02d}-gravura.png" for i in (1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12)})
# olhos em coordenadas da imagem de origem: (cx, cy, rx, ry, [instantes de piscada em s])
EYES = {
    "MM09_Q03": [(455, 287, 18, 8, [2.0, 9.4]), (835, 299, 20, 9, [3.1, 11.0]), (893, 297, 20, 9, [3.1, 11.0]),
                 (1165, 240, 20, 9, [5.2, 13.0]), (1237, 232, 20, 9, [5.2, 13.0])],
    "MM09_Q04": [(245, 295, 28, 11, [2.4, 7.8]), (365, 272, 28, 11, [2.4, 7.8]),
                 (1325, 335, 28, 11, [4.6, 10.2]), (1445, 298, 28, 11, [4.6, 10.2])],
}
_cache = {}

def canvas(key):
    """Tela NW×NH. Panorâmicas (>1,9:1) entram inteiras com extensão desfocada em cima/embaixo."""
    im = cv2.cvtColor(cv2.imread(str(IMG[key])), cv2.COLOR_BGR2RGB).astype(np.float32)
    h, w = im.shape[:2]
    if w / h > 1.9:
        fx_ = NW / w; ph = int(round(h * fx_)); oy = (NH - ph) // 2
        pano = np.clip(cv2.resize(im, (NW, ph), interpolation=cv2.INTER_CUBIC), 0, 255)
        s = NH / h; bw = int(w * s)
        bg = np.clip(cv2.resize(im, (bw, NH), interpolation=cv2.INTER_CUBIC), 0, 255)
        x0 = (bw - NW) // 2; bg = cv2.GaussianBlur(bg[:, x0:x0 + NW], (0, 0), 40) * 0.8
        out = bg.copy(); out[oy:oy + ph] = pano
        m = np.zeros((NH,), np.float32); m[oy:oy + ph] = 1; m = cv2.GaussianBlur(m[:, None], (0, 0), 14)[:, 0]
        out = bg * (1 - m[:, None, None]) + out * m[:, None, None]
        return out, fx_, 0, oy
    s = max(NW / w, NH / h)
    r = np.clip(cv2.resize(im, (int(w * s + .5), int(h * s + .5)), interpolation=cv2.INTER_CUBIC), 0, 255)
    x0 = (r.shape[1] - NW) // 2; y0 = (r.shape[0] - NH) // 2
    return r[y0:y0 + NH, x0:x0 + NW], s, -x0, -y0

def scene(key, look_on=False):
    if key in _cache: return _cache[key]
    cv, s, ox, oy = canvas(key)
    dp = WORK / "depth" / f"{key}.png"
    if not dp.exists():
        tmp = WORK / "depth" / f"{key}_in.png"
        cv2.imwrite(str(tmp), cv2.cvtColor(cv.astype(np.uint8), cv2.COLOR_RGB2BGR))
        cv2.imwrite(str(dp), (depth_map(str(tmp)) * 255).astype(np.uint8))
    d = cv2.imread(str(dp), 0).astype(np.float32) / 255
    d = np.clip(cv2.GaussianBlur(cv2.resize(d, (NW, NH), interpolation=cv2.INTER_CUBIC), (0, 0), 3), 0, 1)
    base = cv
    if look_on:
        rng = np.random.default_rng(3)
        base = np.clip(look.engrave(cv, rng, cell=5), 0, 255).astype(np.float32)
    eyes = [(cx * s + ox, cy * s + oy, rx * s, ry * s, t) for (cx, cy, rx, ry, t) in EYES.get(key, [])]
    _cache[key] = dict(base=base, d=d, eyes=eyes)
    return _cache[key]

# ---------- câmera e quadro ----------
def cam_of(c, u):
    e = ease(u)
    g = lambda k, dflt: (lambda a: (lerp(a[0], a[1], e) if isinstance(a, (tuple, list)) else a))(c.get(k, dflt))
    off = c.get("off", ((0, 0), (0, 0)))
    return (g("dx", 0), g("dy", 0), g("dz", 0)), g("z", 1.0), (lerp(off[0][0], off[1][0], e), lerp(off[0][1], off[1][1], e))

def scene_frame(seg, t, u, loop_T=None):
    key, dur, c = seg["key"], seg["dur"], seg["cam"]
    S = scene(key, seg.get("look", False))
    base = fx.apply_blinks(S["base"], t, S["eyes"])
    if loop_T:                                    # câmera periódica: respira e balança, fecha em T
        ph = 2 * math.pi * t / loop_T; k = (1 - math.cos(ph)) / 2
        cam = (c.get("lx", 0.004) * math.sin(ph), c.get("ly", 0.003) * math.sin(ph), 0.02 * k)
        z, off = c.get("zl", 1.05) + c.get("zk", 0.03) * k, (0.004 * math.sin(ph), 0.003 * math.sin(2 * ph))
    else:
        cam, z, off = cam_of(c, u)
    fr = render(base, S["d"], cam, W, H, zoom=z, off=off)
    if seg.get("pulse"): fr = fx.pulse(fr, t, **seg["pulse"])
    if seg.get("dust"): fr = _dust(key, seg, loop_T).add(fr, t)
    return fr

_dcache = {}
def _dust(key, seg, T):
    k = (key, T)
    if k not in _dcache: _dcache[k] = fx.Dust(W, H, T=T, **seg["dust"])
    return _dcache[k]

# ---------- peças ----------
STARS = dict(n=180, size=(1.0, 2.4), speed=6.0, alpha=0.9, color=(255, 246, 214), sway=6.0, tw=0.35)
MOTES = dict(n=90, size=(1.2, 3.0), speed=16.0, alpha=0.5, color=(255, 230, 170), sway=22.0, tw=0.2)
EMBER = dict(n=70, size=(1.2, 3.2), speed=34.0, alpha=0.7, color=(255, 190, 90), sway=30.0, tw=0.3)
PUL = dict(amt=0.07, period=5.0)

PIECES = {
    # MM-09 · Profetas (Cena 5). Cozinha realista -> "vira a página" -> 4 composições em gravura.
    "mm09": dict(xf=3.0, segs=[
        dict(key="K", dur=4.0),
        dict(key="MM09_Q01", dur=16, dust=MOTES, cam=dict(z=(1.0, 1.08), dx=(-0.01, 0.012), dz=(0, 0.05), off=((0, 0), (0.03, 0.0)))),
        dict(key="MM09_Q02", dur=16, dust=MOTES, cam=dict(z=(1.07, 1.0), dx=(0.012, -0.012), dz=(0.03, 0), off=((-0.03, 0), (0, 0)))),
        dict(key="MM09_Q03", dur=16, dust=MOTES, pulse=dict(amt=0.05, period=5.0), cam=dict(z=(1.0, 1.06), dx=(-0.006, 0.006), dz=(0, 0.04), off=((0, 0), (0.01, -0.01)))),
        dict(key="MM09_Q04", dur=14, dust=MOTES, cam=dict(z=(1.0, 1.05), dx=(0.005, -0.005), dz=(0, 0.03))),
    ], loop=dict(key="MM09_Q04", dur=20, dust=MOTES, cam=dict(zl=1.04, zk=0.03))),
    # MM-10 · Universo -> Terra -> vida, sob João 1. Abre no último quadro dos profetas.
    "mm10": dict(xf=1.5, segs=[
        dict(key="MM09_Q04", dur=2.5, cam=dict(z=(1.05, 1.07))),
        dict(key="MM10_Q01", dur=5, dust=STARS, cam=dict(z=(1.0, 1.06), dz=(0, 0.04))),
        dict(key="MM10_Q02", dur=5, pulse=PUL, dust=STARS, cam=dict(z=(1.0, 1.1), dz=(0, 0.06))),
        dict(key="MM10_Q03", dur=5, pulse=PUL, dust=MOTES, cam=dict(z=(1.08, 1.0), dx=(-0.012, 0.012), dz=(0.03, 0))),
        dict(key="MM10_Q04", dur=5, dust=STARS, cam=dict(z=(1.0, 1.08), dz=(0, 0.05))),
        dict(key="MM10_Q05", dur=5, dust=STARS, cam=dict(z=(1.0, 1.07), dx=(-0.015, 0.015), dz=(0, 0.05))),
        dict(key="MM10_Q06", dur=5, pulse=PUL, cam=dict(z=(1.0, 1.08), dz=(0, 0.06), off=((0, 0), (0, -0.02)))),
        dict(key="MM10_Q07", dur=5, dust=MOTES, cam=dict(z=(1.0, 1.06), dx=(-0.018, 0.018), dz=(0, 0.04))),
        dict(key="MM10_Q08", dur=5, dust=MOTES, cam=dict(z=(1.06, 1.0), dx=(0.015, -0.015), dz=(0.03, 0))),
        dict(key="MM10_Q10", dur=5, pulse=PUL, dust=MOTES, cam=dict(z=(1.0, 1.06), dz=(0, 0.05))),
        dict(key="MM10_Q11", dur=5, pulse=dict(amt=0.09, period=5.0), dust=MOTES, cam=dict(z=(1.0, 1.08), dz=(0, 0.05))),
        dict(key="MM10_Q12", dur=6, pulse=dict(amt=0.1, period=3.0), dust=STARS, cam=dict(z=(1.0, 1.07), dz=(0, 0.05), off=((0, 0), (0, -0.04)))),
    ], loop=dict(key="MM10_Q12", dur=20, pulse=dict(amt=0.1, period=5.0), dust=STARS, cam=dict(zl=1.05, zk=0.025))),
}

def kitchen_loop(T=30):
    """Cozinha noturna com vida: luz da lâmpada que oscila, brilho da janela, poeira quente. Realista."""
    mo = dict(MOTES, n=60, alpha=0.35)
    dust = fx.Dust(W, H, T=T, **mo)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    for f in range(int(T * FPS)):
        t = f / FPS; ph = 2 * math.pi * t / T; k = (1 - math.cos(ph)) / 2
        z = 1.0 + 0.025 * k
        fr = montage.view("COZINHA", z)
        lx, ly = 960 + (1504 - 960) * z, 540 + (280 - 540) * z
        fl = 0.5 + 0.25 * math.sin(2 * math.pi * 7 * t / T) + 0.15 * math.sin(2 * math.pi * 13 * t / T + 1) + 0.1 * math.sin(2 * math.pi * 29 * t / T + 2)
        glow = np.exp(-(((xs - lx) ** 2 + (ys - ly) ** 2) / (2 * 190 ** 2)))[..., None]
        fr = fr + glow * np.array([255, 196, 120], np.float32) * (0.10 + 0.07 * fl)
        wx0, wx1, wy0, wy1 = [int(v) for v in (960 + (1480 - 960) * z, 960 + (1640 - 960) * z, 540 + (350 - 540) * z, 540 + (510 - 540) * z)]
        fr[wy0:wy1, wx0:wx1] *= np.array([0.96, 0.98, 1.0 + 0.06 * (0.5 + 0.5 * math.sin(2 * math.pi * 3 * t / T))], np.float32)
        yield dust.add(fr, t)

# ---------- montagem ----------
def kitchen(u):
    fr = montage.view("COZINHA", 1.0 + 0.04 * u)
    return fr

def frames(piece, mode):
    if piece == "cozinha":
        yield from ((fr, f) for f, fr in enumerate(kitchen_loop())); return
    P = PIECES[piece]; rng = np.random.default_rng(5)
    nzr = np.random.default_rng(5)
    nz = cv2.GaussianBlur(nzr.random((H // 8, W // 8)).astype(np.float32), (0, 0), 3)
    nz = cv2.resize((nz - nz.min()) / (nz.max() - nz.min()), (W, H), interpolation=cv2.INTER_CUBIC)
    if mode == "loop":
        seg = P["loop"]; T = seg["dur"]
        for f in range(int(T * FPS)):
            yield finish(scene_frame(seg, f / FPS, 0, loop_T=T), rng, f, W, H), f
        return
    segs, xf = P["segs"], P["xf"]
    starts, t = [], 0.0
    for i, sg in enumerate(segs):
        starts.append(t); t += sg["dur"] - (xf if i < len(segs) - 1 else 0)
    def at(tt, i):
        sg = segs[i]; lt = tt - starts[i]
        if sg["key"] == "K": return kitchen(min(max(lt / sg["dur"], 0), 1))
        return scene_frame(sg, max(lt, 0), min(max(lt / sg["dur"], 0), 1))
    for f in range(int(t * FPS)):
        tt = f / FPS
        i = max(k for k in range(len(segs)) if starts[k] <= tt)
        if i > 0 and tt < starts[i] + xf:
            u = (tt - starts[i]) / xf
            a, b = at(tt, i - 1), at(tt, i)
            fr = page_turn(a, b, u, nz) if segs[i - 1]["key"] == "K" else a * (1 - ease(u)) + b * ease(u)
        else:
            fr = at(tt, i)
        yield finish(fr, rng, f, W, H), f

if __name__ == "__main__":
    piece, mode = sys.argv[1], sys.argv[2]
    if len(sys.argv) > 3 and sys.argv[3] == "still":
        want = {int(round(float(x) * FPS)) for x in sys.argv[4].split(",")}
        out = WORK / "stills"; out.mkdir(exist_ok=True)
        for fr, f in frames(piece, mode):
            if f in want:
                cv2.imwrite(str(out / f"{piece}_{mode}_{f / FPS:06.2f}.jpg"), cv2.cvtColor(np.clip(fr, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
            if f >= max(want): break
    else:
        o = sys.stdout.buffer
        for fr, _ in frames(piece, mode):
            o.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
