"""MM-07 · Nasceu em Belém · motor de animação 2.5D com tipografia cinética (ENSAIO).

Uso:  python _isaac/scripts/mm07.py --out saida.mp4 [--t0 95 --t1 125] [--q 0.5] [--audio]
Lê:   storyboards/MM-07/camadas-gravura-v01/*.png, _isaac/edicao/MM07_marcadores.json (fonte da verdade)
Escreve vídeo 30 fps H.264. Sem --audio o vídeo sai sem áudio (D-54).
Nada de letra completa: só as palavras-chave listadas nos marcadores.
"""
import argparse, json, math, subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageFont, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import look

LAY = ROOT / "storyboards/MM-07/camadas-gravura-v01"
MARK = ROOT / "_isaac/edicao/MM07_marcadores.json"
AUDIO = ROOT / "_isaac/audio/MM07_nasceu-em-belem_master.wav"
FONT = ROOT / "_isaac/fonts/UncialAntiqua-Regular.ttf"
FPS = 30
SRC_SCALE = 0.75           # camadas reduzidas (menos moiré nas linhas da gravura)
CREAM = np.array([242, 234, 216], np.float32)
GOLD = np.array([236, 178, 76], np.float32)
INK = np.array([16, 22, 52], np.float32)
STAR_XY = (2750.0, 320.0)  # posição da estrela no mundo 3840x2160

# ---------------------------------------------------------------- utilidades
def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def e_out_expo(x): x = np.clip(x, 0, 1); return 1 - 2 ** (-10 * x) if x < 1 else 1.0
def e_out_back(x, s=1.9): x = np.clip(x, 0, 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def e_in(x): x = np.clip(x, 0, 1); return x * x * x
def lerp(a, b, t): return a + (b - a) * t

def catmull(keys, t):
    """keys: lista de (t, v1, v2, ...). Catmull-Rom uniforme em índice, parametrizado por t."""
    ts = [k[0] for k in keys]
    if t <= ts[0]: return np.array(keys[0][1:], np.float64)
    if t >= ts[-1]: return np.array(keys[-1][1:], np.float64)
    i = max(j for j in range(len(ts)) if ts[j] <= t)
    p0 = np.array(keys[max(i - 1, 0)][1:], np.float64); p1 = np.array(keys[i][1:], np.float64)
    p2 = np.array(keys[i + 1][1:], np.float64); p3 = np.array(keys[min(i + 2, len(keys) - 1)][1:], np.float64)
    u = (t - ts[i]) / (ts[i + 1] - ts[i])
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)

def kf(keys, t):
    """interpolação suave simples (smoothstep) entre keyframes (t, v)."""
    ts = [k[0] for k in keys]
    if t <= ts[0]: return keys[0][1]
    if t >= ts[-1]: return keys[-1][1]
    i = max(j for j in range(len(ts)) if ts[j] <= t)
    return lerp(keys[i][1], keys[i + 1][1], smooth((t - ts[i]) / (ts[i + 1] - ts[i])))

def nz(t, seed):
    """ruído suave determinístico em [-1,1]."""
    return (math.sin(t * 2.1 + seed) + math.sin(t * 3.7 + seed * 1.7) * .6 + math.sin(t * 5.3 + seed * 2.9) * .4) / 2.0

# ---------------------------------------------------------------- camadas
def load_layer(name, crop=None):
    im = Image.open(LAY / name).convert("RGBA")
    if crop: im = im.crop(crop)
    w, h = im.size
    im = im.resize((int(w * SRC_SCALE + .5), int(h * SRC_SCALE + .5)), Image.LANCZOS)
    a = np.asarray(im, np.float32)
    a[..., :3] *= a[..., 3:4] / 255.0            # premultiplicado (sem halo)
    return a

class Layer:
    def __init__(self, name, x0, y0, p, zp, crop=None, opaque=False):
        self.name, self.x0, self.y0, self.p, self.zp, self.opaque = name, x0, y0, p, zp, opaque
        self.img = load_layer(name, crop)
        self.cur = self.img

def build_layers():
    br = np.asarray(Image.open(LAY / "L4b_frente_galhos.png").convert("RGBA"))[..., 3]
    rows = (br > 20).sum(1); R = 520 + int(np.argmin(rows[520:660]))
    L = {}
    L["sky"] = Layer("L0_ceu_noite.png", 0, 0, .12, .30, opaque=True)
    L["gold"] = Layer("L0b_ceu_dourado.png", 0, 0, .12, .30, opaque=True)
    L["clouds"] = Layer("L1_nuvens.png", 0, 0, .28, .50)
    L["belem"] = Layer("L2_belem.png", 0, 1080, .55, .70)
    L["lights"] = Layer("L2b_belem_luzes.png", 0, 1080, .55, .70)
    L["hills"] = Layer("L3_colinas.png", 0, 1080, .70, .80)
    L["rocks"] = Layer("L4_frente_pedras.png", 0, 1080, 1.0, 1.0)
    L["branch"] = Layer("L4b_frente_galhos.png", 0, 0, 1.25, 1.25, crop=(0, 0, 3840, R))
    L["grass"] = Layer("L4b_frente_galhos.png", 0, 1080 + R, 1.12, 1.15, crop=(0, R, 3840, 1080))
    L["rays"] = Layer("L5b_estrela_raios.png", 0, 0, .12, .30)
    L["core"] = Layer("L5_estrela_nucleo.png", 0, 0, .12, .30)
    # máscara de ruído para as luzes de Belém acenderem uma a uma
    rng = np.random.default_rng(7)
    h, w = L["lights"].img.shape[:2]
    n = cv2.GaussianBlur(rng.random((h // 4, w // 4)).astype(np.float32), (0, 0), 1.6)
    n = (n - n.min()) / (n.max() - n.min())
    L["lights"].noise = cv2.resize(n, (w, h), interpolation=cv2.INTER_LINEAR)
    L["R"] = R
    return L

def sway(layer, t, root, amp, freq, mode):
    """Puppet leve: deslocamento senoidal crescente com a distância da raiz (campos em 1/8 de resolução)."""
    img = layer.img; h, w = img.shape[:2]; D = 8
    if not hasattr(layer, "grid"):
        hl, wl = h // D + 1, w // D + 1
        ys, xs = np.mgrid[0:hl, 0:wl].astype(np.float32) * D
        if mode == "branch":
            r = np.hypot(xs - root[0] * SRC_SCALE, ys - root[1] * SRC_SCALE) / (1500 * SRC_SCALE)
        else:
            r = np.clip((h - ys) / h, 0, 1)
        fy, fx = np.mgrid[0:h, 0:w].astype(np.float32)
        layer.grid = (xs, ys, np.clip(r, 0, 1.4) ** 1.6, np.sin(xs * 0.004) * 2.0, fx, fy)
    xs, ys, wgt, ph, fx, fy = layer.grid
    s1 = np.sin(2 * math.pi * freq * t + ph + ys * 0.006)
    s2 = np.sin(2 * math.pi * freq * 1.7 * t + ph * 1.3 + xs * 0.003)
    dx = cv2.resize((amp * wgt * (s1 + 0.4 * s2)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    dy = cv2.resize((amp * 0.35 * wgt * s2).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    layer.cur = cv2.remap(img, fx - dx, fy - dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)

# ---------------------------------------------------------------- tipografia
_fonts = {}
def font(sz):
    if sz not in _fonts: _fonts[sz] = ImageFont.truetype(str(FONT), sz)
    return _fonts[sz]

def glyph_sprite(txt, sz):
    """Sprite premultiplicado: creme→ouro com sombra de tinta. Devolve (rgba, ancora_x, ancora_y)."""
    f = font(sz); pad = int(sz * 0.35)
    l, t, r, b = f.getbbox(txt, anchor="ls")
    W, H = int(r - l) + 2 * pad, int(b - t) + 2 * pad
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).text((pad - l, pad - t), txt, font=f, fill=255, anchor="ls")
    mk = np.asarray(m, np.float32) / 255
    sh = np.asarray(m.filter(ImageFilter.GaussianBlur(sz * 0.045)), np.float32) / 255
    sh = np.roll(sh, int(sz * 0.03), 0)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    col = CREAM * (1 - yy * 0.55) + GOLD * (yy * 0.55)
    rgb = col * mk[..., None] + INK * (sh * 0.85)[..., None] * (1 - mk[..., None])
    a = np.clip(mk + sh * 0.85 * (1 - mk), 0, 1)
    out = np.dstack([rgb, a * 255]).astype(np.float32)   # rgb já é "cor*alpha" (premult nas bordas)
    out[..., :3] = np.where(a[..., None] > 0, (col * mk[..., None] + INK * (sh * .85)[..., None] * (1 - mk[..., None])), 0)
    return out, pad - l, pad - t     # (âncora = baseline esquerda)

class Word:
    def __init__(self, txt, t0, dur, style, size, cy=0.70, strength=1.0):
        self.txt, self.t0, self.dur, self.style, self.size, self.cy, self.k = txt, t0, dur, style, size, cy, strength
        self.whole, self.ax, self.ay = glyph_sprite(txt, size)
        self.letters = []
        x = 0.0
        f = font(size)
        for ch in txt:
            if ch != " ":
                s, ax, ay = glyph_sprite(ch, size)
                self.letters.append((s, ax, ay, x))
            x += f.getlength(ch)
        self.width = f.getlength(txt)
        rng = np.random.default_rng(abs(hash(txt + str(t0))) % (2 ** 31))
        h, w = self.whole.shape[:2]
        n = cv2.GaussianBlur(rng.random((h // 3 + 1, w // 3 + 1)).astype(np.float32), (0, 0), 2.2)
        n = (n - n.min()) / (n.max() - n.min() + 1e-6)
        self.noise = cv2.resize(n, (w, h))

def place(img, M, canvas, q, alpha=1.0):
    """Compõe sprite premultiplicado no canvas (H,W,4) usando matriz 2x3 sprite→tela (já em px de saída)."""
    H, W = canvas.shape[:2]; h, w = img.shape[:2]
    pts = cv2.transform(np.array([[[0, 0], [w, 0], [w, h], [0, h]]], np.float32), M)[0]
    x0, y0 = np.floor(pts.min(0)).astype(int), None
    x0, y0 = int(max(np.floor(pts[:, 0].min()), 0)), int(max(np.floor(pts[:, 1].min()), 0))
    x1, y1 = int(min(np.ceil(pts[:, 0].max()), W)), int(min(np.ceil(pts[:, 1].max()), H))
    if x1 <= x0 or y1 <= y0: return
    M2 = M.copy(); M2[0, 2] -= x0; M2[1, 2] -= y0
    r = cv2.warpAffine(img, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a = r[..., 3:4] / 255.0 * alpha
    roi = canvas[y0:y1, x0:x1]
    roi[..., :3] = r[..., :3] * alpha + roi[..., :3] * (1 - a)
    roi[..., 3:4] = a * 255 + roi[..., 3:4] * (1 - a)

def sprite_M(ax, ay, cx, cy, s, rot=0.0, q=1.0, ox=0.0, oy=0.0):
    """sprite com âncora (ax,ay) → tela, centrada em (cx,cy) (px de 1920x1080), escala s, rotação rot (graus)."""
    a = math.radians(rot); c, sn = math.cos(a) * s * q, math.sin(a) * s * q
    return np.array([[c, -sn, (cx + ox) * q - c * ax + sn * ay], [sn, c, (cy + oy) * q - sn * ax - c * ay]], np.float32)

def draw_word(wd, t, canvas, q):
    u = t - wd.t0
    if u < 0 or u > wd.dur: return 0.0
    out = np.clip((wd.dur - u) / 0.18, 0, 1)             # saída rápida
    out_s = 1 + 0.25 * e_in(1 - out)
    cx, cy = 960, 1080 * wd.cy
    st = wd.style; k = wd.k
    base_x = cx - wd.width / 2
    if st == "slam":
        s = lerp(2.3 * k, 1.0, e_out_back(u / 0.20)); a = np.clip(u / 0.05, 0, 1) * out
        place(wd.whole, sprite_M(wd.ax + wd.width / 2, wd.ay - wd.size * .33, cx, cy, s * out_s * (1 + .01 * u), 0, q), canvas, q, a)
    elif st == "escalonada":
        for i, (s_, ax, ay, lx) in enumerate(wd.letters):
            d = u - 0.055 * i; a = np.clip(d / 0.05, 0, 1) * out
            if d < 0: continue
            sc = lerp(1.9, 1.0, e_out_back(d / 0.18)); oy = lerp(-90, 0, e_out_back(d / 0.2))
            lcx = base_x + lx + font(wd.size).getlength(wd.txt[i]) / 2 if False else base_x + lx
            place(s_, sprite_M(ax, ay - wd.size * .33 + 0, lcx + ax * 0, cy, sc * out_s, 0, q, ox=0, oy=oy), canvas, q, a)
    elif st == "tracking":
        spread = lerp(0.45, 1.0, e_out_expo(u / 0.7)); a = np.clip(u / 0.28, 0, 1) * out
        for s_, ax, ay, lx in wd.letters:
            xx = cx + (lx - wd.width / 2) * spread
            place(s_, sprite_M(ax, ay - wd.size * .33, xx + ax, cy, out_s, 0, q), canvas, q, a)
    elif st == "desfoque":
        bl = 26 * (1 - e_out_expo(u / 0.26)); s = lerp(1.28, 1.0, e_out_expo(u / 0.30)); a = np.clip(u / 0.06, 0, 1) * out
        img = wd.whole if bl < 0.5 else cv2.GaussianBlur(wd.whole, (0, 0), bl)
        place(img, sprite_M(wd.ax + wd.width / 2, wd.ay - wd.size * .33, cx, cy, s * out_s, 0, q), canvas, q, a)
    elif st == "tinta":
        prog = e_out_expo(u / 1.1) * 1.25
        h, w = wd.whole.shape[:2]
        yf = np.linspace(0, 1, h, dtype=np.float32)[:, None]
        mask = np.clip((prog - (yf * 0.55 + wd.noise * 0.55)) / 0.22, 0, 1)
        img = wd.whole * mask[..., None]
        place(img, sprite_M(wd.ax + wd.width / 2, wd.ay - wd.size * .33, cx, cy, out_s, 0, q), canvas, q, out)
    elif st == "corte":
        s = lerp(1.0, 1.0, 0); d = (1 - e_out_expo(u / 0.28)) * 260
        h = wd.whole.shape[0]; top = wd.whole.copy(); bot = wd.whole.copy()
        top[h // 2:] = 0; bot[:h // 2] = 0
        a = np.clip(u / 0.05, 0, 1) * out
        place(top, sprite_M(wd.ax + wd.width / 2, wd.ay - wd.size * .33, cx, cy, out_s, 0, q, ox=-d), canvas, q, a)
        place(bot, sprite_M(wd.ax + wd.width / 2, wd.ay - wd.size * .33, cx, cy, out_s, 0, q, ox=d), canvas, q, a)
    return 1.0

# ---------------------------------------------------------------- roteiro (marcadores → eventos)
class Plan:
    def __init__(self, mk, q):
        self.mk = mk
        self.sec = {s["nome"]: (s["t0"], s["t1"]) for s in mk["secoes"]}
        self.hits = sorted([(h["t"], h["secao"]) for h in mk["acertos_nasceu"]])
        self.words = []
        styles = ["slam", "escalonada", "tracking", "desfoque"]; last = None; i = 0
        hts = [h[0] for h in self.hits]
        for n, (t, s) in enumerate(self.hits):
            gap = (hts[n + 1] - t) if n + 1 < len(hts) else 3.0
            dur = float(np.clip(gap - 0.12, 0.7, 1.15))
            order = styles[i % 4:] + styles[:i % 4]
            style = order[0] if order[0] != last else order[1]
            if s == "refrao1": style = ["slam", "tracking", "escalonada", "desfoque"][n % 4] if n else "slam"
            last = style; i += 1
            k = 1.0 if s == "refrao1" else 1.25
            self.words.append(Word("NASCEU", t, dur, style, 250, 0.75, k))
        for b in mk["belem"]:
            self.words.append(Word("BELÉM", b["t"], 1.3, "tinta", 230 if b["secao"] != "refrao_final" else 300, 0.75))
        for tt in mk["titulos"]:
            big = tt["secao"] == "ponte2"
            sz = {"MARAVILHOSO": 190, "CONSELHEIRO": 190, "PRÍNCIPE DA PAZ": 150, "EMANUEL": 250}[tt["palavra"]]
            if big: sz = int(sz * 1.15)
            style = ("slam" if big else ("tinta" if tt["palavra"] in ("MARAVILHOSO", "PRÍNCIPE DA PAZ") else "tracking"))
            if tt["palavra"] == "EMANUEL" and big: style = "slam"
            dur = 3.6 if tt["palavra"] != "EMANUEL" else 5.0
            self.words.append(Word(tt["palavra"], tt["t"], dur, style, sz, 0.75, 1.2 if big else 1.0))
        ft = mk["feliz_natal"]["t"]
        self.words.append(Word("FELIZ NATAL", ft, mk["duracao"] - ft - 4.0, "tinta", 230, 0.75))
        # eventos de pulso da estrela: (t, força)
        self.pulses = [(t, 1.0 if s != "refrao_final" else 1.25) for t, s in self.hits]
        self.pulses += [(b["t"], 0.6) for b in mk["belem"]]
        self.pulses += [(tt["t"], 0.9 if tt["palavra"] == "EMANUEL" else 0.45) for tt in mk["titulos"]]
        self.impacts = mk["impact_frames"]
        self.punch = [(t, {"refrao1": 1.0, "refrao2": 1.2, "refrao_final": 1.5}.get(s, 0.0)) for t, s in self.hits]
        self.punch += [(tt["t"], 1.4) for tt in mk["titulos"] if tt["palavra"] == "EMANUEL" and tt["secao"] == "ponte2"]
        S = self.sec
        # trajetória da câmera (cx, cy, zoom, roll) por keyframes + Catmull-Rom
        self.cam = [(0, 1900, 1290, 1.28, 0), (8, 1980, 1230, 1.26, 0), (36, 2150, 1040, 1.22, 0), (60, 2050, 1100, 1.24, 0),
                    (94, 2380, 900, 1.19, 0), (115, 2500, 880, 1.22, 0), (136, 2450, 900, 1.2, 0),
                    (160, 2000, 1010, 1.30, 0), (185, 2250, 930, 1.26, 0), (205, 2480, 880, 1.24, 0), (227, 2500, 900, 1.16, 0),
                    (247, 2520, 880, 1.15, 0), (267, 2700, 740, 1.42, 0), (290, 2300, 800, 1.36, 0), (316, 2900, 760, 1.40, 0),
                    (322, 2750, 880, 1.22, 0), (336.2, 2740, 960, 1.12, 0)]
        self.gold = [(0, 0), (94, 0), (136, .15), (185, .2), (205, .45), (227, .35), (247, .55), (267, .8), (300, 1.0), (322, .85), (336.2, .6)]
        self.starL = [(0, .15), (36, .25), (94, .35), (96, .5), (136, .3), (187, .55), (227, .5), (247, .6), (267, .95), (300, 1.0), (322, .7), (336.2, .6)]
        self.lights = [(0, 0), (36, .15), (136, .3), (227, .35), (247, 1.0), (336.2, 1.0)]
        self.swayK = [(0, .6), (136, .6), (140, 1.0), (185, 1.0), (190, .6), (336.2, .6)]

    def camera(self, t):
        c = catmull(self.cam, t)
        cx, cy, z, roll = c
        # respiração contínua (nunca parado)
        cx += 10 * nz(t * .35, 1); cy += 7 * nz(t * .3, 5); roll += .12 * nz(t * .25, 9)
        # arco no refrão final
        a0, a1 = self.sec["refrao_final"]
        if a0 <= t <= a1:
            w = smooth((t - a0) / 6) * smooth((a1 - t) / 6)
            cx += 330 * w * math.sin((t - a0) / 9.0); roll += 1.6 * w * math.sin((t - a0) / 9.0 + .8)
        # punch (zoom com mola) e tremida com decaimento
        for th, k in self.punch:
            d = t - th
            if 0 <= d < 1.0 and k > 0:
                z *= 1 + .048 * k * math.exp(-d * 7.0) * math.cos(2 * math.pi * 3.2 * d)
                cx += 30 * k * math.exp(-d * 9) * nz(t * 9, 2); cy += 22 * k * math.exp(-d * 9) * nz(t * 11, 3)
                roll += .5 * k * math.exp(-d * 9) * nz(t * 13, 4)
        return cx, cy, z, roll

    def star_env(self, t):
        e = 0.0
        for tp, k in self.pulses:
            d = t - tp
            if -0.01 <= d < 1.6: e += k * min(1, (d + .01) / .04) * math.exp(-max(d, 0) / .30)
        return min(e, 1.6)

    def chroma(self, t):
        e = 0.0
        for th, k in self.punch:
            d = t - th
            if 0 <= d < .3 and k > 0: e = max(e, k * math.exp(-d / .07))
        return e

# ---------------------------------------------------------------- renderizador
class Renderer:
    def __init__(self, q, plan, baby=None, kitchen=None):
        self.q = q; self.W, self.H = int(1920 * q), int(1080 * q)
        self.L = build_layers(); self.plan = plan
        rng = np.random.default_rng(3)
        n = cv2.GaussianBlur(rng.random((self.H // 6 + 2, self.W // 6 + 2)).astype(np.float32), (0, 0), 1.5)
        n = (n - n.min()) / (n.max() - n.min()); self.pn = cv2.resize(n, (self.W, self.H))
        self.baby = self._fit(baby); self.kitchen = self._fit(kitchen)
        self.total = plan.mk["duracao"]
        seal = glyph_sprite("ENSAIO", 40)[0]; self.seal = seal
        # estados por-frame (ex.: sway) ficam em cur
    def _fit(self, img):
        if img is None: return None
        return look.cover(np.asarray(img.convert("RGB"), np.float32), self.W, self.H) if False else cv2.resize(look.cover(np.asarray(img.convert("RGB"), np.float32)), (self.W, self.H), interpolation=cv2.INTER_AREA)

    def layer_M(self, ly, cam):
        cx, cy, z, roll = cam; q = self.q
        zi = 1 + (z - 1) * ly.zp
        ce = np.array([1920 + (cx - 1920) * ly.p, 1080 + (cy - 1080) * ly.p])
        ce[0] = np.clip(ce[0], 1920 / zi, 3840 - 1920 / zi); ce[1] = np.clip(ce[1], 1080 / zi, 2160 - 1080 / zi)
        S = 0.5 * zi * q
        a = math.radians(roll); c, s = math.cos(a), math.sin(a)
        k = S / SRC_SCALE
        # src → world: src/SRC + (x0,y0); world → screen: R*(w-ce)*S + centro
        A = np.array([[c * k, -s * k], [s * k, c * k]])
        off = np.array([self.W / 2, self.H / 2]) + (np.array([[c, -s], [s, c]]) @ ((np.array([ly.x0, ly.y0]) - ce) * S))
        return np.hstack([A, off[:, None]]).astype(np.float32)

    def warp(self, ly, cam, rgba=True):
        return cv2.warpAffine(ly.cur, self.layer_M(ly, cam), (self.W, self.H), flags=cv2.INTER_LINEAR,
                              borderMode=cv2.BORDER_CONSTANT)

    def star_M(self, ly, cam, scale, rot):
        cx, cy, z, roll = cam; q = self.q
        zi = 1 + (z - 1) * ly.zp
        ce = np.array([1920 + (cx - 1920) * ly.p, 1080 + (cy - 1080) * ly.p])
        ce[0] = np.clip(ce[0], 1920 / zi, 3840 - 1920 / zi); ce[1] = np.clip(ce[1], 1080 / zi, 2160 - 1080 / zi)
        S = 0.5 * zi * q
        a = math.radians(roll); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        ctr = np.array([self.W / 2, self.H / 2]) + R @ ((np.array(STAR_XY) - ce) * S)
        h, w = ly.img.shape[:2]; k = S * scale / SRC_SCALE
        b = a + math.radians(rot); c2, s2 = math.cos(b) * k, math.sin(b) * k
        return np.array([[c2, -s2, ctr[0] - c2 * w / 2 + s2 * h / 2], [s2, c2, ctr[1] - s2 * w / 2 - c2 * h / 2]], np.float32)

    def compose(self, t, cam, st):
        L = self.L; W, H = self.W, self.H
        out = self.warp(L["sky"], cam)[..., :3].copy()
        g = st["gold"]
        if g > 0.01:
            gl = self.warp(L["gold"], cam)[..., :3]; out = out * (1 - g) + gl * g
        def over(name):
            nonlocal out
            r = self.warp(L[name], cam); out = r[..., :3] + out * (1 - r[..., 3:4] / 255)
        over("clouds")
        # estrela (aditiva)
        for nm, sc, al in (("rays", st["ray_sc"], st["ray_a"]), ("core", st["core_sc"], st["core_a"])):
            ly = L[nm]; r = cv2.warpAffine(ly.img, self.star_M(ly, cam, sc, st["rot"] if nm == "rays" else 0), (W, H),
                                           flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            out = out + r[..., :3] * al
        over("belem")
        lv = st["lights"]
        if lv > 0.01:
            ly = L["lights"]; r = self.warp(ly, cam)
            nzm = cv2.warpAffine(ly.noise, self.layer_M(ly, cam), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            m = smooth((lv * 1.25 - nzm) / 0.18)[..., None]
            out = out + r[..., :3] * m * 1.1
        over("hills"); over("rocks"); over("grass"); over("branch")
        return out

    def state(self, t):
        P = self.plan; env = P.star_env(t); L = kf(P.starL, t)
        return {"gold": kf(P.gold, t), "lights": kf(P.lights, t), "env": env,
                "ray_sc": (0.50 + 0.70 * L) * (1 + 0.55 * env), "ray_a": min(1.0, 0.28 + 0.70 * L + 0.25 * env),
                "core_sc": (0.55 + 0.55 * L) * (1 + 0.40 * env), "core_a": min(1.0, 0.55 + 0.45 * L + 0.2 * env),
                "rot": 2.2 * t}

    def frame(self, fi, impact=False):
        t = fi / FPS; P = self.plan
        # sway (uma vez por quadro)
        k = kf(P.swayK, t)
        sway(self.L["branch"], t, (60, 120), 14 * k, 0.33, "branch"); sway(self.L["grass"], t, None, 10 * k, 0.45, "grass")
        # nº de subquadros por velocidade aparente
        c0, c1 = np.array(P.camera(t)), np.array(P.camera(t + 1 / FPS))
        spd = abs(c1[0] - c0[0]) * 0.5 * c0[2] * 1.25 * self.q + abs(c1[1] - c0[1]) * 0.5 * c0[2] * 1.25 * self.q + abs(c1[2] - c0[2]) * 900 * self.q + abs(c1[3] - c0[3]) * 700 * self.q
        textfast = any(0 <= t - w.t0 < 0.3 for w in P.words)
        n = int(np.clip(math.ceil(spd / 3.0), 1, 8)); n = max(n, 5 if textfast else 1)
        acc = np.zeros((self.H, self.W, 3), np.float32)
        for j in range(n):
            ts = t + ((j + 0.5) / n - 0.5) * 0.5 / FPS
            cam = P.camera(ts); st = self.state(ts)
            f = self.compose(ts, cam, st)
            cv = np.zeros((self.H, self.W, 4), np.float32)
            for w in P.words: draw_word(w, ts, cv, self.q)
            f = cv[..., :3] + f * (1 - cv[..., 3:4] / 255)
            acc += f
        f = acc / n
        # aberração cromática no acerto
        ch = P.chroma(t)
        if ch > 0.05:
            sx = max(1, int(round(5 * ch * self.q)))
            f[..., 0] = np.roll(f[..., 0], sx, 1); f[..., 2] = np.roll(f[..., 2], -sx, 1)
        # páginas: entrada (bebê → céu) e saída (→ cozinha)
        f = self.pages(f, t)
        if impact:
            g = look.gray(np.clip(f, 0, 255)) / 255
            f = look.tint(1 - g, INK, CREAM) * 0.85 + f * 0.15
        # grão, riscos, poeira (fervem a cada quadro)
        rng = np.random.default_rng(1000 + fi)
        gr = look.grain(self.H, self.W, rng, amount=5.0, dust=0.0003)
        f = f + gr[..., None] * 0.55
        sc = look.scratches(self.H, self.W, rng, n=3, alpha=0.22)
        f = f + sc[..., None] * 60
        # selo ENSAIO
        sh, sw = self.seal.shape[:2]; sc_ = self.q * 0.55
        cv = np.zeros((self.H, self.W, 4), np.float32)
        place(self.seal, np.array([[sc_, 0, 28 * self.q], [0, sc_, self.H - sh * sc_ - 14 * self.q]], np.float32), cv, self.q, 0.55)
        f = cv[..., :3] + f * (1 - cv[..., 3:4] / 255)
        return np.clip(f, 0, 255).astype(np.uint8)

    def wipe(self, f, other, prog, edge=0.10):
        xf = np.linspace(0, 1, self.W, dtype=np.float32)[None, :]
        pos = lerp(-0.25, 1.25, prog)
        m = smooth((pos - (xf + 0.09 * (self.pn - 0.5))) / edge)[..., None]
        band = (smooth((pos - (xf + 0.09 * (self.pn - 0.5)) + edge * 1.6) / edge) - m[..., 0])[..., None]
        res = other * m + f * (1 - m)
        return res * (1 - 0.55 * np.clip(band, 0, 1)) + INK * 0.55 * np.clip(band, 0, 1)

    def pages(self, f, t):
        if self.baby is not None and t < 4.6:
            p = (t - 2.2) / 1.6
            zz = 1 + 0.02 * t
            bb = cv2.warpAffine(self.baby, np.array([[zz, 0, self.W * (1 - zz) / 2], [0, zz, self.H * (1 - zz) / 2]], np.float32), (self.W, self.H))
            if p <= 0: return bb
            if p < 1: return self.wipe(bb, f, p) if False else self.wipe_rev(bb, f, p)
        if self.kitchen is not None and t > self.total - 3.4:
            p = (t - (self.total - 3.4)) / 2.2
            if p > 0: return self.wipe(f, self.kitchen, min(p, 1.0))
        return f

    def wipe_rev(self, a, b, prog):
        """a (bebê) sai, b (céu) entra, varredura esquerda→direita revelando b."""
        return self.wipe(a, b, prog)

# ---------------------------------------------------------------- principal
def render_segment(args):
    """Renderiza [f0,f1) num mp4 sem áudio. Cada processo carrega suas próprias camadas."""
    f0, f1, q, out, baby, kitchen, mkpath = args
    cv2.setNumThreads(1)
    mk = json.load(open(mkpath, encoding="utf8")); plan = Plan(mk, q)
    R = Renderer(q, plan, Image.open(baby) if baby else None, Image.open(kitchen) if kitchen else None)
    imp = {int(round(x * FPS)) for x in mk["impact_frames"]}
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{R.W}x{R.H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(f0, f1): pr.stdin.write(R.frame(fi, fi in imp).tobytes())
    pr.stdin.close(); pr.wait()
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True); ap.add_argument("--t0", type=float, default=0.0); ap.add_argument("--t1", type=float, default=None)
    ap.add_argument("--q", type=float, default=1.0); ap.add_argument("--audio", action="store_true")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--baby"); ap.add_argument("--kitchen", default=str(ROOT / "storyboards/MM-03/cozinha-noturna-v03-01/MM03-Q01.png"))
    ap.add_argument("--stills", help="pasta: salvar PNGs em vez de vídeo; usa --times")
    ap.add_argument("--times", default="")
    a = ap.parse_args()
    mk = json.load(open(MARK, encoding="utf8")); plan = Plan(mk, a.q)
    baby = a.baby if a.baby and Path(a.baby).exists() else None
    kit = a.kitchen if a.kitchen and Path(a.kitchen).exists() else None
    if a.stills:
        R = Renderer(a.q, plan, Image.open(baby) if baby else None, Image.open(kit) if kit else None)
        imp = {int(round(x * FPS)) for x in mk["impact_frames"]}
        Path(a.stills).mkdir(parents=True, exist_ok=True)
        for ts in [float(x) for x in a.times.split(",") if x]:
            fi = int(round(ts * FPS)); Image.fromarray(R.frame(fi, fi in imp)).save(f"{a.stills}/t{ts:07.2f}.png")
        return
    t1 = a.t1 if a.t1 else mk["duracao"]
    f0, f1 = int(round(a.t0 * FPS)), int(round(t1 * FPS))
    out = Path(a.out).resolve(); tmp = out.parent / (out.stem + "_seg"); tmp.mkdir(parents=True, exist_ok=True)
    n = max(1, a.workers * 3); step = math.ceil((f1 - f0) / n)
    jobs = [(f, min(f + step, f1), a.q, str(tmp / f"seg{i:03d}.mp4"), baby, kit, str(MARK)) for i, f in enumerate(range(f0, f1, step))]
    import time, multiprocessing as mp; T = time.time()
    with mp.Pool(a.workers) as pool:
        for i, _ in enumerate(pool.imap(render_segment, jobs)):
            print(f"segmento {i + 1}/{len(jobs)} pronto · {time.time() - T:.0f}s", flush=True)
    lst = tmp / "lista.txt"; lst.write_text("".join(f"file '{Path(j[3]).as_posix()}'" + chr(10) for j in jobs))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst)]
    if a.audio: cmd += ["-ss", f"{a.t0}", "-t", f"{t1 - a.t0}", "-i", str(AUDIO), "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "copy", str(out)]
    subprocess.run(cmd, check=True)
    for j in jobs: Path(j[3]).unlink()
    lst.unlink(); tmp.rmdir(); print("ok", out, f"{time.time() - T:.0f}s")

if __name__ == "__main__":
    mp_ok = True
    main()
