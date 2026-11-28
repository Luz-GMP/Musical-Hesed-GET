"""Efeitos de ensaio compartilhados: piscada de olhos, poeira/estrelas, pulso de luz.
Tudo funciona em coordenadas da imagem-base (antes do parallax) ou da tela, conforme indicado."""
import math
import numpy as np, cv2

def _closed(t, t0):
    """0 = aberto, 1 = fechado. Piscada de ~0,3 s: fecha em 0,08, segura 0,06, abre em 0,15."""
    d = t - t0
    if d < 0 or d > 0.29: return 0.0
    if d < 0.08: return d / 0.08
    if d < 0.14: return 1.0
    return 1.0 - (d - 0.14) / 0.15

def closing(t, times):
    return max((_closed(t, x) for x in times), default=0.0)

def blink(base, cx, cy, rx, ry, c):
    """Fecha o olho (cx, cy, rx, ry) em fração c: remendo de pele da região acima + linha de cílios.
    Trabalha direto em `base` (float32 RGB), que deve ser uma cópia."""
    if c < 0.03: return base
    H, W = base.shape[:2]
    pad = int(max(rx, ry) * 1.6) + 4
    x0, x1 = int(cx - rx * 1.5), int(cx + rx * 1.5)
    y0, y1 = int(cy - ry * 1.7), int(cy + ry * 1.7)
    if x0 < 0 or y0 - int(ry * 2) < 0 or x1 >= W or y1 >= H: return base
    hh, ww = y1 - y0, x1 - x0
    src = cv2.GaussianBlur(base[y0 - int(ry * 1.9):y0 - int(ry * 1.9) + hh, x0:x1], (0, 0), max(0.6, ry * 0.12))
    top = cy - ry * 1.15; edge = top + c * ry * 2.3           # a pálpebra desce da borda de cima
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    inside = ((xx - cx) / (rx * 1.18)) ** 2 + ((yy - cy) / (ry * 1.3)) ** 2 <= 1.0
    a = (inside & (yy <= edge)).astype(np.float32)
    a = cv2.GaussianBlur(a, (0, 0), max(0.8, ry * 0.18))
    lash = np.exp(-((yy - edge) / max(1.0, ry * 0.16)) ** 2) * inside * (0.55 * c)
    lash = cv2.GaussianBlur(lash.astype(np.float32), (0, 0), 0.7)
    reg = base[y0:y1, x0:x1]
    reg = reg * (1 - a[..., None]) + src * a[..., None]
    reg = reg * (1 - lash[..., None]) + np.array([20, 16, 22], np.float32) * lash[..., None]
    base[y0:y1, x0:x1] = reg
    return base

def apply_blinks(base, t, eyes):
    """eyes: lista de (cx, cy, rx, ry, [instantes]). Copia a base só quando há piscada em curso."""
    out = None
    for (cx, cy, rx, ry, times) in eyes:
        c = closing(t, times)
        if c >= 0.03:
            if out is None: out = base.copy()
            blink(out, cx, cy, rx, ry, c)
    return base if out is None else out

class Dust:
    """Pontos que sobem devagar e cintilam (poeira, estrelas, brasas). Em loop (T), o ciclo fecha em T."""
    def __init__(self, W, H, n=140, size=(1.0, 2.6), speed=22.0, alpha=0.55, color=(255, 236, 190),
                 sway=18.0, tw=0.25, seed=7, T=None, down=False):
        r = np.random.default_rng(seed)
        self.W, self.H, self.n, self.color, self.alpha, self.sway, self.T = W, H, n, np.array(color, np.float32), alpha, sway, T
        self.x0 = r.uniform(0, W, n); self.y0 = r.uniform(0, H, n)
        self.rad = r.uniform(size[0], size[1], n); self.ph = r.uniform(0, 1, n)
        self.v = speed * (r.uniform(0.5, 1.5, n)) * (-1 if down else 1)
        self.f = tw * r.uniform(0.6, 1.4, n)
        if T:                                              # velocidades e frequências que dão voltas inteiras
            self.v = np.sign(self.v) * np.maximum(1, np.round(np.abs(self.v) * T / H)) * H / T
            self.f = np.maximum(1, np.round(self.f * T)) / T
    def add(self, fr, t):
        ov = np.zeros((self.H, self.W), np.float32)
        y = (self.y0 - self.v * t) % self.H
        x = (self.x0 + self.sway * np.sin(2 * math.pi * (self.f * t + self.ph))) % self.W
        a = self.alpha * (0.5 + 0.5 * np.sin(2 * math.pi * (self.f * 2 * t + self.ph * 3)))
        for i in range(self.n):
            cv2.circle(ov, (int(x[i]), int(y[i])), max(1, int(round(self.rad[i]))), float(a[i]), -1, cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 1.1)
        return fr + ov[..., None] * self.color

def pulse(fr, t, amt=0.05, period=5.0, phase=0.0):
    """Respiração da luz: realça só os tons claros, sem mexer nas sombras."""
    k = 0.5 + 0.5 * math.sin(2 * math.pi * t / period + phase)
    lum = (fr @ np.array([0.299, 0.587, 0.114], np.float32)) / 255
    return fr * (1 + amt * (k - 0.5) * 2 * (lum[..., None] ** 2))
