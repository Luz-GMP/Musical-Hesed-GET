"""Puppet por malha (pinos) sobre uma imagem única: teste com MM10-Q10.
Pinos fixos seguram o resto da cena; pinos móveis seguem movimentos periódicos
(loop sem emenda). O deslocamento entre pinos é interpolado por thin-plate spline
e aplicado com cv2.remap.
Uso: python3 puppet.py <imagem> <segundos>  -> RGB 1920x1080@30 no stdout
"""
import sys, math
import numpy as np, cv2
from scipy.interpolate import RBFInterpolator

img = cv2.cvtColor(cv2.imread(sys.argv[1]), cv2.COLOR_BGR2RGB).astype(np.float32)
H, W = img.shape[:2]
DUR = float(sys.argv[2]); FPS = 30; N = int(DUR * FPS)

# (x, y, amp_x, amp_y, freq_ciclos_no_loop, fase)
PINS = [
    # fixos: pés, cabeça (quase), cantos e fundo longe da figura
    (470, 760, 0, 0, 1, 0), (420, 755, 0, 0, 1, 0), (520, 755, 0, 0, 1, 0),
    (0, 0, 0, 0, 1, 0), (W - 1, 0, 0, 0, 1, 0), (0, H - 1, 0, 0, 1, 0), (W - 1, H - 1, 0, 0, 1, 0),
    (250, 120, 0, 0, 1, 0), (900, 150, 0, 0, 1, 0), (1200, 300, 0, 0, 1, 0), (800, 380, 0, 0, 1, 0),
    (220, 420, 0, 0, 1, 0), (1150, 520, 0, 0, 1, 0), (1250, 600, 0, 0, 1, 0), (90, 620, 0, 0, 1, 0),
    (300, 300, 0, 0, 1, 0), (700, 300, 0, 0, 1, 0),
    # respiração: topo da cabeça e ombros sobem e descem de leve
    (478, 155, 0, -1.6, 2, 0.0), (440, 268, 0, -1.4, 2, 0.1), (528, 265, 0, -1.4, 2, 0.1),
    # cabelo balança
    (437, 240, 2.5, 0.5, 2, 0.6), (515, 238, 2.0, 0.5, 2, 0.9),
    # manto: a ponta solta oscila mais que a parte presa no ombro
    (470, 420, 2.0, 0, 2, 1.0), (515, 560, 5.0, 0.8, 2, 1.4), (545, 640, 7.0, 1.2, 2, 1.8),
    (430, 600, 3.0, 0, 2, 1.6),
    # barra da túnica
    (385, 715, 3.5, 0, 2, 2.0), (560, 730, 4.0, 0, 2, 2.3),
    # manga direita
    (602, 470, 1.5, 0.8, 2, 0.4),
    # capim em primeiro plano: onda que percorre da esquerda para a direita
    *[(x, y, 3.5, 0.6, 3, x / 180) for x, y in [(120, 700), (250, 690), (650, 650), (760, 690), (880, 660), (1000, 700), (1120, 690), (300, 730), (700, 740), (950, 740)]],
]
P = np.array([[p[0], p[1]] for p in PINS], np.float64)

# grade grossa para interpolar, depois sobe para resolução cheia
STEP = 12
gy, gx = np.mgrid[0:H:STEP, 0:W:STEP]
G = np.stack([gx.ravel(), gy.ravel()], 1).astype(np.float64)
ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)

def disp(f):
    t = f / N
    d = np.array([[p[2] * math.sin(2 * math.pi * (p[4] * t) + p[5]),
                   p[3] * math.sin(2 * math.pi * (p[4] * t) + p[5] + 0.7)] for p in PINS])
    # o pino "puxa" o conteúdo: amostra-se a posição de origem (deslocamento inverso)
    rbf = RBFInterpolator(P, -d, kernel="thin_plate_spline", smoothing=2.0)
    g = rbf(G).reshape(gy.shape + (2,)).astype(np.float32)
    dx = cv2.resize(g[..., 0], (W, H), interpolation=cv2.INTER_CUBIC)
    dy = cv2.resize(g[..., 1], (W, H), interpolation=cv2.INTER_CUBIC)
    return dx, dy

# poeira dourada atravessando a luz (periódica)
rng = np.random.default_rng(4)
NP = 90
px, py = rng.random(NP) * W, rng.random(NP) * H
pv = 0.5 + rng.random(NP)

out = sys.stdout.buffer
for f in range(N):
    dx, dy = disp(f)
    fr = cv2.remap(img, xs + dx, ys + dy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    t = f / N
    # tremulação suave do sol
    sun = np.exp(-(((xs - 1060) / 260) ** 2 + ((ys - 215) / 170) ** 2))
    fr = fr + (sun * (6 + 5 * math.sin(2 * math.pi * 3 * t)))[..., None] * np.array([1.0, 0.75, 0.4], np.float32)
    lay = np.zeros((H, W), np.float32)
    yy = ((py - t * H * pv) % H).astype(int); xx = ((px + 25 * np.sin(2 * math.pi * t + px)) % W).astype(int)
    lay[yy, xx] = 255 * (0.5 + 0.5 * np.sin(2 * math.pi * 4 * t + px))
    lay = cv2.GaussianBlur(lay, (0, 0), 1.3) * 2.5
    fr = fr + lay[..., None] / 255 * np.array([255, 200, 120], np.float32)
    fr = cv2.resize(fr, (1920, 1080), interpolation=cv2.INTER_CUBIC)
    out.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
