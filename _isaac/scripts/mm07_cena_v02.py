"""MM-07 · prévia de CENA v02 (ENSAIO) · primeiro refrão de Nasceu em Belém.
LOCAL (_isaac/), não vai para o repo.

O que muda em relação à v01 (mm07_cena.py):
- câmera 2.5D real: cada placa vira camadas por profundidade (Depth Anything V2 / heurística no céu),
  com fundo reconstruído (inpainting) atrás do que está perto; cada camada é reprojetada por pixel
  (câmera pinhole com rotação, zoom e translação), então dolly/grua/deriva dão paralaxe de verdade;
- obturador 180° por subquadros (quantidade proporcional à velocidade em px) em câmera, transições e texto;
- curvas de câmera Hermite com derivada contínua; a velocidade/direção da cena que sai continua na que entra;
- transições sem estágio visível: zoom pela estrela (match de posição), tinta dourada que sobe junto
  com o movimento, chicote horizontal e vertical com a troca escondida no pico do desfoque;
- palavras só da letra, no tempo medido da voz (MM07_cena_v02_palavras.json), uma por vez.

Uso:
  python _isaac/scripts/mm07_cena_v02.py --out _isaac/out/mm07_cena_previa_v02.mp4 [--workers 8]
  python _isaac/scripts/mm07_cena_v02.py --stills pasta --times 95.5,96.5   (tempo absoluto da faixa)
  python _isaac/scripts/mm07_cena_v02.py --diag            (velocidades, cobertura, subquadros)
"""
import argparse, json, math, subprocess, sys, time
from pathlib import Path
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import mm07 as M, look

ROOT = M.ROOT
PL = ROOT / "storyboards/MM-07/camadas-gravura-v01/cenas"
DEPTH = ROOT / "_isaac/out/depth"
CACHE = ROOT / "_isaac/out/cache_v02"
WORDS = ROOT / "_isaac/edicao/MM07_cena_v02_palavras.json"
AUDIO = M.AUDIO
FPS = 30
W, H = 960, 540
T0, T1 = 94.9, 116.4                       # recorte na faixa (s)
GOLD = np.array([236, 178, 76], np.float32)
GOLDW = np.array([255, 226, 160], np.float32)
FOC = 0.9                                  # distância focal (fração da largura) · ~58° de campo
ZFAR, ZNEAR = 30.0, 1.4
def invz(d): return 1.0 / ZFAR + d * (1.0 / ZNEAR - 1.0 / ZFAR)

# ============================================================ camadas por profundidade
def star_pos(img):
    """posição (fração) da estrela: pico de brilho dourado na metade de cima."""
    a = img.astype(np.float32); h = a.shape[0]
    g = a[..., 0] * 0.6 + a[..., 1] * 0.4 - a[..., 2] * 0.5
    g[int(h * 0.35):] = 0
    g = cv2.GaussianBlur(g, (0, 0), a.shape[1] / 300)
    y, x = np.unravel_index(np.argmax(g), g.shape)
    return x / a.shape[1], y / a.shape[0]

def sky_depth(img):
    """céu: nuvens claras e pouco saturadas ficam um pouco mais perto; estrela e raios ao fundo."""
    a = img.astype(np.float32) / 255
    mx, mn = a.max(2), a.min(2); sat = (mx - mn) / (mx + 1e-3)
    lum = a.mean(2)
    loc = cv2.GaussianBlur(lum, (0, 0), a.shape[1] / 60)
    cl = np.clip((lum - loc * 0.9) / 0.25, 0, 1) * np.clip((0.45 - sat) / 0.25, 0, 1)
    cl = cv2.GaussianBlur(cl, (0, 0), a.shape[1] / 160)
    cl = np.clip(cl / (np.percentile(cl, 99) + 1e-6), 0, 1)
    yy = np.linspace(0, 1, a.shape[0], dtype=np.float32)[:, None]
    return np.clip(cl * (0.10 + 0.30 * yy), 0, 0.4)

def inpaint(img, mask, scale=4, radius=6):
    """preenche 'mask' (uint8 0/255) por TELEA em baixa resolução e devolve em resolução cheia."""
    h, w = mask.shape
    sm = cv2.resize(img, (w // scale, h // scale), interpolation=cv2.INTER_AREA)
    mm = (cv2.resize(mask, (w // scale, h // scale), interpolation=cv2.INTER_AREA) > 0).astype(np.uint8) * 255
    if sm.dtype != np.uint8 and sm.ndim == 2:
        lo, hi = float(sm.min()), float(sm.max()) + 1e-6
        u8 = np.clip((sm - lo) / (hi - lo) * 255, 0, 255).astype(np.uint8)
        f = cv2.inpaint(u8, mm, radius, cv2.INPAINT_TELEA).astype(np.float32) / 255 * (hi - lo) + lo
    else:
        f = cv2.inpaint(sm, mm, radius, cv2.INPAINT_TELEA)
    return cv2.resize(f, (w, h), interpolation=cv2.INTER_CUBIC)

def build_plate(n, Ws):
    CACHE.mkdir(parents=True, exist_ok=True)
    cp = CACHE / f"P0{n}_{Ws}.npz"
    if cp.exists():
        z = np.load(cp); return [(z[f"rgba{k}"], z[f"iz{k}"]) for k in range(int(z["n"]))], tuple(z["star"])
    im = Image.open(PL / f"MM07-P0{n}.png").convert("RGB")
    Hs = int(round(Ws * im.size[1] / im.size[0]))
    img = np.asarray(im.resize((Ws, Hs), Image.LANCZOS))
    star = star_pos(img)
    if n in (1, 6):
        d = sky_depth(img); th = [0.0, 0.12, 0.24]
    else:
        raw = np.asarray(Image.open(DEPTH / f"MM07-P0{n}_depth_raw.png").convert("L").resize((Ws, Hs), Image.BICUBIC), np.float32) / 255
        d = np.clip((raw - 0.12) / 0.85, 0, 1)
        d = cv2.GaussianBlur(d, (0, 0), Ws / 1200)
        th = [0.0, 0.2, 0.4, 0.6, 0.8]
    fe = 0.025
    layers = []
    for k, t in enumerate(th):
        a = np.ones_like(d) if k == 0 else np.clip((d - t) / (2 * fe) + 0.5, 0, 1)
        a = a * a * (3 - 2 * a)
        if k + 1 < len(th):
            # só o que a camada de cima cobre por inteiro é reconstruído; na faixa de transição fica o original
            near = (d > th[k + 1] + fe).astype(np.uint8) * 255
            near = cv2.erode(near, np.ones((3, 3), np.uint8), iterations=1)
            rgb = img.copy(); f = inpaint(img, near)
            m = (near > 0)[..., None]; rgb = np.where(m, f, rgb)
            dd = d.copy(); dd[near > 0] = np.nan
            dfill = inpaint(np.nan_to_num(d, nan=0.0).astype(np.float32), near)
            dd = np.where(near > 0, dfill, d)
        else:
            rgb, dd = img, d
        hi = th[k + 1] + 0.03 if k + 1 < len(th) else 1.0
        dd = np.clip(cv2.GaussianBlur(dd.astype(np.float32), (0, 0), Ws / 600), max(t - 0.03, 0), hi)
        rgba = np.dstack([rgb.astype(np.float32) * a[..., None], a * 255]).round().astype(np.uint8)
        layers.append((rgba, invz(dd).astype(np.float32)))
    np.savez(cp, n=len(layers), star=np.array(star), **{f"rgba{k}": l[0] for k, l in enumerate(layers)}, **{f"iz{k}": l[1] for k, l in enumerate(layers)})
    return layers, star

# ============================================================ curvas (Hermite, derivada contínua)
def herm(keys, t):
    """keys: [(t, v, slope|None)]. Fora dos extremos: extrapola linear pela derivada da ponta."""
    ts = [k[0] for k in keys]; vs = [k[1] for k in keys]
    def slope(i):
        if keys[i][2] is not None: return keys[i][2]
        if 0 < i < len(keys) - 1: return (vs[i + 1] - vs[i - 1]) / (ts[i + 1] - ts[i - 1])
        return 0.0
    if len(keys) == 1: return vs[0]
    if t <= ts[0]: return vs[0] + slope(0) * (t - ts[0])
    if t >= ts[-1]: return vs[-1] + slope(len(keys) - 1) * (t - ts[-1])
    i = max(j for j in range(len(ts) - 1) if ts[j] <= t)
    T = ts[i + 1] - ts[i]; s = (t - ts[i]) / T
    h00, h10, h01, h11 = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s, -2 * s**3 + 3 * s**2, s**3 - s**2
    return h00 * vs[i] + h10 * T * slope(i) + h01 * vs[i + 1] + h11 * T * slope(i + 1)

# ============================================================ câmera
def rot_to_z(d):
    d = d / np.linalg.norm(d)
    yaw = math.atan2(d[0], d[2]); c, s = math.cos(-yaw), math.sin(-yaw)
    Ry = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    d2 = Ry @ d; al = math.atan2(d2[1], d2[2]); c, s = math.cos(al), math.sin(al)
    Rx = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    return Rx @ Ry

class Scene:
    """placa + camadas + câmera. Parâmetros (Hermite no tempo absoluto):
    ax,ay âncora na placa (fração) · sx,sy onde a âncora aparece na tela (fração) · lz = ln(zoom)
    roll (graus, em torno do ponto da âncora na tela) · cx,cy,cz translação (mesma unidade da profundidade)."""
    def __init__(self, n, Ws, keys, anchor="star", seed=0):
        self.n = n; self.layers, self.star = build_plate(n, Ws)
        self.Hs, self.Ws = self.layers[0][1].shape
        self.keys = keys; self.anchor = anchor; self.seed = seed
        self.Ksrc = np.array([[FOC * self.Ws, 0, self.Ws / 2], [0, FOC * self.Ws, self.Hs / 2], [0, 0, 1.0]])
        self.Ksi = np.linalg.inv(self.Ksrc)
        gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.grid = np.stack([gx.ravel() + 0.5, gy.ravel() + 0.5, np.ones(W * H, np.float32)])

    def p(self, name, t, default=0.0):
        k = self.keys.get(name); return default if k is None else herm(k, t)

    def cam(self, t):
        if self.anchor == "star": ax, ay = self.star
        else: ax, ay = self.p("ax", t, .5), self.p("ay", t, .5)
        ax += 0.0016 * M.nz(t * 0.45, self.seed + 1); ay += 0.0012 * M.nz(t * 0.4, self.seed + 4)   # respiração
        sx, sy = self.p("sx", t, .5), self.p("sy", t, .5)
        z = math.exp(self.p("lz", t, 0.0)); roll = self.p("roll", t, 0.0) + 0.10 * M.nz(t * 0.33, self.seed + 8)
        C = np.array([self.p("cx", t), self.p("cy", t), self.p("cz", t)])
        Kout = np.array([[FOC * W * z, 0, W / 2], [0, FOC * W * z, H / 2], [0, 0, 1.0]])
        dA = self.Ksi @ np.array([ax * self.Ws, ay * self.Hs, 1.0])
        S = np.array([sx * W, sy * H])
        dS = np.linalg.inv(Kout) @ np.array([S[0], S[1], 1.0])
        R = rot_to_z(dS).T @ rot_to_z(dA)
        return dict(R=R, K=Kout, C=C, S=S, roll=math.radians(roll), z=z)

    def maps(self, c, pts=None):
        """mapa inverso tela → placa: devolve (û, w) com p = û + w·(1/Z)."""
        g = self.grid if pts is None else pts
        th = -c["roll"]; cs, sn = math.cos(th), math.sin(th); S = c["S"]
        x = g[0] - S[0]; y = g[1] - S[1]
        q = np.stack([cs * x - sn * y + S[0], sn * x + cs * y + S[1], g[2]])
        A = c["K"] @ c["R"] @ self.Ksi
        Ai = np.linalg.inv(A)
        u = Ai @ q; uh = u[:2] / u[2]
        v = Ai @ (c["K"] @ c["R"] @ c["C"])
        w = v[:2, None] - v[2] * uh
        Mp = self.Ksrc[:2, :2]; off = self.Ksrc[:2, 2:3]
        # û e w estão em coordenadas normalizadas da câmera de origem? não: A inclui Ksrc⁻¹, então já são px da placa
        return uh.astype(np.float32), w.astype(np.float32)

    def render(self, t):
        c = self.cam(t); uh, w = self.maps(c)
        out = None; still = not np.any(c["C"])
        for rgba, iz in self.layers:
            if still:
                px, py = uh[0], uh[1]
            else:
                z0 = float(np.median(iz[::16, ::16]))
                px, py = uh[0] + w[0] * z0, uh[1] + w[1] * z0
                for _ in range(2):
                    zz = cv2.remap(iz, px.reshape(H, W), py.reshape(H, W), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101).ravel()
                    px, py = uh[0] + w[0] * zz, uh[1] + w[1] * zz
            L = cv2.remap(rgba, px.reshape(H, W), py.reshape(H, W), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
            if out is None: out = L[..., :3].copy()
            else: out = L[..., :3] + out * (1 - L[..., 3:4] / 255)
        return out

    def project(self, t, pts_plate, iz):
        """plate px (2,N) com 1/Z → tela px (2,N)."""
        c = self.cam(t)
        P = np.vstack([pts_plate, np.ones((1, pts_plate.shape[1]))])
        X = (self.Ksi @ P) / iz - c["C"][:, None]
        q = c["K"] @ c["R"] @ X; q = q[:2] / q[2]
        th = c["roll"]; cs, sn = math.cos(th), math.sin(th); S = c["S"][:, None]
        d = q - S
        return np.stack([cs * d[0] - sn * d[1], sn * d[0] + cs * d[1]]) + S

    def star_screen(self, t):
        return self.project(t, np.array([[self.star[0] * self.Ws], [self.star[1] * self.Hs]]), invz(0.0))[:, 0]

    def disp(self, t, dt):
        """deslocamento máximo na tela (px) entre t-dt/2 e t+dt/2 (pontos de amostra, perto e longe)."""
        g = np.array([[W * a, H * b, 1.0] for a in (.05, .5, .95) for b in (.05, .5, .95)], np.float32).T
        best = 0.0
        izs = [float(np.median(l[1][::16, ::16])) for l in (self.layers[0], self.layers[-1])]
        c = self.cam(t); uh, w = self.maps(c, g)
        for iz in izs:
            p = np.vstack([uh[0] + w[0] * iz, uh[1] + w[1] * iz])
            a = self.project(t - dt / 2, p, iz); b = self.project(t + dt / 2, p, iz)
            best = max(best, float(np.abs(b - a).max()))
        return best

    def coverage(self, t):
        """fração da tela que amostra fora da placa (camada do fundo)."""
        c = self.cam(t); uh, w = self.maps(c)
        iz = self.layers[0][1]; z0 = float(np.median(iz[::16, ::16]))
        px, py = uh[0] + w[0] * z0, uh[1] + w[1] * z0
        out = (px < 0) | (px > self.Ws) | (py < 0) | (py > self.Hs)
        return float(out.mean())

# ============================================================ texto
class Word:
    def __init__(self, txt, t_on, t_off, size, pos, scene):
        # entra 0,06 s antes do início medido, para a 1ª letra já estar legível no instante cantado
        self.txt, self.t_on, self.t_off, self.pos, self.scene = txt, t_on - 0.06, t_off, pos, scene
        self.sz = int(round(size * H))
        f = M.font(self.sz); self.f = f
        self.sp = {ch: M.glyph_sprite(ch, self.sz) for ch in set(txt)}
        self.adv = [f.getlength(ch) for ch in txt]; self.width = sum(self.adv)
        self.xs = np.cumsum([0] + self.adv[:-1])
        self.cap = self.sz * 0.70
        self.anchor = None

    def follow(self, t):
        """deslocamento e escala que acompanham a câmera (35%) a partir de um ponto ancorado na placa."""
        sc = self.scene
        if self.anchor is None:
            c = sc.cam(self.t_on); g = np.array([[self.pos[0] * W, self.pos[0] * W + 40], [self.pos[1] * H, self.pos[1] * H], [1, 1]], np.float32)
            uh, w = sc.maps(c, g); self.iz = invz(0.45)
            self.anchor = np.vstack([uh[0] + w[0] * self.iz, uh[1] + w[1] * self.iz])
            self.q0 = sc.project(self.t_on, self.anchor, self.iz)
        q = sc.project(t, self.anchor, self.iz)
        d = (q[:, 0] - self.q0[:, 0]) * 0.35
        s = (np.linalg.norm(q[:, 1] - q[:, 0]) / max(np.linalg.norm(self.q0[:, 1] - self.q0[:, 0]), 1e-6)) ** 0.35
        return d, s

    def draw(self, t, canvas):
        u = t - self.t_on
        if u < 0 or t > self.t_off: return False
        d, s_cam = self.follow(t)
        s_w = s_cam * (1 + 0.022 * u)                             # escala lenta contínua
        cx = self.pos[0] * W + d[0] + 7.0 * u; cy = self.pos[1] * H + d[1] - 2.0 * u
        n = len(self.txt); out_u = self.t_off - t
        for i, ch in enumerate(self.txt):
            ui = u - 0.04 * i
            if ui <= 0: continue
            k = 1 - (1 - min(ui / 0.42, 1)) ** 3                  # ease-out cúbico (sem degrau)
            al = min(ui / 0.13, 1); al = al * al * (3 - 2 * al)
            oy = (1 - k) * 0.20 * self.sz; sc = 1 + 0.10 * (1 - k)
            oe = out_u - 0.012 * (n - 1 - i)                       # saída da direita p/ esquerda, suave
            if oe < 0.38:
                e = 1 - max(oe, 0) / 0.38; e = e * e * (3 - 2 * e)
                al *= 1 - e; oy -= 0.06 * self.sz * e; sc *= 1 + 0.03 * e
            if al <= 0.003: continue
            spr, ax, ay = self.sp[ch]
            lx = (self.xs[i] + self.adv[i] / 2 - self.width / 2) * s_w
            px, py = cx + lx, cy + oy * s_w
            Mx = M.sprite_M(ax + self.adv[i] / 2, ay - self.cap / 2, px, py, sc * s_w, 0.0, 1.0)
            M.place(spr, Mx, canvas, 1.0, al)
        return 0 <= u < 0.75 or out_u < 0.5

# ============================================================ roteiro do trecho
L1, L2 = math.log(1.0), None
def build():
    ln = math.log
    S = {}
    # 1 · P03 caminho: dolly pela estrada, sobe e fecha na estrela (match com P01 em 96,5)
    S["P03"] = Scene(3, 2560, dict(
        sx=[(94.9, .79, 0.0), (95.6, .77, None), (96.5, .5, 0.0)],
        sy=[(94.9, .09, 0.0), (95.6, .11, None), (96.5, .29, 0.0)],
        lz=[(94.9, ln(1.25), .04), (95.75, ln(1.33), .15), (96.5, ln(3.2), 1.2)],
        cz=[(94.9, 0.0, .20), (96.5, .30, .15)], cy=[(94.9, 0.0, 0.0), (96.5, -.03, 0.0)]), seed=3)
    # 2 · P01 estrela em detalhe: push-in que desacelera; depois inclina para baixo (o céu sobe)
    S["P01"] = Scene(1, 1920, dict(
        sx=[(96.5, .5, 0.0), (99.5, .5, 0.0)],
        sy=[(96.5, .29, 0.0), (98.5, .26, -.04), (99.5, .02, -.35)],
        lz=[(96.5, ln(1.1), 1.2), (97.1, .40, .2), (99.5, .58, .05)],
        cz=[(96.5, 0.0, .06), (99.95, .15, .03)]), seed=1)
    # 3 · P02 galhos em contra-plongée: continua descendo, desacelera, e acelera o chicote para a direita
    S["P02"] = Scene(2, 1920, dict(
        sx=[(99.1, .76, -.01), (101.6, .72, -.03), (102.55, .30, -.94)],
        sy=[(99.1, .78, -.35), (101.7, .23, -.03), (102.6, .21, -.01)],
        lz=[(99.1, .47, .02), (102.6, .50, 0.0)],
        cy=[(99.1, 0.0, -.04), (102.6, -.08, -.02)], cz=[(99.1, 0.0, .03), (102.6, .06, .01)]), anchor="center", seed=2)
    # 4 · P04 Belém de perto: o chicote desacelera, grua sobe, e fecha girando na estrela (match com P06 em 106,55)
    S["P04"] = Scene(4, 2560, dict(
        sx=[(102.55, 1.03, -.94), (103.3, .80, -.04), (105.5, .76, -.03), (106.55, .72, 0.0)],
        sy=[(102.55, -.04, 0.0), (104.0, -.02, None), (105.4, .05, None), (106.55, .20, .05)],
        lz=[(102.55, ln(1.55), 0.0), (105.6, .46, .05), (106.55, ln(2.6), .8)],
        cy=[(102.55, 0.0, 0.0), (103.4, -.02, -.05), (106.55, -.12, -.03)], cz=[(102.55, 0.0, .02)],
        roll=[(102.55, 0.0, 0.0), (106.0, 0.0, 0.0), (106.55, 4.0, 15.0)]), seed=4)
    # 5 · P06 roda dourada: push-in que desacelera, o giro assenta; depois inclina para baixo (chicote vertical)
    S["P06"] = Scene(6, 1920, dict(
        sx=[(106.55, .72, 0.0), (110.0, .70, None), (110.6, .70, 0.0)],
        sy=[(106.55, .20, 0.0), (109.6, .22, 0.0), (110.6, -.12, -.9)],
        lz=[(106.55, ln(1.6), .8), (107.15, ln(1.6) + .20, .10), (110.6, ln(1.6) + .30, .03)],
        roll=[(106.55, -3.0, 15.0), (107.1, 0.0, 0.0)], cz=[(106.55, 0.0, .05)]), seed=6)
    # 6 · P05 vista alta: o vertical desacelera e vira deriva lateral (dolly) rumo à cidade
    S["P05"] = Scene(5, 1920, dict(
        sx=[(110.6, .5, 0.0), (111.4, .48, -.04), (116.4, .17, -.06)],
        sy=[(110.6, .78, -.9), (111.3, .52, -.06), (116.4, .44, -.01)],
        lz=[(110.6, .47, 0.0), (111.6, .48, .02), (116.4, ln(1.85), .03)],
        cx=[(110.6, 0.0, 0.0), (111.6, .01, .02), (116.4, .10, .02)]), anchor="center", seed=5)
    # trechos (cena, t_in, t_out) e transições (tipo, t_troca, A, B)
    segs = [("P03", 0, 96.5), ("P01", 96.5, 99.5), ("P02", 99.5, 102.55), ("P04", 102.55, 106.55), ("P06", 106.55, 110.6), ("P05", 110.6, 999)]
    trans = [("estrela", 96.5, "P03", "P01"), ("tinta", 99.5, "P01", "P02"), ("chicote_h", 102.55, "P02", "P04"),
             ("estrela_giro", 106.55, "P04", "P06"), ("chicote_v", 110.6, "P06", "P05")]
    pw = json.load(open(WORDS, encoding="utf8"))
    t_of = {w["id"]: w["t_inicio"] for w in pw["palavras"]}
    words = [Word("NASCEU", t_of["NASCEU_1"], 99.15, .17, (.50, .76), S["P01"]),
             Word("MENINO", t_of["MENINO"], 105.4, .13, (.33, .76), S["P04"]),
             Word("NASCEU", t_of["NASCEU_2"], 109.1, .17, (.40, .76), S["P06"]),
             Word("SALVADOR", t_of["SALVADOR"], 113.75, .12, (.47, .80), S["P05"]),
             Word("BELÉM", t_of["BELEM"], 116.25, .16, (.40, .80), S["P05"])]
    hits = [(t_of["NASCEU_1"], 1.0), (t_of["MENINO"], .30), (t_of["NASCEU_2"], 1.0), (t_of["SALVADOR"], .30), (t_of["BELEM"], .45)]
    return S, segs, trans, words, hits

# ============================================================ quadro
def ink_noise(seed=11):
    rng = np.random.default_rng(seed); n = np.zeros((H * 2, W), np.float32)
    for sc, wgt in ((60, .6), (24, .3), (10, .1)):
        g = cv2.GaussianBlur(rng.random((H * 2 // sc + 3, W // sc + 3)).astype(np.float32), (0, 0), 1.3)
        n += cv2.resize(g, (W, H * 2), interpolation=cv2.INTER_CUBIC) * wgt
    n = (n - n.min()) / (n.max() - n.min()); return n

XX, YY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def sstep(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

class Clip:
    def __init__(self):
        self.S, self.segs, self.trans, self.words, self.hits = build()
        self.noise = ink_noise()
        self.hatch = (0.78 + 0.22 * np.sin((XX + YY) * 0.9)).astype(np.float32)[..., None]
        self.seal = M.glyph_sprite("ENSAIO", 40)[0]

    def scene_at(self, t):
        return next(s for s in self.segs if s[1] <= t < s[2])[0]

    def mix(self, t):
        """lista [(cena, peso)] + máscara opcional para o quadro-subamostra em t."""
        for kind, ts, A, B in self.trans:
            if kind == "tinta":
                a, b = ts - 0.40, ts + 0.45
                if a <= t < b:
                    pr = (t - a) / (b - a); pr = 0.5 - 0.5 * math.cos(math.pi * pr)
                    return ("tinta", A, B, pr, t)
            else:
                hw = 0.075
                if ts - hw <= t < ts + hw:
                    wgt = sstep((t - ts + hw) / (2 * hw)); return ("xf", A, B, float(wgt), t)
        return ("one", self.scene_at(t))

    def render_sub(self, t):
        m = self.mix(t)
        if m[0] == "one": return self.S[m[1]].render(t)
        if m[0] == "xf":
            _, A, B, wgt, _ = m
            if wgt <= 0.001: return self.S[A].render(t)
            if wgt >= 0.999: return self.S[B].render(t)
            return self.S[A].render(t) * (1 - wgt) + self.S[B].render(t) * wgt
        _, A, B, pr, _ = m
        ia, ib = self.S[A].render(t), self.S[B].render(t)
        scroll = (t - 99.0) * 190.0                                  # a mancha sobe junto com a imagem
        off = int(scroll) % H; nz = self.noise[off:off + H]
        sv = (1.0 - YY / H) + (nz - 0.5) * 0.40                        # nasce embaixo, borda orgânica
        front = -0.25 + pr * 1.55
        v = front - sv
        msk = sstep(v / 0.035 + 0.5)[..., None]
        rim = np.exp(-((v + 0.010) / 0.010) ** 2)[..., None]               # filete de ouro
        sh = np.exp(-((v + 0.030) / 0.020) ** 2)[..., None] * 0.45         # sombra de tinta à frente
        out = ib * msk + ia * (1 - msk)
        out = out * (1 - sh) + M.INK * sh
        return out * (1 - 0.85 * rim) + GOLD * 1.05 * 0.85 * rim

    def star_xy(self, t):
        m = self.mix(t)
        if m[0] == "one": return self.S[m[1]].star_screen(t)
        a = self.S[m[1]].star_screen(t); b = self.S[m[2]].star_screen(t); w = m[3]
        return a * (1 - w) + b * w

    def n_sub(self, t):
        sh = 0.5 / FPS
        m = self.mix(t); names = [m[1]] if m[0] == "one" else [m[1], m[2]]
        d = max(self.S[nm].disp(t, sh) for nm in names)
        n = int(np.clip(math.ceil(d / 1.0), 1, 40))
        if any(w.t_on - 0.05 <= t <= w.t_on + 0.8 or w.t_off - 0.6 <= t <= w.t_off for w in self.words): n = max(n, 8)
        if m[0] == "tinta": n = max(n, 6)
        return n, d

    def extra_blur(self, img, t):
        for kind, ts, A, B in self.trans:
            a = math.exp(-((t - ts) / 0.085) ** 2)
            if a < 0.02: continue
            if kind in ("chicote_h", "chicote_v"):
                L = int(round(110 * a)) | 1
                if L > 2:
                    k = np.ones((1, L), np.float32) / L
                    img = cv2.filter2D(img, -1, k if kind == "chicote_h" else k.T, borderType=cv2.BORDER_REFLECT)
            elif kind.startswith("estrela"):
                c = tuple(float(v) for v in self.star_xy(t)); K = int(6 + 26 * a); acc = np.zeros_like(img)
                for j in range(K):
                    f = j / (K - 1)
                    rot = (4.0 * a * (f - .5)) if kind == "estrela_giro" else 0.0
                    Mx = cv2.getRotationMatrix2D(c, rot, 1 + 0.09 * a * f)
                    acc += cv2.warpAffine(img, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
                img = acc / K
        return img

    def env(self, t):
        e = 0.0
        for th, k in self.hits:
            d = t - th
            if d >= -0.04: e += k * min(1.0, (d + 0.04) / 0.08) * math.exp(-max(d, 0) / 0.45)
        return min(e, 1.3)

    def frame(self, fi, info=None):
        t = T0 + fi / FPS
        n, dmax = self.n_sub(t)
        acc = np.zeros((H, W, 3), np.float32); tx = np.zeros((H, W, 4), np.float32)
        for j in range(n):
            ts = t + ((j + 0.5) / n - 0.5) * (0.5 / FPS)
            acc += self.render_sub(ts)
            cv = np.zeros((H, W, 4), np.float32)
            for w in self.words: w.draw(ts, cv)
            tx += cv
        img = acc / n; tx /= n
        img = self.extra_blur(img, t)
        # luz: bloom da gravura + pulso da estrela + clarão dourado suave (sem lavar)
        e = self.env(t)
        lum = img.mean(2)
        bp = np.clip((lum - 150) / 105, 0, 1)[..., None] * img
        b1 = cv2.GaussianBlur(bp, (0, 0), 5); b2 = cv2.GaussianBlur(bp, (0, 0), 22)
        img = img + (b1 * 0.18 + b2 * 0.22) * (1 + 2.2 * e)
        sx, sy = self.star_xy(t); r2 = (XX - sx) ** 2 + (YY - sy) ** 2
        img = img + GOLD * (np.exp(-r2 / (2 * (0.34 * W) ** 2)) * 0.10 * e)[..., None] + GOLDW * (np.exp(-r2 / (2 * (0.035 * W) ** 2)) * 0.6 * e)[..., None]
        # texto por cima
        img = tx[..., :3] + img * (1 - tx[..., 3:4] / 255)
        rng = np.random.default_rng(700 + fi)
        img = img + look.grain(H, W, rng, amount=4.0, dust=0.0002)[..., None] * 0.5
        sh, sw = self.seal.shape[:2]; c2 = np.zeros((H, W, 4), np.float32); s_ = .5
        M.place(self.seal, np.array([[s_, 0, 14], [0, s_, H - sh * s_ - 7]], np.float32), c2, 1.0, .55)
        img = c2[..., :3] + img * (1 - c2[..., 3:4] / 255)
        if info is not None: info.update(n=n, disp=dmax, env=e)
        return np.clip(img, 0, 255).astype(np.uint8)

# ============================================================ principal
def seg_job(args):
    f0, f1, out = args
    cv2.setNumThreads(1)
    C = Clip()
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(f0, f1): pr.stdin.write(C.frame(fi).tobytes())
    pr.stdin.close(); pr.wait(); return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out"); ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--stills"); ap.add_argument("--times", default=""); ap.add_argument("--frames", default="")
    ap.add_argument("--diag", action="store_true"); ap.add_argument("--prep", action="store_true")
    a = ap.parse_args()
    nf = int(round((T1 - T0) * FPS))
    if a.prep:
        for n, ws in ((3, 2560), (1, 1920), (2, 1920), (4, 2560), (6, 1920), (5, 1920)):
            T = time.time(); L, st = build_plate(n, ws); print(n, len(L), st, f"{time.time() - T:.1f}s", flush=True)
        return
    if a.diag:
        C = Clip()
        for fi in range(nf):
            t = T0 + fi / FPS; n, d = C.n_sub(t); m = C.mix(t)
            names = [m[1]] if m[0] == "one" else [m[1], m[2]]
            cov = max(C.S[x].coverage(t) for x in names)
            st = C.star_xy(t)
            print(f"{t:7.3f} {m[0]:5s} {'/'.join(names):8s} n={n:2d} disp={d:6.1f} cov={cov:.4f} star=({st[0]:6.1f},{st[1]:6.1f})")
        return
    if a.stills:
        C = Clip(); Path(a.stills).mkdir(parents=True, exist_ok=True)
        fis = [int(round((float(x) - T0) * FPS)) for x in a.times.split(",") if x]
        if a.frames: f0, f1, st = [int(v) for v in a.frames.split(":")]; fis += list(range(f0, f1, st))
        for fi in fis:
            Image.fromarray(C.frame(fi)).save(f"{a.stills}/f{fi:04d}_{T0 + fi / FPS:07.3f}.png")
        return
    out = Path(a.out).resolve(); tmp = out.parent / (out.stem + "_seg"); tmp.mkdir(parents=True, exist_ok=True)
    nseg = a.workers * 3; step = math.ceil(nf / nseg)
    jobs = [(f, min(f + step, nf), str(tmp / f"seg{i:03d}.mp4")) for i, f in enumerate(range(0, nf, step))]
    import multiprocessing as mp; T = time.time()
    with mp.Pool(a.workers) as pool:
        for i, _ in enumerate(pool.imap_unordered(seg_job, jobs)):
            print(f"segmento {i + 1}/{len(jobs)} · {time.time() - T:.0f}s", flush=True)
    lst = tmp / "lista.txt"; lst.write_text("".join(f"file '{Path(j[2]).resolve().as_posix()}'\n" for j in jobs))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-ss", f"{T0}", "-t", f"{T1 - T0}", "-i", str(AUDIO),
           "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)]
    subprocess.run(cmd, check=True)
    for j in jobs: Path(j[2]).unlink()
    lst.unlink()
    try: tmp.rmdir()
    except OSError: pass
    print("ok", out, f"{time.time() - T:.0f}s")

if __name__ == "__main__":
    main()
