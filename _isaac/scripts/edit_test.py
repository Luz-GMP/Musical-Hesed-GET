"""Teste de edit no estilo das referências (sem áudio, batida simulada a 100 bpm).
Cortes secos na batida, zoom punch, tremida, impact frame negativo, borrão de
movimento, texto que 'bate' na tela, grão fervendo a cada quadro.
"""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parents[2]
import numpy as np, cv2
from look import *

W, H, FPS = 1920, 1080, 30
BPM = 100; BEAT = 60 / BPM
rng = np.random.default_rng(7)
R = str(ROOT / "storyboards")
def load(p): return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32)

# bases tratadas (sem texto), em tamanho maior para permitir zoom
def big(img): return cover(img, 2304, 1296)
A = engrave(big(load(f"{R}/MM-10/MM10-Q10.JPG")), rng, lo=25, hi=225, ht=0.5)
B = xerox(big(load(str(ROOT / "_isaac" / "bases" / "MM09_Q01_crop.png"))), rng, thr=0.42, soft=0.08)
blob = np.zeros(B.shape[:2], np.float32); cv2.ellipse(blob, (1180, 500), (620, 360), -12, 0, 360, 1, -1)
blob = cv2.GaussianBlur(blob, (0, 0), 70) * 0.38
B = B * (1 - blob[..., None]) + RED * blob[..., None]
C = engrave(big(load(f"{R}/MM-13/MM13-Q02.JPG")), rng, lo=10, hi=200, gamma=0.9, ht=0.35, cell=5)

# roteiro do teste: (início em batidas, base, palavra, fonte, cor, tamanho, posição)
SHOTS = [
    (0, B, "ESPERA", "UnifrakturMaguntia-Book.ttf", (16, 22, 52), 230, (960, 540)),
    (4, C, "luz", "UncialAntiqua-Regular.ttf", (255, 230, 170), 300, (560, 600)),
    (6, C, "LUZ", "CinzelDecorative-Bold.ttf", (236, 178, 76), 360, (960, 540)),
    (7, A, "ele nasceu", "UncialAntiqua-Regular.ttf", (250, 244, 230), 150, (1300, 470)),
]
TOTAL_BEATS = 10
N = int(TOTAL_BEATS * BEAT * FPS)

def zoom(img, z, ox=0, oy=0):
    h, w = img.shape[:2]
    cw, ch = W / z * (w / W) * (W / w), H / z
    s = (W / w) * z
    x0 = (w - W / s) / 2 + ox; y0 = (h - H / s) / 2 + oy
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

out = sys.stdout.buffer
for f in range(N):
    t = f / FPS; b = t / BEAT; bi = int(b); bf = b - bi
    shot = max(s for s in SHOTS if s[0] <= b)
    k = SHOTS.index(shot); sb = b - shot[0]
    base = shot[1]
    # zoom lento + punch no início de cada batida
    punch = 0.06 * math.exp(-bf * 9)
    z = 1.0 + 0.03 * sb + punch
    sh = 14 * math.exp(-bf * 10)                     # tremida que decai
    ox, oy = rng.normal(0, sh), rng.normal(0, sh)
    fr = zoom(base, z, ox, oy)
    # borrão de movimento logo após o corte
    if sb < 0.35:
        kx = int(40 * (1 - sb / 0.35)) | 1
        fr = cv2.blur(fr, (kx, 1))
    # aberração cromática no punch
    ca = int(10 * math.exp(-bf * 8))
    if ca:
        fr[..., 0] = np.roll(fr[..., 0], ca, 1); fr[..., 2] = np.roll(fr[..., 2], -ca, 1)
    # texto bate: entra grande e assenta em ~0.15 batida
    s = shot[5] * (1 + 0.5 * math.exp(-sb * 14))
    fr = text(fr, shot[2], int(s), shot[6], font=shot[3], fill=shot[4], shadow=k != 0,
              stroke=6 if k == 0 else 0, stroke_fill=(242, 234, 216))
    # impact frame: 2 quadros em negativo na troca para 'LUZ' e para 'ele nasceu'
    if shot[0] in (6, 7) and sb * BEAT * FPS < 2:
        fr = 255 - fr
    # grão que ferve + riscos novos a cada quadro
    fr = fr + grain(H, W, rng, 9, 0.0009)[..., None]
    if f % 2 == 0:
        sc = scratches(H, W, rng, 6, -28, 0.5)
    fr = fr * (1 - sc[..., None])
    fr = vignette(fr, 0.4)
    out.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
