"""MM-07 · prévia de CENA dinâmica (ENSAIO): placas MM07-P01..P08, transições e palavras que se montam.
Uso: python _isaac/scripts/mm07_cena.py --out saida.mp4 [--q 0.5] [--t0 94] [--dur 14]
Local: não vai para o repo. Linha do tempo fixa em CLIP (tempo relativo ao início do trecho)."""
import argparse, math, subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import mm07 as M, look

PL = M.ROOT / "storyboards/MM-07/camadas-gravura-v01/cenas"
FPS = 30
GOLD, CREAM, INK = M.GOLD, M.CREAM, M.INK
# estrela (fração da placa) para centrar o giro radial
STAR = {1: (.50, .28), 2: (.86, .14), 3: (.62, .13), 4: (.78, .15), 6: (.57, .30), 7: (.82, .14), 5: (.70, .16), 8: (.78, .20)}

def ease(x): x = np.clip(x, 0, 1); return 0.5 - 0.5 * math.cos(math.pi * x)

class Scene:
    def __init__(self, n, q, cam):
        im = Image.open(PL / f"MM07-P0{n}.png").convert("RGB")
        w = int(1920 * q * 1.7); im = im.resize((w, int(w * 9 / 16)), Image.LANCZOS)
        self.n, self.img, self.cam, self.q = n, np.asarray(im, np.float32), cam, q
        self.W, self.H = int(1920 * q), int(1080 * q)

    def matrix(self, u, t):
        (x0, y0, z0, r0), (x1, y1, z1, r1) = self.cam
        k = ease(u); cx, cy, z, roll = (M.lerp(x0, x1, k), M.lerp(y0, y1, k), M.lerp(z0, z1, k), M.lerp(r0, r1, k))
        cx += .004 * M.nz(t * .4, self.n); cy += .003 * M.nz(t * .35, self.n + 3); roll += .15 * M.nz(t * .3, self.n + 7)
        cx = float(np.clip(cx, .5 / z, 1 - .5 / z)); cy = float(np.clip(cy, .5 / z, 1 - .5 / z))
        h, w = self.img.shape[:2]; S = self.W / w * z
        a = math.radians(roll); c, s = math.cos(a) * S, math.sin(a) * S
        px, py = cx * w, cy * h
        return np.array([[c, -s, self.W / 2 - c * px + s * py], [s, c, self.H / 2 - s * px - c * py]], np.float32)

    def render(self, u, t):
        return cv2.warpAffine(self.img, self.matrix(u, t), (self.W, self.H), flags=cv2.INTER_AREA if False else cv2.INTER_LINEAR,
                              borderMode=cv2.BORDER_REFLECT)

    def star_px(self, u, t):
        h, w = self.img.shape[:2]; sx, sy = STAR[self.n]
        m = self.matrix(u, t); p = m @ np.array([sx * w, sy * h, 1.0]); return float(p[0]), float(p[1])

# ------------------------------------------------------------------ transições
def spin_blur(img, center, amt, K=18):
    """giro + zoom radial acumulado (desfoque rotacional) em torno de 'center'."""
    if amt < 0.01: return img
    acc = np.zeros_like(img); H, W = img.shape[:2]
    for j in range(K):
        f = j / (K - 1) - 0.5
        a = f * 9 * amt; s = 1 + f * 0.15 * amt
        Mx = cv2.getRotationMatrix2D(center, a, s)
        acc += cv2.warpAffine(img, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return acc / K

def whip_strip(ia, ib, p, K=36):
    """faixa [A|B] deslizando horizontalmente com desfoque de movimento (sem espelhar bordas)."""
    H, W = ia.shape[:2]; strip = np.concatenate([ia, ib], 1)
    k = M.smooth(p); sp = math.sin(math.pi * p); acc = np.zeros_like(ia)
    for j in range(K):
        f = j / (K - 1) - 0.5
        x = float(np.clip(k * W + f * 0.22 * W * sp, 0, W))
        acc += cv2.warpAffine(strip, np.array([[1, 0, -x], [0, 1, 0]], np.float32), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return acc / K

def ink_noise(W, H, seed=11):
    rng = np.random.default_rng(seed); n = np.zeros((H, W), np.float32)
    for sc, wgt in ((24, .55), (10, .3), (4, .15)):
        g = cv2.GaussianBlur(rng.random((H // sc + 3, W // sc + 3)).astype(np.float32), (0, 0), 1.2)
        n += cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC) * wgt
    return (n - n.min()) / (n.max() - n.min())

def ink_wipe(a, b, p, noise, gold=GOLD):
    """mancha de tinta dourada cresce de baixo-esquerda e revela b; borda em ouro."""
    H, W = noise.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot(xx / W - 0.08, (yy / H - 1.05) * 0.8)            # distância à origem da mancha
    thr = p * 1.55
    v = thr - d * 1.0 - (noise - .5) * 0.55
    m = M.smooth(v / 0.05)[..., None]
    edge = (M.smooth((v + 0.07) / 0.05) - M.smooth(v / 0.05))[..., None]
    out = b * m + a * (1 - m)
    return out * (1 - np.clip(edge, 0, 1) * .9) + np.array(gold, np.float32) * np.clip(edge, 0, 1) * .9

# ------------------------------------------------------------------ texto que se monta
POOL = "ABCDEFGHILMNOPRSTUVZ"
class Item:
    def __init__(self, txt, t0, dur, size, pos, rot=0.0, style="assemble", seed=0):
        self.txt, self.t0, self.dur, self.size, self.pos, self.rot, self.style = txt, t0, dur, size, pos, rot, style
        f = M.font(size); self.f = f; self.width = f.getlength(txt)
        self.sp = {}                                          # sprites por caractere (inclui pool do scramble)
        for ch in set(txt.replace(" ", "")) | (set(POOL) if style == "assemble" else set()):
            self.sp[ch] = M.glyph_sprite(ch, size)
        self.pos_x, x = [], 0.0
        for ch in txt: self.pos_x.append(x); x += f.getlength(ch)
        rng = np.random.default_rng(seed + len(txt)); self.order = rng.permutation(len(txt)); self.rng_seed = seed

    def draw(self, t, canvas, q):
        u = t - self.t0
        if u < 0 or u > self.dur: return
        a_, ca, sa = math.radians(self.rot), math.cos(math.radians(self.rot)), math.sin(math.radians(self.rot))
        n = len(self.txt); out_u = self.dur - u
        for i, ch in enumerate(self.txt):
            if ch == " ": continue
            ui = u - (0.055 * i if self.style == "assemble" else 0.0)
            if ui < 0: continue
            show = ch; alpha = 1.0; off_y = 0.0; sc = 1.0
            if self.style == "assemble":
                if ui < 0.22:                                        # embaralha antes de assentar
                    k = int((ui * 60 + i * 7 + self.rng_seed) % len(POOL)); show = POOL[k]
                    alpha = 0.55 + 0.45 * ui / 0.22; sc = 1.12 - 0.12 * ui / 0.22
                else: sc = 1 + 0.07 * math.exp(-(ui - 0.22) * 9)
                # desmonta no fim, em ordem aleatória
                dis = 0.40 * (self.order[i] / max(n - 1, 1))
                if out_u < 0.45:
                    z = (0.45 - out_u - dis) / 0.12
                    if z > 0: alpha *= max(0.0, 1 - z); off_y = -26 * M.smooth(z); sc *= 1 - 0.1 * M.smooth(z)
            elif self.style == "soft":
                k = M.e_out_expo(ui / 0.55); sc = M.lerp(1.45, 1.0, k); alpha = np.clip(ui / 0.18, 0, 1) * np.clip(out_u / 0.4, 0, 1)
                off_y = M.lerp(24, 0, k)
            spr, ax, ay = self.sp[show]
            lx = self.pos_x[i] - self.width / 2                       # posição local da letra ao longo da linha
            px = self.pos[0] * 1920 + lx * ca - (off_y) * sa; py = self.pos[1] * 1080 + lx * sa + off_y * ca
            hw = self.f.getlength(ch) / 2
            Mx = M.sprite_M(ax + hw, ay - self.size * .33, px + hw * ca, py + hw * sa, sc, self.rot, q)
            M.place(spr, Mx, canvas, q, alpha)

# ------------------------------------------------------------------ roteiro do trecho
def build(q):
    sc = {
        "P03": Scene(3, q, ((.50, .52, 1.00, -.6), (.60, .44, 1.38, .6))),
        "P01": Scene(1, q, ((.50, .40, 1.05, .8), (.50, .35, 1.42, -.4))),
        "P02": Scene(2, q, ((.40, .66, 1.28, -1.6), (.58, .34, 1.28, 1.0))),
        "P04": Scene(4, q, ((.32, .66, 1.22, .8), (.62, .38, 1.30, -.6))),
        "P06": Scene(6, q, ((.58, .40, 1.00, 0), (.58, .36, 1.34, 1.0))),
    }
    # (cena, t_inicio, t_fim) · o fim de cada cena inclui a sobreposição da transição
    segs = [("P03", 0.0, 2.25), ("P01", 1.75, 4.9), ("P02", 4.4, 8.1), ("P04", 7.6, 10.1), ("P06", 9.6, 14.0)]
    trans = [("spin", 1.75, 2.25), ("ink", 4.4, 5.15), ("whip", 7.6, 8.15), ("spin", 9.6, 10.1)]
    items = [Item("BELÉM", 0.35, 1.7, 118, (.30, .70), -5, "assemble", 1),
             Item("NASCEU", 2.0, 2.5, 250, (.50, .72), 0, "soft"),
             Item("SALVADOR", 2.7, 1.9, 104, (.50, .90), 2.5, "assemble", 2),
             Item("ESPERANÇA", 5.1, 2.7, 120, (.64, .70), -4, "assemble", 3),
             Item("MENINO", 8.3, 1.6, 120, (.56, .82), -3, "assemble", 4),
             Item("NASCEU", 9.9, 2.4, 250, (.50, .74), 0, "soft"),
             Item("JESUS", 10.9, 2.1, 120, (.28, .88), 4, "assemble", 5),
             Item("NASCEU", 13.3, 0.9, 210, (.50, .74), 0, "soft")]
    return sc, segs, trans, items

def frame(fi, q, S, seal, noise, pnoise):
    t = fi / FPS; sc, segs, trans, items = S
    W, H = int(1920 * q), int(1080 * q)
    def scene_img(name, a, b):
        u = (t - a) / (b - a); return sc[name].render(u, t), sc[name].star_px(u, t)
    cur = [s for s in segs if s[1] <= t < s[2]]
    # imagem base: última cena ativa; durante transição mistura/aplica efeito
    out = None
    tr = next((x for x in trans if x[1] <= t < x[2]), None)
    if tr is None:
        name, a, b = cur[-1]; out, _ = scene_img(name, a, b)
    else:
        p = (t - tr[1]) / (tr[2] - tr[1])
        A = next(s for s in segs if s[2] > tr[1] and s[1] < tr[1]); B = next(s for s in segs if s[1] >= tr[1] - 1e-6 and s[1] <= tr[1] + 1e-6)
        ia, ca_ = scene_img(*A); ib, cb_ = scene_img(*B)
        if tr[0] == "spin":
            if p < 0.5:
                k = M.smooth(p / 0.5); img = spin_blur(ia, ca_, k); flash = k
            else:
                k = M.smooth((1 - p) / 0.5); img = spin_blur(ib, cb_, k); flash = k
            out = img * (1 - 0.10 * flash * flash) + np.array(GOLD, np.float32) * 0.10 * flash * flash + 10 * flash * flash
        elif tr[0] == "ink":
            out = ink_wipe(ia, ib, M.smooth(p), noise)
        elif tr[0] == "whip":
            out = whip_strip(ia, ib, p)
    cv = np.zeros((H, W, 4), np.float32)
    for it in items: it.draw(t, cv, q)
    out = cv[..., :3] + out * (1 - cv[..., 3:4] / 255)
    # clarão dourado suave nos acertos (sem tremida/punch/aberração)
    for th in (2.0, 9.9, 13.3):
        d = t - th
        if 0 <= d < 0.5:
            g = math.exp(-d / 0.16) * .30; out = out * (1 - g) + np.array(GOLD, np.float32) * g
    rng = np.random.default_rng(500 + fi)
    out = out + look.grain(H, W, rng, amount=4.0, dust=0.0002)[..., None] * 0.5
    sh, sw = seal.shape[:2]; c2 = np.zeros((H, W, 4), np.float32); s_ = q * .55
    M.place(seal, np.array([[s_, 0, 28 * q], [0, s_, H - sh * s_ - 14 * q]], np.float32), c2, q, .55)
    out = c2[..., :3] + out * (1 - c2[..., 3:4] / 255)
    return np.clip(out, 0, 255).astype(np.uint8)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True)
    ap.add_argument("--q", type=float, default=.5); ap.add_argument("--t0", type=float, default=94.0); ap.add_argument("--dur", type=float, default=14.0)
    ap.add_argument("--stills"); ap.add_argument("--times", default="")
    a = ap.parse_args(); q = a.q
    S = build(q); seal = M.glyph_sprite("ENSAIO", 40)[0]
    W, H = int(1920 * q), int(1080 * q); noise = ink_noise(W, H)
    if a.stills:
        Path(a.stills).mkdir(parents=True, exist_ok=True)
        for ts in [float(x) for x in a.times.split(",") if x]:
            Image.fromarray(frame(int(round(ts * FPS)), q, S, seal, noise, None)).save(f"{a.stills}/c{ts:05.2f}.png")
        return
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", f"{a.t0}", "-t", f"{a.dur}", "-i", str(M.AUDIO), "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", a.out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(int(a.dur * FPS)):
        pr.stdin.write(frame(fi, q, S, seal, noise, None).tobytes())
        if fi % 60 == 0: print(fi, flush=True)
    pr.stdin.close(); pr.wait(); print("ok", a.out)

if __name__ == "__main__":
    main()
