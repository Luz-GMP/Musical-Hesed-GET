"""Tratamento 'gravura / xerox / halftone' das referências, com cor da paleta HESED.
Funções puras sobre arrays float32 RGB 0-255, para usar em stills e em vídeo.
"""
import math
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

FONTS = str(Path(__file__).resolve().parents[1] / "fonts")
INK = np.array([16, 22, 52], np.float32)        # azul-noturno (no lugar do preto)
PAPER = np.array([242, 234, 216], np.float32)   # papel creme
GOLD = np.array([236, 178, 76], np.float32)
RED = np.array([168, 38, 40], np.float32)

def cover(img, W=1920, H=1080):
    h, w = img.shape[:2]; s = max(W / w, H / h)
    r = cv2.resize(img, (int(w * s + .5), int(h * s + .5)), interpolation=cv2.INTER_CUBIC)
    y = (r.shape[0] - H) // 2; x = (r.shape[1] - W) // 2
    return r[y:y + H, x:x + W].astype(np.float32)

def gray(img):
    return img @ np.array([0.299, 0.587, 0.114], np.float32)

def levels(g, lo, hi, gamma=1.0):
    return np.clip((g - lo) / (hi - lo), 0, 1) ** gamma

def halftone(g, cell=7, angle=45):
    """Pontos de retícula: 1 = papel, 0 = tinta. Sombras viram pontos grandes."""
    H, W = g.shape
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    a = math.radians(angle)
    u = (xs * math.cos(a) + ys * math.sin(a)) / cell * 2 * math.pi
    v = (-xs * math.sin(a) + ys * math.cos(a)) / cell * 2 * math.pi
    pat = (np.cos(u) * np.cos(v) + 1) / 2              # 0..1
    return (g > pat * 0.9 + 0.05).astype(np.float32)

def grain(H, W, rng, amount=10, dust=0.0008):
    n = rng.normal(0, amount, (H, W)).astype(np.float32)
    d = np.zeros((H, W), np.float32)
    k = int(H * W * dust)
    d[rng.integers(0, H, k), rng.integers(0, W, k)] = rng.choice([-255, 255], k)
    d = cv2.GaussianBlur(d, (0, 0), 0.9) * 1.8
    return n + d

def scratches(H, W, rng, n=18, angle=-28, alpha=0.6):
    m = np.zeros((H, W), np.uint8)
    a = math.radians(angle)
    for _ in range(n):
        cx, cy = rng.integers(0, W), rng.integers(0, H); L = rng.integers(200, 900)
        dx, dy = int(math.cos(a) * L / 2), int(math.sin(a) * L / 2)
        cv2.line(m, (cx - dx, cy - dy), (cx + dx, cy + dy), 255, 1, cv2.LINE_AA)
    return m.astype(np.float32) / 255 * alpha

def tint(t, ink=INK, paper=PAPER):
    """t: 0 = tinta, 1 = papel."""
    return ink + (paper - ink) * t[..., None]

def engrave(img, rng, lo=30, hi=215, gamma=1.15, ht=0.55, cell=6, accent=GOLD, accent_amt=0.85):
    """Gravura duotone: tons médios em retícula, cor só nos brilhos quentes do original."""
    g = gray(img) / 255
    t = levels(g * 255, lo, hi, gamma)
    dots = halftone(t, cell=cell)
    t = t * (1 - ht) + dots * ht
    out = tint(t)
    # acento de cor: onde o original é claro e quente (sol, luz), a cor volta
    r, gch, b = img[..., 0], img[..., 1], img[..., 2]
    warm = np.clip((r - b) / 120, 0, 1) * levels(g * 255, 150, 250)
    warm = cv2.GaussianBlur(warm, (0, 0), 6)
    out = out * (1 - warm[..., None] * accent_amt) + accent * warm[..., None] * accent_amt
    return out

def xerox(img, rng, thr=0.5, soft=0.06, ink=INK, paper=PAPER):
    """Fotocópia estourada: limiar com borda suja."""
    g = gray(img) / 255
    g = cv2.GaussianBlur(g, (0, 0), 1.2) + rng.normal(0, 0.04, g.shape).astype(np.float32)
    t = np.clip((g - thr) / soft + 0.5, 0, 1)
    return tint(t, ink, paper)

def text(canvas, s, size, xy, font="UncialAntiqua-Regular.ttf", fill=(255, 255, 255), anchor="mm", shadow=True, stroke=0, stroke_fill=(0, 0, 0)):
    im = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im); f = ImageFont.truetype(f"{FONTS}/{font}", size)
    if shadow:
        sh = Image.new("L", im.size, 0); ds = ImageDraw.Draw(sh)
        ds.text((xy[0] + 6, xy[1] + 8), s, font=f, fill=200, anchor=anchor)
        sh = np.asarray(sh.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(10)), np.float32)[..., None] / 255
        arr = np.asarray(im, np.float32) * (1 - 0.55 * sh)
        im = Image.fromarray(arr.astype(np.uint8)); d = ImageDraw.Draw(im)
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)
    return np.asarray(im, np.float32)

def vignette(img, k=0.45):
    H, W = img.shape[:2]
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xs - W / 2) / W) ** 2 + ((ys - H / 2) / H) ** 2)
    return img * (1 - k * np.clip(r - 0.25, 0, 1)[..., None])
