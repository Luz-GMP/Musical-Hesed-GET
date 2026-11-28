"""MM-07 · Nasceu em Belém · PRÉVIA DA MÚSICA INTEIRA v01 (ENSAIO). LOCAL (_isaac/), não vai para o repo.

Estende o método da prévia de cena v02 (mm07_cena_v02.py, aprovada pelo Isaac como linguagem) à faixa inteira:
câmera 2.5D por camadas de profundidade, obturador 180°, curvas Hermite com velocidade contínua entre planos,
trocas escondidas (estrela, giro, chicote, tinta, luz), palavras só da letra no tempo medido da voz.
O trecho 94,9–116,4 s reaproveita as mesmas câmeras da v02.

Fonte da verdade dos tempos: _isaac/edicao/MM07_marcadores_v02.json (palavras, seções, planos, transições).

Uso:
  python _isaac/scripts/mm07_musica_v01.py --prep [--q 0.5]          (camadas das placas)
  python _isaac/scripts/mm07_musica_v01.py --diag > diag.txt          (subquadros, cobertura, estrela, velocidade)
  python _isaac/scripts/mm07_musica_v01.py --stills pasta --times 10,20 | --frames 0:300:3
  python _isaac/scripts/mm07_musica_v01.py --out arquivo.mp4 [--audio] [--q 0.5] [--workers 8] [--t0 --t1]
  1080p (só depois da aprovação):  ... --q 1.0 --workers 4 --out ..._1080p.mp4
"""
import argparse, json, math, subprocess, sys, time
from pathlib import Path
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import mm07 as M, look
import mm07_cena_v02 as V

ROOT = M.ROOT
MK = ROOT / "_isaac/edicao/MM07_marcadores_v02.json"
AUDIO = M.AUDIO
BABY = ROOT / "_isaac/work/baby_last.png"
KITCHEN = ROOT / "storyboards/MM-03/cozinha-noturna-v03-01/MM03-Q01.png"
FPS = 30
DUR = 336.155
NF = int(math.floor(DUR * FPS))            # 10084 quadros
GOLD, GOLDW, INK, PAPER = V.GOLD, V.GOLDW, M.INK, look.PAPER
Q = 0.5; W = H = 0; XX = YY = None; GRID = None

def configure(q):
    global Q, W, H, XX, YY, GRID
    Q = q; W, H = int(1920 * q), int(1080 * q); V.W, V.H = W, H
    XX, YY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    GRID = np.stack([gx.ravel() + 0.5, gy.ravel() + 0.5, np.ones(W * H, np.float32)])

def pw(base): return int(min(3840, round(base * Q * 2)))
def sstep(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def kf(keys, t): return M.kf(keys, t)
ln = math.log

# ============================================================ planos
_STAR = {}
class Shot(V.Scene):
    """placa em camadas (lazy: só carrega as camadas quando o plano é renderizado; libera depois)."""
    def __init__(self, n, Ws, keys, anchor="star", seed=0):
        self.n, self._ws, self.keys, self.anchor, self.seed = n, pw(Ws), keys, anchor, seed
        self._L = None; self.flat = False; self._star_fix = None
        self.Ws = self._ws; self.Hs = int(round(self._ws * 2160 / 3840))
        self.Ksrc = np.array([[V.FOC * self.Ws, 0, self.Ws / 2], [0, V.FOC * self.Ws, self.Hs / 2], [0, 0, 1.0]])
        self.Ksi = np.linalg.inv(self.Ksrc)
    @property
    def layers(self):
        if self._L is None:
            self._L, st = V.build_plate(self.n, self._ws)
            if self._star_fix is None: _STAR[(self.n, self._ws)] = st
        return self._L
    def free(self): self._L = None
    grid = property(lambda s: GRID)
    @property
    def star(self):
        if self._star_fix is not None: return self._star_fix
        k = (self.n, self._ws)
        if k not in _STAR:
            cp = V.CACHE / f"P0{self.n}_{self._ws}.npz"
            if cp.exists(): _STAR[k] = tuple(float(v) for v in np.load(cp)["star"])
            else: self.layers
        return _STAR[k]

class Flat:
    """imagem realista parada (bebê na entrada, cozinha na saída): zoom lento, sem paralaxe."""
    flat = True
    def __init__(self, kind, zk):
        self.kind, self.zk = kind, zk; self.img = None
    def _prep(self):
        if self.img is not None: return
        S = 1.12                                                   # margem para o zoom
        w2, h2 = int(W * S), int(H * S)
        if self.kind == "baby":
            a = np.asarray(Image.open(BABY).convert("RGB"), np.float32)
            self.img = cv2.resize(look.cover(a, w2, h2), (w2, h2), interpolation=cv2.INTER_AREA)
        else:
            a = np.asarray(Image.open(KITCHEN).convert("RGB"), np.float32)
            bg = look.cover(a, w2, h2); bg = cv2.GaussianBlur(bg, (0, 0), w2 / 60) * 0.55    # extensão desfocada
            fh = int(round(w2 * a.shape[0] / a.shape[1]))
            fg = cv2.resize(a, (w2, fh), interpolation=cv2.INTER_CUBIC)
            y0 = (h2 - fh) // 2; m = np.ones((fh, 1, 1), np.float32)
            f = 0.06 * fh; yy = np.arange(fh, dtype=np.float32)[:, None, None]
            m = sstep(np.minimum(yy, fh - 1 - yy) / f)
            bg[y0:y0 + fh] = fg * m + bg[y0:y0 + fh] * (1 - m)
            self.img = bg
        self.S = S
    def free(self): self.img = None
    def render(self, t):
        self._prep(); z = kf(self.zk, t) / self.S
        h2, w2 = self.img.shape[:2]
        Mx = np.array([[z, 0, W / 2 - z * w2 / 2], [0, z, H / 2 - z * h2 / 2]], np.float32)
        return cv2.warpAffine(self.img, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    def star_screen(self, t): return np.array([W * 0.5, H * 0.25])
    def disp(self, t, dt): return abs(kf(self.zk, t + dt / 2) - kf(self.zk, t - dt / 2)) * W * 0.5
    def coverage(self, t): return 0.0

# ============================================================ palavras
class Word(V.Word):
    """palavra da v02 + (a) o acompanhamento da câmera para no fim do plano (não extrapola em outro plano);
    (b) deslocamento fixo calculado uma vez para que a palavra inteira fique dentro da tela durante toda a permanência."""
    def __init__(self, wid, txt, t_on, t_off, size, pos, scene, t_end):
        super().__init__(txt, t_on, t_off, size, pos, scene); self.wid = wid; self.t_end = t_end; self.t_voz = t_on
        self.fit = None
    def _raw(self, t): return super().follow(min(t, self.t_end + 0.25))
    def follow(self, t):
        if self.fit is None:
            self.fit = np.zeros(2)
            xs, ys = [], []
            for tt in np.linspace(self.t_on, self.t_off, 14):
                d, s = self._raw(tt); u = tt - self.t_on; sw = s * (1 + 0.022 * u)
                cx = self.pos[0] * W + d[0] + 7.0 * u; cy = self.pos[1] * H + d[1] - 2.0 * u
                xs += [cx - self.width * sw / 2 * 1.04, cx + self.width * sw / 2 * 1.04]; ys += [cy + self.sz * 0.45 * sw]
            lo, hi = 0.05 * W, 0.95 * W
            if max(xs) - min(xs) > hi - lo: self.fit[0] = W / 2 - (max(xs) + min(xs)) / 2
            elif min(xs) < lo: self.fit[0] = lo - min(xs)
            elif max(xs) > hi: self.fit[0] = hi - max(xs)
            if max(ys) > 0.93 * H: self.fit[1] = 0.93 * H - max(ys)
        d, s = self._raw(t)
        return d + self.fit, s

# ============================================================ quadro
class Clip:
    def __init__(self, plan):
        self.S, self.segs, self.trans, self.words, self.hits, self.goldk = plan
        rng = np.random.default_rng(11); n = np.zeros((H * 2, W), np.float32)
        for sc, wg in ((60, .6), (24, .3), (10, .1)):
            sc = max(2, int(sc * Q * 2))
            g = cv2.GaussianBlur(rng.random((H * 2 // sc + 3, W // sc + 3)).astype(np.float32), (0, 0), 1.3)
            n += cv2.resize(g, (W, H * 2), interpolation=cv2.INTER_CUBIC) * wg
        self.noise = (n - n.min()) / (n.max() - n.min())
        self.seal = M.glyph_sprite("ENSAIO", 40)[0]; self._band = None

    def scene_at(self, t):
        for s in self.segs:
            if s[1] <= t < s[2]: return s[0]
        return self.segs[-1][0] if t >= self.segs[-1][1] else self.segs[0][0]

    def mix(self, t):
        for tr in self.trans:
            kind, ts, A, B = tr[:4]
            if kind in ("tinta", "tinta_desce"):
                a, b = ts - 0.40, ts + 0.45
                if a <= t < b:
                    pr = (t - a) / (b - a); return ("tinta", A, B, 0.5 - 0.5 * math.cos(math.pi * pr), t, ts, kind)
            elif kind == "pagina":
                d = tr[4] if len(tr) > 4 else 2.0
                a, b = ts - d / 2, ts + d / 2
                if a <= t < b: return ("pagina", A, B, (t - a) / (b - a), t, ts, kind)
            elif kind in ("luz", "xf_lento"):
                hw = 0.16 if kind == "luz" else 0.30
                if ts - hw <= t < ts + hw: return ("xf", A, B, float(sstep((t - ts + hw) / (2 * hw))), t)
            else:
                hw = 0.17 if self._to8(tr) else 0.075             # entrada no P08 (céu dourado): fusão mais longa
                if ts - hw <= t < ts + hw: return ("xf", A, B, float(sstep((t - ts + hw) / (2 * hw))), t)
        return ("one", self.scene_at(t))

    def _to8(self, tr):
        return tr[0].startswith("estrela") and getattr(self.S[tr[3]], "n", 0) == 8

    def render_sub(self, t):
        m = self.mix(t)
        if m[0] == "one": return self.S[m[1]].render(t)
        if m[0] == "xf":
            _, A, B, wgt, _ = m
            if wgt <= 0.001: return self.S[A].render(t)
            if wgt >= 0.999: return self.S[B].render(t)
            return self.S[A].render(t) * (1 - wgt) + self.S[B].render(t) * wgt
        if m[0] == "tinta":
            _, A, B, pr, _, ts, kind = m
            ia, ib = self.S[A].render(t), self.S[B].render(t)
            off = int((t - ts) * 190.0 * Q * 2) % H; nz = self.noise[off:off + H]
            base = (1.0 - YY / H) if kind == "tinta" else (YY / H)
            sv = base + (nz - 0.5) * 0.40
            v = (-0.25 + pr * 1.55) - sv
            msk = sstep(v / 0.035 + 0.5)[..., None]
            rim = np.exp(-((v + 0.010) / 0.010) ** 2)[..., None]
            sh = np.exp(-((v + 0.030) / 0.020) ** 2)[..., None] * 0.45
            out = ib * msk + ia * (1 - msk); out = out * (1 - sh) + INK * sh
            return out * (1 - 0.85 * rim) + GOLD * 1.05 * 0.85 * rim
        # página: a folha vira da direita para a esquerda, em diagonal; o verso é papel creme sombreado pela curvatura
        _, A, B, p, _, ts, kind = m
        ia, ib = self.S[A].render(t), self.S[B].render(t)
        e = sstep(p) * 0.7 + p * 0.3
        ang = math.radians(-24); ux, uy = math.cos(ang), math.sin(ang)
        s = ((XX - W / 2) * ux + (YY - H / 2) * uy) / W + 0.5             # 0 esquerda → 1 direita (inclinado)
        s = s + (self.noise[:H] - 0.5) * 0.012
        f = 1.30 - 1.75 * e                                                 # posição da dobra
        bw = 0.02 + 0.15 * math.sin(math.pi * min(max(p, 0), 1))           # largura do verso da folha
        new = sstep((s - f) / 0.003 + 0.5)[..., None]
        back = (sstep((s - (f - bw)) / 0.003 + 0.5)[..., None]) * (1 - new)
        u = np.clip((f - s) / max(bw, 1e-3), 0, 1)[..., None]               # 0 na dobra → 1 na borda solta
        g = look.gray(ia)[..., None] / 255
        shade = 0.50 + 0.38 * np.sqrt(u) - 0.10 * u * u                    # curvatura: escuro na dobra
        paper = PAPER * shade * (0.90 + 0.10 * g)
        sh = np.exp(-np.clip(s - f, 0, None) / 0.05)[..., None] * 0.60 * new        # sombra da folha sobre o que é revelado
        sh2 = np.exp(-np.clip((f - bw) - s, 0, None) / 0.025)[..., None] * 0.40 * (1 - new - back)
        out = ib * (1 - sh) + INK * sh * (0.0 if self.S[B].flat else 1.0) + ib * sh * (1.0 if self.S[B].flat else 0.0) * 0.45
        out = out * new + paper * back + (ia * (1 - sh2) + INK * sh2) * (1 - new - back)
        keep = back + (new if self.S[B].flat else 0) + ((1 - new - back) if self.S[A].flat else 0)   # papel e imagem realista: sem ouro/brilho
        self._band = self._band + keep if self._band is not None else keep
        return out

    def star_xy(self, t):
        m = self.mix(t)
        if m[0] == "one": return self.S[m[1]].star_screen(t)
        a = self.S[m[1]].star_screen(t); b = self.S[m[2]].star_screen(t); w = m[3]
        return a * (1 - w) + b * w

    def n_sub(self, t):
        sh = 0.5 / FPS; m = self.mix(t); names = [m[1]] if m[0] == "one" else [m[1], m[2]]
        d = max(self.S[nm].disp(t, sh) for nm in names) * (0.5 / Q)        # px em 960×540
        n = int(np.clip(math.ceil(d / 1.0), 1, 40))
        if any(w.t_on - 0.05 <= t <= w.t_on + 0.8 or w.t_off - 0.6 <= t <= w.t_off for w in self.words): n = max(n, 8)
        if m[0] in ("tinta", "pagina"): n = max(n, 6)
        return n, d

    def extra_blur(self, img, t):
        for tr in self.trans:
            kind, ts = tr[0], tr[1]
            a = math.exp(-((t - ts) / (0.14 if self._to8(tr) else 0.085)) ** 2)
            if a < 0.02: continue
            if kind in ("chicote_h", "chicote_v", "chicote_v_sobe"):
                L = int(round(110 * a * Q * 2)) | 1
                if L > 2:
                    k = np.ones((1, L), np.float32) / L
                    img = cv2.filter2D(img, -1, k if kind == "chicote_h" else k.T, borderType=cv2.BORDER_REFLECT)
            elif kind.startswith("estrela"):
                c = tuple(float(v) for v in self.star_xy(t)); K = int(6 + 26 * a); acc = np.zeros_like(img)
                sgn = tr[4] if len(tr) > 4 else 1.0
                for j in range(K):
                    f = j / (K - 1)
                    rot = (4.0 * a * (f - .5) * sgn) if kind == "estrela_giro" else 0.0
                    Mx = cv2.getRotationMatrix2D(c, rot, 1 + 0.09 * a * f)
                    acc += cv2.warpAffine(img, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
                img = acc / K
        return img

    def env(self, t):
        e = 0.0
        for th, k in self.hits:
            d = t - th
            if -0.04 <= d < 3.0: e += k * min(1.0, (d + 0.04) / 0.08) * math.exp(-max(d, 0) / 0.45)
        return min(e, 1.3)

    def gold(self, img, t, star):
        """céu dourado: escala da gravura puxada para o ouro, mais forte em volta da estrela; o escuro continua azul."""
        g = kf(self.goldk, t)
        m = self.mix(t)                                                    # P08 já é dourado: menos tratamento (evita bege lavado)
        fac = lambda nm: 0.35 if getattr(self.S[nm], "n", 0) == 8 else 1.0
        g *= fac(m[1]) if m[0] == "one" else fac(m[1]) * (1 - m[3]) + fac(m[2]) * m[3]
        if g < 0.01: return img
        a = img / 255; lum = a @ np.array([.3, .5, .2], np.float32)
        l = np.clip(lum * 1.25, 0, 1)[..., None]
        t1 = np.clip(l / 0.45, 0, 1); t2 = np.clip((l - 0.45) / 0.3, 0, 1); t3 = np.clip((l - 0.75) / 0.25, 0, 1)
        c = np.array([20, 30, 70], np.float32) / 255 * (1 - t1) + np.array([168, 112, 42], np.float32) / 255 * t1
        c = c * (1 - t2) + np.array([240, 190, 95], np.float32) / 255 * t2
        c = c * (1 - t3) + np.array([255, 240, 212], np.float32) / 255 * t3
        r2 = (XX - star[0]) ** 2 + (YY - star[1]) ** 2
        wgt = g * (0.30 + 0.70 * np.exp(-r2 / (2 * (0.40 * W) ** 2)))[..., None]
        return (a * (1 - wgt) + (c * 0.78 + a * 0.22) * wgt) * 255

    def frame(self, fi, info=None, impact=0.0):
        t = fi / FPS
        n, dmax = self.n_sub(t)
        acc = np.zeros((H, W, 3), np.float32); tx = np.zeros((H, W, 4), np.float32); self._band = None
        for j in range(n):
            ts = t + ((j + 0.5) / n - 0.5) * (0.5 / FPS)
            acc += self.render_sub(ts)
            cv = np.zeros((H, W, 4), np.float32)
            for w in self.words: w.draw(ts, cv)
            tx += cv
        img = acc / n; tx /= n
        img = self.extra_blur(img, t)
        star = self.star_xy(t)
        m = self.mix(t); flat = all(self.S[x].flat for x in ([m[1]] if m[0] == "one" else [m[1], m[2]]))
        band = None if self._band is None else np.clip(self._band / n, 0, 1)   # verso da página e imagem realista: sem ouro/brilho
        if not flat:
            raw = img
            img = self.gold(img, t, star)
            e = self.env(t); lum = img.mean(2)
            bp = np.clip((lum - 150) / 105, 0, 1)[..., None] * img
            if band is not None: bp = bp * (1 - band)
            b1 = cv2.GaussianBlur(bp, (0, 0), 5 * Q * 2); b2 = cv2.GaussianBlur(bp, (0, 0), 22 * Q * 2)
            img = img + (b1 * 0.18 + b2 * 0.22) * (1 + 2.2 * e)
            sx, sy = star; r2 = (XX - sx) ** 2 + (YY - sy) ** 2
            img = img + GOLD * (np.exp(-r2 / (2 * (0.34 * W) ** 2)) * 0.10 * e)[..., None] + GOLDW * (np.exp(-r2 / (2 * (0.035 * W) ** 2)) * 0.6 * e)[..., None]
            if band is not None: img = img * (1 - band) + raw * band
        else: e = 0.0
        if impact > 0:                                                      # quadro em negativo (tinta ↔ papel)
            g = look.gray(np.clip(img, 0, 255)) / 255
            neg = look.tint(np.clip(1 - g, 0, 1), INK, PAPER)
            img = img * (1 - impact) + neg * impact
        img = tx[..., :3] + img * (1 - tx[..., 3:4] / 255)
        rng = np.random.default_rng(700 + fi)
        img = img + look.grain(H, W, rng, amount=4.0, dust=0.0002)[..., None] * 0.5
        sh, sw = self.seal.shape[:2]; c2 = np.zeros((H, W, 4), np.float32); s_ = .5 * Q * 2
        M.place(self.seal, np.array([[s_, 0, 14 * Q * 2], [0, s_, H - sh * s_ - 7 * Q * 2]], np.float32), c2, 1.0, .55)
        img = c2[..., :3] + img * (1 - c2[..., 3:4] / 255)
        if info is not None: info.update(n=n, disp=dmax, env=e, star=star, mix=m[0])
        return np.clip(img, 0, 255).astype(np.uint8)

    def release(self, t):
        """libera camadas de planos que já passaram (memória por processo)."""
        for nm, a, b in self.segs:
            if b < t - 1.0 and not any(s[0] == nm and s[2] >= t - 1.0 for s in self.segs): self.S[nm].free()

def cov_coarse(sc, t):
    """fração (grade 48×27) da tela que amostra fora da placa, nas camadas de fundo e da frente."""
    if sc.flat: return 0.0
    gy, gx = np.mgrid[0:27, 0:48].astype(np.float32)
    g = np.stack([(gx.ravel() + .5) * W / 48, (gy.ravel() + .5) * H / 27, np.ones(48 * 27, np.float32)])
    c = sc.cam(t); uh, w = sc.maps(c, g); worst = 0.0
    for d in (0.0, 1.0):
        iz = V.invz(d); px, py = uh[0] + w[0] * iz, uh[1] + w[1] * iz
        worst = max(worst, float(((px < 0) | (px > sc.Ws) | (py < 0) | (py > sc.Hs)).mean()))
    return worst

# ============================================================ roteiro (gerado em mm07_plano.py)
from mm07_plano import build

def impact_of(mk, fi):
    imp = mk.get("impact_frame")
    if not imp: return 0.0
    t = fi / FPS; d = t - imp["t"]
    if -0.5 / FPS <= d < 2.5 / FPS: return 0.85
    if 2.5 / FPS <= d < 0.30: return 0.85 * (1 - (d - 2.5 / FPS) / (0.30 - 2.5 / FPS))
    return 0.0

def seg_job(args):
    f0, f1, out, q = args
    cv2.setNumThreads(1); configure(q)
    mk = json.load(open(MK, encoding="utf8")); C = Clip(build(mk, Shot, Flat, Word))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-crf", "16" if q < 0.9 else "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-g", "60", out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        pr.stdin.write(C.frame(fi, impact=impact_of(mk, fi)).tobytes())
        if fi % 30 == 0: C.release(fi / FPS)
    pr.stdin.close(); pr.wait(); return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out"); ap.add_argument("--workers", type=int, default=8); ap.add_argument("--q", type=float, default=0.5)
    ap.add_argument("--audio", action="store_true"); ap.add_argument("--t0", type=float, default=0.0); ap.add_argument("--t1", type=float, default=None)
    ap.add_argument("--stills"); ap.add_argument("--times", default=""); ap.add_argument("--frames", default="")
    ap.add_argument("--stride", type=int, default=1); ap.add_argument("--diag", action="store_true"); ap.add_argument("--prep", action="store_true"); ap.add_argument("--keep", action="store_true")
    a = ap.parse_args(); configure(a.q)
    mk = json.load(open(MK, encoding="utf8"))
    if a.prep:
        done = set()
        C = Clip(build(mk, Shot, Flat, Word))
        for nm, s in C.S.items():
            if s.flat or (s.n, s._ws) in done: continue
            T = time.time(); s.layers; print(nm, s.n, s._ws, s.star, f"{time.time() - T:.1f}s", flush=True); done.add((s.n, s._ws)); s.free()
        return
    C = Clip(build(mk, Shot, Flat, Word))
    f0 = int(round(a.t0 * FPS)); f1 = NF if a.t1 is None else int(round(a.t1 * FPS))
    if a.diag:
        for fi in range(f0, f1, a.stride):
            t = fi / FPS; n, d = C.n_sub(t); m = C.mix(t)
            names = [m[1]] if m[0] == "one" else [m[1], m[2]]
            cov = max(cov_coarse(C.S[x], t) for x in names); st = C.star_xy(t)
            print(f"{t:8.3f} {m[0]:6s} {'/'.join(names):12s} n={n:2d} disp={d:6.1f} cov={cov:.4f} star=({st[0]:6.1f},{st[1]:6.1f})", flush=True)
        return
    if a.stills:
        Path(a.stills).mkdir(parents=True, exist_ok=True)
        fis = [int(round(float(x) * FPS)) for x in a.times.split(",") if x]
        if a.frames: g0, g1, st = [int(v) for v in a.frames.split(":")]; fis += list(range(g0, g1, st))
        for fi in fis:
            Image.fromarray(C.frame(fi, impact=impact_of(mk, fi))).save(f"{a.stills}/f{fi:05d}_{fi / FPS:08.3f}.png")
        return
    # render: trechos por seção (cortados em pedaços de até 90 quadros), 8 processos, concat com caminhos absolutos
    out = Path(a.out).resolve(); tmp = out.parent / (out.stem + "_seg"); tmp.mkdir(parents=True, exist_ok=True)
    cuts = sorted({f0, f1} | {int(round(s["t0"] * FPS)) for s in mk["secoes"] if f0 < s["t0"] * FPS < f1})
    jobs = []
    for c0, c1 in zip(cuts[:-1], cuts[1:]):
        k = max(1, math.ceil((c1 - c0) / 90)); st = math.ceil((c1 - c0) / k)
        for f in range(c0, c1, st): jobs.append((f, min(f + st, c1), str(tmp / f"seg{len(jobs):04d}.mp4"), a.q))
    todo = [j for j in jobs if not (a.keep and Path(j[2]).exists() and Path(j[2]).stat().st_size > 1000)]
    import multiprocessing as mp; T = time.time()
    print(f"{len(jobs)} trechos ({len(todo)} a fazer), {f1 - f0} quadros, {W}x{H}", flush=True)
    with mp.Pool(a.workers, maxtasksperchild=4) as pool:
        for i, _ in enumerate(pool.imap_unordered(seg_job, todo)):
            print(f"trecho {i + 1}/{len(todo)} · {time.time() - T:.0f}s", flush=True)
    lst = tmp / "lista.txt"; lst.write_text("".join(f"file '{Path(j[2]).resolve().as_posix()}'\n" for j in jobs))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst)]
    if a.audio: cmd += ["-ss", f"{f0 / FPS}", "-t", f"{(f1 - f0) / FPS}", "-i", str(AUDIO), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "copy", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    print("ok", out, f"{time.time() - T:.0f}s")

if __name__ == "__main__":
    main()
