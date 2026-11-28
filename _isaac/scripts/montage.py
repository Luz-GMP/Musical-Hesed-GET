"""HESED · motor de montagem de ensaio (Isaac, Cenas 3 a 5).
Stills -> clipe 1920x1080@30 com zoom lento, fusões, efeito de visão e loops sem emenda.
Uso: python3 montage.py <peça>   (escreve RGB cru no stdout; ver render.sh)
"""
import sys, math, os
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

OW, OH, FPS = 1920, 1080, 30
CW, CH = 2400, 1350                       # tela de trabalho (margem para zoom)
ROOT = Path(__file__).resolve().parents[2]          # raiz do repo
REPO = str(ROOT / "storyboards")
CROPS = str(ROOT / "_isaac" / "bases")

SRC = {
    "COZINHA": f"{REPO}/MM-03/cozinha-noturna-v03-01/MM03-Q01.png",
    **{f"MM05_Q0{i}": f"{CROPS}/MM05_Q0{i}_crop.png" for i in range(1, 7)},
    **{f"MM09_Q0{i}": f"{CROPS}/MM09_Q0{i}_crop.png" for i in range(1, 5)},
    **{f"MM10_Q{i:02d}": f"{REPO}/MM-10/MM10-Q{i:02d}.{'png' if i < 10 else 'JPG'}" for i in range(1, 13)},
}

_cache = {}
def canvas(name):
    """Prepara a imagem numa tela 2400x1350. Fontes ~16:9 preenchem; panorâmicas
    entram inteiras com extensão desfocada da própria imagem em cima e embaixo."""
    if name in _cache:
        return _cache[name]
    im = Image.open(SRC[name]).convert("RGB")
    w, h = im.size
    ar = w / h
    if ar > 1.9:
        bg = im.resize((int(CH * ar), CH), Image.BICUBIC)
        x0 = (bg.width - CW) // 2
        bg = bg.crop((x0, 0, x0 + CW, CH)).filter(ImageFilter.GaussianBlur(55))
        bg = ImageEnhance.Brightness(bg).enhance(0.78)
        fg = im.resize((CW, int(CW / ar)), Image.LANCZOS)
        out = bg.copy(); out.paste(fg, (0, (CH - fg.height) // 2))
        # funde a borda do encaixe
        m = Image.new("L", (CW, CH), 0)
        mm = Image.new("L", fg.size, 255)
        m.paste(mm, (0, (CH - fg.height) // 2)); m = m.filter(ImageFilter.GaussianBlur(45))
        out = Image.composite(out, bg, m)
    else:
        s = max(CW / w, CH / h)
        out = im.resize((int(w * s + 0.5), int(h * s + 0.5)), Image.LANCZOS)
        x0 = (out.width - CW) // 2; y0 = (out.height - CH) // 2
        out = out.crop((x0, y0, x0 + CW, y0 + CH))
    if w < 1200:                           # recortes de prancha: recupera um pouco de nitidez
        out = out.filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))
    _cache[name] = out
    return out

def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)

def view(name, z, cx=0.5, cy=0.5):
    im = canvas(name)
    s = OW / CW * z
    x0 = cx * CW - OW / 2 / s; y0 = cy * CH - OH / 2 / s
    x0 = min(max(x0, 0), CW - OW / s); y0 = min(max(y0, 0), CH - OH / s)
    return np.asarray(im.transform((OW, OH), Image.AFFINE, (1 / s, 0, x0, 0, 1 / s, y0), Image.BILINEAR), np.float32)

ys, xs = np.mgrid[0:OH, 0:OW].astype(np.float32)
RAD = np.sqrt(((xs - OW / 2) / OW) ** 2 + ((ys - OH / 2) / OH) ** 2)
VISION = np.array([235, 225, 255], np.float32)

def sequence(segs, xf=2.0, vision_first=False):
    """segs: (img, dur, z0, z1, c0, c1). Fusão de xf s. vision_first: a primeira
    fusão vira 'entrada na visão' (brilho radial violeta-claro + avanço da câmera)."""
    starts, t = [], 0.0
    for i, sg in enumerate(segs):
        starts.append(t); t += sg[1] - (xf if i < len(segs) - 1 else 0)
    def at(tt, i, extra_zoom=0.0):
        name, d, z0, z1, c0, c1 = segs[i]
        u = ease((tt - starts[i]) / d)
        return view(name, z0 + (z1 - z0) * u + extra_zoom, c0[0] + (c1[0] - c0[0]) * u, c0[1] + (c1[1] - c0[1]) * u)
    for f in range(int(t * FPS)):
        tt = f / FPS
        i = max(k for k in range(len(segs)) if starts[k] <= tt)
        if i > 0 and tt < starts[i] + xf:
            u = (tt - starts[i]) / xf
            if vision_first and i == 1:
                # a casa avança e se dissolve num clarão; a visão nasce do centro
                prev = at(tt, 0, extra_zoom=0.35 * ease(u))
                cur = at(tt, 1, extra_zoom=0.15 * (1 - ease(u)))
                w = ease(min(1, max(0, (u - 0.35) / 0.5)))
                fr = prev * (1 - w) + cur * w
                glow = math.sin(math.pi * u)
                halo = np.exp(-(RAD / (0.25 + 0.6 * glow)) ** 2)[..., None]
                fr = fr + (VISION - fr) * (0.85 * glow * (0.35 + 0.65 * halo))
            else:
                fr = at(tt, i - 1) * (1 - ease(u)) + at(tt, i) * ease(u)
        else:
            fr = at(tt, i)
        yield fr

def loop(name, dur, z0, za, c=(0.5, 0.5), dim=0.0):
    """Loop sem emenda: respiração de zoom (e de luz, se dim > 0)."""
    n = int(dur * FPS)
    for f in range(n):
        ph = 2 * math.pi * f / n
        k = (1 - math.cos(ph)) / 2
        fr = view(name, z0 + za * k, *c)
        if dim:
            fr = fr * (1 - dim * k)
        yield fr

C = (0.5, 0.5)
SPECS = {
    # Cozinha (arquivo do Victor) para segurar os diálogos das Cenas 3, 4 e 5.
    "cozinha_loop": lambda: loop("COZINHA", 30, 1.00, 0.025),

    # MM-05 · Queda. Entra da cozinha na fala "escolheu viver longe de Deus". Câmera
    # quase fixa (prancha pede transição contínua); a luz cede quadro a quadro.
    "mm05": lambda: sequence([
        ("COZINHA", 4.5, 1.00, 1.00, C, C),
        ("MM05_Q01", 7, 1.00, 1.03, C, C),
        ("MM05_Q02", 7, 1.03, 1.05, C, C),
        ("MM05_Q03", 7, 1.05, 1.07, C, C),
        ("MM05_Q04", 7, 1.07, 1.08, C, C),
        ("MM05_Q05", 7, 1.08, 1.09, C, C),
        ("MM05_Q06", 6, 1.09, 1.10, C, C),
    ], xf=2.5),
    "mm05_loop": lambda: loop("MM05_Q06", 20, 1.10, 0.02, dim=0.06),

    # MM-09 · Profetas. Entrada na visão da Mari a partir da cozinha; quatro composições.
    "mm09": lambda: sequence([
        ("COZINHA", 5, 1.00, 1.02, C, C),
        ("MM09_Q01", 17, 1.00, 1.08, C, (0.52, 0.45)),
        ("MM09_Q02", 17, 1.06, 1.00, (0.45, 0.5), C),
        ("MM09_Q03", 17, 1.00, 1.05, C, (0.5, 0.48)),
        ("MM09_Q04", 14, 1.00, 1.03, C, C),
    ], xf=3.0, vision_first=True),
    "mm09_loop": lambda: loop("MM09_Q04", 20, 1.03, 0.02),

    # MM-10 · Universo -> Terra -> vida, sob João 1. Abre a partir do último quadro
    # dos profetas. Q09 (casal no jardim) fica de fora: a queda já é da MM-05.
    "mm10": lambda: sequence([
        ("MM09_Q04", 2, 1.03, 1.03, C, C),
        ("MM10_Q01", 6, 1.00, 1.06, C, C),       # "No princípio Ele já estava lá"
        ("MM10_Q02", 6, 1.00, 1.08, C, C),
        ("MM10_Q03", 6, 1.06, 1.00, C, C),       # "Ele estava com Deus, e Ele era Deus"
        ("MM10_Q05", 6, 1.00, 1.06, C, C),       # "Tudo foi criado por meio dEle"
        ("MM10_Q06", 6, 1.00, 1.05, C, C),       # "Nada existe sem Ele"
        ("MM10_Q07", 6, 1.00, 1.06, C, C),       # "Nele estava a vida"
        ("MM10_Q08", 6, 1.05, 1.00, C, C),
        ("MM10_Q10", 6, 1.00, 1.05, C, C),       # "a luz dos homens"
        ("MM10_Q11", 6, 1.00, 1.06, C, C),       # "brilhou na escuridão"
        ("MM10_Q12", 7, 1.00, 1.05, C, C),       # "...nos trouxe pra Luz" -> mundinho
    ], xf=2.0),
    "mm10_loop": lambda: loop("MM10_Q12", 20, 1.05, 0.025),
}

if __name__ == "__main__":
    out = sys.stdout.buffer
    for fr in SPECS[sys.argv[1]]():
        out.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
