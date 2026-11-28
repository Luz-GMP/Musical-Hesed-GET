"""MM-07 · Nasceu em Belém · PRÉVIA DA MÚSICA INTEIRA v02 (ENSAIO). LOCAL (_isaac/), não vai para o repo.

O que muda da v01 (mm07_musica_v01.py, intocado; este arquivo importa o motor dele):
- 26 placas (P09–P26 novas) com fundos próprios por trecho (plano em mm07_plano_v02.py).
- Letra dos REFRÕES animada por inteiro, palavra por palavra no tempo medido (alinhamento CTC,
  _isaac/edicao/MM07_letra_refroes_tempos.json). DECISÃO DO ISAAC 27/11/2026, PENDENTE DA DIREÇÃO
  (o briefing diz "playback não é lyric video"). Estrofes, ponte e fechamento: só palavras-chave, como na v01.
- Ouro mais contido (o escuro fica azul-noturno), para o refrão final não ficar sépia.
- Zoom mínimo por plano para nunca amostrar fora da placa (--fit grava _isaac/work/v02m/fit.json).

Uso:
  python _isaac/scripts/mm07_musica_v02.py --prep                 (camadas das placas novas; cache em _isaac/out/cache_v02)
  python _isaac/scripts/mm07_musica_v02.py --fit                  (zoom mínimo por plano)
  python _isaac/scripts/mm07_musica_v02.py --diag --stride 3 > diag.txt
  python _isaac/scripts/mm07_musica_v02.py --stills pasta --frames 2895:3000:3 | --times 10,20
  python _isaac/scripts/mm07_musica_v02.py --out arquivo.mp4 [--audio] [--q 0.5] [--workers 8] [--t0 --t1] [--keep]
  1080p (só depois da aprovação):  ... --q 1.0 --workers 4 --out ..._v02_1080p.mp4
"""
import argparse, json, math, subprocess, sys, time
from pathlib import Path
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import mm07 as M, look
import mm07_cena_v02 as V
import mm07_musica_v01 as M1
import mm07_plano_v02 as PL

ROOT = M.ROOT
MK = ROOT / "_isaac/edicao/MM07_marcadores_v03.json"
FPS, DUR = 30, M1.DUR
NF = M1.NF
GOLD, INK = V.GOLD, M.INK

# ============================================================ placas (P10+ e céus com hachura de nuvens)
def build_plate(n, Ws):
    V.CACHE.mkdir(parents=True, exist_ok=True)
    cp = V.CACHE / f"P{n:02d}_{Ws}.npz"
    if cp.exists():
        z = np.load(cp); return [(z[f"rgba{k}"], z[f"iz{k}"]) for k in range(int(z["n"]))], tuple(z["star"])
    im = Image.open(V.PL / f"MM07-P{n:02d}.png").convert("RGB")
    Hs = int(round(Ws * im.size[1] / im.size[0]))
    img = np.asarray(im.resize((Ws, Hs), Image.LANCZOS))
    star = PL.STAR[n]
    if n in (1, 6):
        d = V.sky_depth(img); th = [0.0, 0.12, 0.24]
    else:
        raw = np.asarray(Image.open(V.DEPTH / f"MM07-P{n:02d}_depth_raw.png").convert("L").resize((Ws, Hs), Image.BICUBIC), np.float32) / 255
        d = np.clip((raw - 0.12) / 0.85, 0, 1)
        if n in (9, 17, 24): d = np.maximum(d, V.sky_depth(img) * 0.8)      # o modelo deixa o céu chato: nuvens um pouco à frente
        d = cv2.GaussianBlur(d, (0, 0), Ws / 1200)
        th = [0.0, 0.2, 0.4, 0.6, 0.8]
    fe = 0.025; layers = []
    for k, t in enumerate(th):
        a = np.ones_like(d) if k == 0 else np.clip((d - t) / (2 * fe) + 0.5, 0, 1)
        a = a * a * (3 - 2 * a)
        if k + 1 < len(th):
            near = (d > th[k + 1] + fe).astype(np.uint8) * 255
            near = cv2.erode(near, np.ones((3, 3), np.uint8), iterations=1)
            rgb = img.copy(); f = V.inpaint(img, near); m = (near > 0)[..., None]; rgb = np.where(m, f, rgb)
            dfill = V.inpaint(np.nan_to_num(d, nan=0.0).astype(np.float32), near); dd = np.where(near > 0, dfill, d)
        else:
            rgb, dd = img, d
        hi = th[k + 1] + 0.03 if k + 1 < len(th) else 1.0
        dd = np.clip(cv2.GaussianBlur(dd.astype(np.float32), (0, 0), Ws / 600), max(t - 0.03, 0), hi)
        rgba = np.dstack([rgb.astype(np.float32) * a[..., None], a * 255]).round().astype(np.uint8)
        layers.append((rgba, V.invz(dd).astype(np.float32)))
    np.savez(cp, n=len(layers), star=np.array(star), **{f"rgba{k}": l[0] for k, l in enumerate(layers)}, **{f"iz{k}": l[1] for k, l in enumerate(layers)})
    return layers, star
V.build_plate = build_plate

class Shot(M1.Shot):
    @property
    def star(self): return self._star_fix

# ============================================================ letra animada (refrões)
STYLES = ["letras", "tracking", "tinta", "corte", "foco", "slam", "desliza"]
# composição de cada linha: palavra → (x, y, tamanho em fração da altura, rotação em graus, estilo)
LAY_N = {"NASCEU": (.50, .66, .24, 0, None)}
LAY_A = {"NINGUÉM": (.30, .50, .075, -7, "desliza"), "PÔDE": (.46, .555, .075, -7, "tracking"), "IMPEDIR": (.64, .61, .085, -7, "corte"),
         "O": (.21, .74, .075, 0, "foco"), "MENINO": (.47, .74, .17, 0, "letras"), "NASCEU": (.70, .87, .10, -4, "tinta")}
LAY_B = {"NOSSO": (.29, .55, .08, -6, "foco"), "SALVADOR": (.52, .66, .16, 0, "tinta"), "NASCEU": (.25, .81, .09, -5, "tracking"),
         "EM": (.435, .835, .075, 0, "desliza"), "BELÉM": (.71, .82, .19, 0, "corte")}
N_STYLES = ["slam", "letras", "tracking"]          # o NASCEU isolado nunca repete o estilo da palavra vizinha (tinta/corte antes, desliza/foco depois)

def ease_out(x, p=3): x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** p
def sst(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

class LWord:
    """uma palavra da letra: entra no instante cantado com animação própria; sai junto com a linha."""
    def __init__(self, wid, txt, t_on, size, x, y, rot, style, idx):
        self.wid, self.txt, self.t_voz = wid, txt, t_on
        self.t_on = t_on - 0.06; self.x, self.y, self.rot, self.style, self.idx = x, y, rot, style, idx
        self.sz = int(round(size * M1.H)); f = M.font(self.sz)
        self.whole, self.ax, self.ay = M.glyph_sprite(txt, self.sz)
        self.width = f.getlength(txt); self.cap = self.sz * 0.70
        self.adv = [f.getlength(ch) for ch in txt]; self.xs = np.cumsum([0] + self.adv[:-1])
        self.sp = {ch: M.glyph_sprite(ch, self.sz) for ch in set(txt)}
        self.blur = None
        self.depth = 0.75 + 0.5 * min(size / 0.2, 1.0)             # palavras grandes "mais perto": paralaxe maior

    def box(self, cx, cy, s=1.0):
        w = self.width * s * 1.06; h = self.sz * 0.95 * s
        return (cx - w / 2, cy - h * 0.62, cx + w / 2, cy + h * 0.38)

    def _blurred(self):
        if self.blur is None:
            self.blur = [cv2.GaussianBlur(self.whole, (0, 0), self.sz * k) for k in (0.035, 0.09)]
        return self.blur

    def draw(self, t, cv, cx, cy, s, t_out, out_i):
        u = t - self.t_on
        if u < 0: return
        a_out, oy_out, s_out = 1.0, 0.0, 1.0
        oe = t_out - t - 0.05 * out_i                                # saída em cascata suave
        if oe < 0.42:
            e = sst(1 - max(oe, 0) / 0.42); a_out = 1 - e; oy_out = -0.07 * self.sz * e; s_out = 1 + 0.04 * e
            if a_out <= 0.003: return
        st = self.style; s = s * s_out; cy = cy + oy_out
        Mw = lambda sc, ox=0.0, oy=0.0, rot=self.rot: M.sprite_M(self.ax + self.width / 2, self.ay - self.cap / 2, cx + ox, cy + oy, s * sc, rot, 1.0)
        if st == "slam":                                             # pousa de cima, escala suave (pouca)
            k = ease_out(u / 0.32, 4); al = sst(u / 0.10)
            M.place(self.whole, Mw(1 + 0.22 * (1 - k)), cv, 1.0, al * a_out)
        elif st == "foco":                                           # desfoque que foca
            k = ease_out(u / 0.55, 3); al = sst(u / 0.18); b1, b2 = self._blurred()
            M.place(self.whole, Mw(1 + 0.06 * (1 - k)), cv, 1.0, al * a_out * k)
            M.place(b1, Mw(1 + 0.06 * (1 - k)), cv, 1.0, al * a_out * (1 - k) * min(1, 2 * k + .3))
            M.place(b2, Mw(1 + 0.06 * (1 - k)), cv, 1.0, al * a_out * (1 - k) * max(0, 1 - 2 * k))
        elif st == "tinta":                                          # tinta escorre da esquerda para a direita (borda orgânica)
            k = ease_out(u / 0.55, 2)
            if k >= 0.999: M.place(self.whole, Mw(1.0), cv, 1.0, a_out)
            else:
                spr = self.whole.copy(); h, w = spr.shape[:2]
                xx = np.arange(w, dtype=np.float32)[None, :] / w; yy = np.arange(h, dtype=np.float32)[:, None] / h
                edge = -0.15 + 1.3 * k + 0.05 * np.sin(yy * 17 + self.idx) + 0.03 * np.sin(yy * 41 + 2 * self.idx)
                m = np.clip((edge - xx) / 0.06, 0, 1)[..., None]; spr = spr * m
                M.place(spr, Mw(1.0), cv, 1.0, a_out)
        elif st == "corte":                                          # metades de cima e de baixo deslizam e se encontram
            k = ease_out(u / 0.45, 4); al = sst(u / 0.14); h = self.whole.shape[0]
            cut = int(round(self.ay - self.cap / 2))
            top = self.whole.copy(); top[cut:] = 0; bot = self.whole.copy(); bot[:cut] = 0
            off = 0.22 * self.width * s * (1 - k)
            c, sn = math.cos(math.radians(self.rot)), math.sin(math.radians(self.rot))
            M.place(top, Mw(1.0, -off * c, -off * sn), cv, 1.0, al * a_out)
            M.place(bot, Mw(1.0, off * c, off * sn), cv, 1.0, al * a_out)
        elif st == "desliza":                                        # desliza de lado com paralaxe e desacelera
            k = ease_out(u / 0.6, 5); al = sst(u / 0.2)
            c, sn = math.cos(math.radians(self.rot)), math.sin(math.radians(self.rot)); off = -0.10 * M1.W * (1 - k)
            M.place(self.whole, Mw(1.0, off * c, off * sn), cv, 1.0, al * a_out)
        else:                                                         # letras / tracking: letra a letra
            n = len(self.txt); c, sn = math.cos(math.radians(self.rot)), math.sin(math.radians(self.rot))
            for i, ch in enumerate(self.txt):
                if st == "letras":
                    ui = u - 0.045 * i
                    if ui <= 0: continue
                    k = ease_out(ui / 0.42, 3); al = sst(ui / 0.14); oy = (1 - k) * 0.22 * self.sz; sc = 1 + 0.10 * (1 - k); spread = 1.0
                else:                                                # tracking: o espaçamento abre até o normal
                    k = ease_out(u / 0.6, 3); al = sst(u / 0.22); oy = 0.0; sc = 1.0; spread = 0.55 + 0.45 * k
                spr, ax, ay = self.sp[ch]
                lx = (self.xs[i] + self.adv[i] / 2 - self.width / 2) * s * spread
                px = cx + lx * c - oy * s * sn; py = cy + lx * sn + oy * s * c
                Mx = M.sprite_M(ax + self.adv[i] / 2, ay - self.cap / 2, px, py, sc * s, self.rot, 1.0)
                M.place(spr, Mx, cv, 1.0, al * a_out)

class Line:
    """linha do refrão: composição tipográfica; deriva/escala lenta e paralaxe leve acompanhando a câmera do plano em que começa."""
    def __init__(self, lid, words, t0, t_out, scene, t_end):
        self.lid, self.words, self.t0, self.t_out, self.scene, self.t_end = lid, words, t0, t_out, scene, t_end
        self.anchor = None; self.shift = np.zeros(2)
    def follow(self, t):
        sc = self.scene; t = min(t, self.t_end + 0.25)
        if self.anchor is None:
            c = sc.cam(self.t0); g = np.array([[.5 * M1.W, .5 * M1.W + 40], [.68 * M1.H, .68 * M1.H], [1, 1]], np.float32)
            uh, w = sc.maps(c, g); self.iz = V.invz(0.45)
            self.anchor = np.vstack([uh[0] + w[0] * self.iz, uh[1] + w[1] * self.iz]); self.q0 = sc.project(self.t0, self.anchor, self.iz)
        q = sc.project(t, self.anchor, self.iz)
        d = np.clip((q[:, 0] - self.q0[:, 0]) * 0.22, -0.06 * M1.W, 0.06 * M1.W)
        s = (np.linalg.norm(q[:, 1] - q[:, 0]) / max(np.linalg.norm(self.q0[:, 1] - self.q0[:, 0]), 1e-6)) ** 0.25
        return d, float(np.clip(s, 0.9, 1.12))
    def place(self, w, t):
        u = max(t - self.t0, 0.0); d, s_cam = self.follow(t)
        s = s_cam * (1 + 0.012 * u)
        x = (w.x - .5) * s + .5; y = (w.y - .68) * s + .68
        return x * M1.W + d[0] * w.depth + 4.0 * M1.Q * 2 * u + self.shift[0], y * M1.H + d[1] * w.depth - 1.2 * u + self.shift[1], s
    def draw(self, t, cv):
        if t < self.t0 - 0.1 or t > self.t_out + 0.05: return False
        for i, w in enumerate(self.words):
            cx, cy, s = self.place(w, t); w.draw(t, cv, cx, cy, s, self.t_out, i)
        return True
    def active(self, t):
        return any(w.t_on - 0.02 <= t <= w.t_on + 0.65 for w in self.words) or self.t_out - 0.65 <= t <= self.t_out + 0.05

def build_lines(mk, S, segs, star_xy):
    pal = sorted(mk["letra_refroes"], key=lambda p: p["t_inicio"])
    groups = {}
    for p in pal: groups.setdefault(p["linha"], []).append(p)
    keys = sorted(groups, key=lambda k: groups[k][0]["t_inicio"])
    lines = []; seg_of = {nm: (a, b) for nm, a, b in segs}
    sec_end = {s["id"]: s["t1"] for s in mk["secoes"]}
    for li, k in enumerate(keys):
        ws = groups[k]; t0 = ws[0]["t_inicio"]
        nxt = groups[keys[li + 1]][0]["t_inicio"] if li + 1 < len(keys) else 1e9
        lim = min(nxt - 0.14, ws[-1]["t_inicio"] + (4.4 if k.endswith("0") else 2.4))
        kind = "N" if k.endswith("0") else ("A" if "a" in k[-2:] else "B")
        lay = LAY_N if kind == "N" else (LAY_A if kind == "A" else LAY_B)
        objs = []
        for i, p in enumerate(ws):
            x, y, sz, rot, stl = lay[p["palavra"]]
            if kind == "N": stl = N_STYLES[(li // 2) % len(N_STYLES)]
            objs.append(LWord(p["id"], p["palavra"], p["t_inicio"], sz, x, y, rot, stl, li * 10 + i))
        sc = next(nm for nm, a, b in segs if a <= t0 < b)
        L = Line(k, objs, t0 - 0.06, lim, S[sc], seg_of[sc][1])
        fit_line(L, star_xy); lines.append(L)
    return lines

def fit_line(L, star_xy):
    """escolhe um deslocamento da composição: inteira no quadro, longe do núcleo da estrela (raio 0,15 da largura)
    e fora da faixa vertical do raio longo da estrela logo abaixo dela; prefere o menor deslocamento."""
    W, H = M1.W, M1.H
    samp = []
    for t in np.linspace(L.t0, L.t_out, 8):
        st = star_xy(t)
        for w in L.words:
            if t < w.t_on: continue
            cx, cy, s = L.place(w, t); samp.append((w.box(cx, cy, s), st))
    best = None
    for dy in (0.0, 0.04, 0.08, -0.04):
        for dx in np.arange(-0.30, 0.301, 0.05):
            sh = np.array([dx * W, dy * H]); pen = abs(dx) * 2 + abs(dy) * 3
            for (x0, y0, x1, y1), st in samp:
                x0 += sh[0]; x1 += sh[0]; y0 += sh[1]; y1 += sh[1]
                pen += 50 * (max(0, .03 * W - x0) + max(0, x1 - .97 * W) + max(0, y1 - .95 * H) + max(0, .28 * H - y0)) / W
                r = .15 * W
                if x0 - r < st[0] < x1 + r and y0 - r < st[1] < y1 + r: pen += 3
                if st[1] < .45 * H and x0 - .05 * W < st[0] < x1 + .05 * W and y0 < st[1] + .38 * H: pen += 0.6
            if best is None or pen < best[0]: best = (pen, sh)
    L.shift = best[1]

# ============================================================ quadro
class Clip(M1.Clip):
    def __init__(self, mk):
        S, segs, trans, goldk, tK = PL.build(mk, Shot, M1.Flat)
        words = M1_words(mk, S, segs, trans, tK)
        hits = []
        for p in mk["letra_refroes"]:
            hits.append((p["t_inicio"], 1.0 if p["papel"] == "nasceu" else (.45 if p["palavra"] == "BELÉM" else .3 if p["palavra"] in ("MENINO", "SALVADOR", "NASCEU") else 0.0)))
        for p in mk["palavras"]:
            k = {"EMANUEL": .8, "JESUS": .7, "FELIZ NATAL": .55}.get(p["palavra"], .5 if p["tipo"] == "ponte" else .2)
            hits.append((p["t_inicio"], k))
        hits.append((PL_SEC(mk)["estrofe1"][0], .8))
        super().__init__((S, segs, trans, words, [h for h in hits if h[1] > 0], goldk))
        self.lines = build_lines(mk, S, segs, self.star_xy)

    def n_sub(self, t):
        sh = 0.5 / FPS; m = self.mix(t); names = [m[1]] if m[0] == "one" else [m[1], m[2]]
        d = max(self.S[nm].disp(t, sh) for nm in names) * (0.5 / M1.Q)
        n = int(np.clip(math.ceil(d / 1.0), 1, 40))
        if m[0] in ("tinta", "pagina"): n = max(n, 6)
        return n, d

    def gold(self, img, t, star):
        """ouro contido: só as luzes vão ao ouro; os escuros ficam azul-noturno (contra o 'sépia' da v01)."""
        g = M.kf(self.goldk, t)
        m = self.mix(t)
        fac = lambda nm: {8: .3, 17: .3, 25: .3, 23: .6, 24: .6}.get(getattr(self.S[nm], "n", 0), 1.0)
        g *= fac(m[1]) if m[0] == "one" else fac(m[1]) * (1 - m[3]) + fac(m[2]) * m[3]
        if g < 0.01: return img
        a = img / 255; lum = a @ np.array([.3, .5, .2], np.float32)
        l = np.clip(lum * 1.2, 0, 1)[..., None]
        t1 = np.clip((l - 0.35) / 0.3, 0, 1); t2 = np.clip((l - 0.7) / 0.3, 0, 1)
        c = np.array([18, 30, 72], np.float32) / 255 * (1 - t1) + np.array([226, 170, 80], np.float32) / 255 * t1
        c = c * (1 - t2) + np.array([255, 238, 205], np.float32) / 255 * t2
        r2 = (M1.XX - star[0]) ** 2 + (M1.YY - star[1]) ** 2
        wgt = g * (0.25 + 0.75 * np.exp(-r2 / (2 * (0.38 * M1.W) ** 2)))[..., None] * (0.35 + 0.65 * l)
        return (a * (1 - wgt) + (c * 0.8 + a * 0.2) * wgt) * 255

    def frame(self, fi, info=None, impact=0.0):
        """igual à v01, mas o texto é amostrado à parte (até 4 subquadros), sem forçar subquadros do fundo."""
        W, H, Q = M1.W, M1.H, M1.Q
        t = fi / FPS
        n, dmax = self.n_sub(t)
        acc = np.zeros((H, W, 3), np.float32); self._band = None
        for j in range(n):
            ts = t + ((j + 0.5) / n - 0.5) * (0.5 / FPS); acc += self.render_sub(ts)
        img = acc / n
        busy = any(w.t_on - 0.05 <= t <= w.t_on + 0.8 or w.t_off - 0.6 <= t <= w.t_off for w in self.words) or any(L.active(t) for L in self.lines)
        k = 4 if busy else (2 if any(L.t0 - .1 <= t <= L.t_out + .05 for L in self.lines) or any(w.t_on <= t <= w.t_off for w in self.words) else 0)
        tx = np.zeros((H, W, 4), np.float32)
        for j in range(k):
            ts = t + ((j + 0.5) / k - 0.5) * (0.5 / FPS); cv = np.zeros((H, W, 4), np.float32)
            for w in self.words: w.draw(ts, cv)
            for L in self.lines: L.draw(ts, cv)
            tx += cv
        if k: tx /= k
        img = self.extra_blur(img, t)
        star = self.star_xy(t)
        m = self.mix(t); flat = all(self.S[x].flat for x in ([m[1]] if m[0] == "one" else [m[1], m[2]]))
        band = None if self._band is None else np.clip(self._band / n, 0, 1)
        if not flat:
            raw = img; img = self.gold(img, t, star)
            e = self.env(t); lum = img.mean(2)
            bp = np.clip((lum - 150) / 105, 0, 1)[..., None] * img
            if band is not None: bp = bp * (1 - band)
            b1 = cv2.GaussianBlur(bp, (0, 0), 5 * Q * 2); b2 = cv2.GaussianBlur(bp, (0, 0), 22 * Q * 2)
            img = img + (b1 * 0.16 + b2 * 0.18) * (1 + 2.0 * e)
            sx, sy = star; r2 = (M1.XX - sx) ** 2 + (M1.YY - sy) ** 2
            img = img + GOLD * (np.exp(-r2 / (2 * (0.30 * W) ** 2)) * 0.09 * e)[..., None] + V.GOLDW * (np.exp(-r2 / (2 * (0.035 * W) ** 2)) * 0.6 * e)[..., None]
            if band is not None: img = img * (1 - band) + raw * band
        else: e = 0.0
        img = tx[..., :3] + img * (1 - tx[..., 3:4] / 255)
        rng = np.random.default_rng(700 + fi)
        img = img + look.grain(H, W, rng, amount=4.0, dust=0.0002)[..., None] * 0.5
        sh_, sw = self.seal.shape[:2]; c2 = np.zeros((H, W, 4), np.float32); s_ = .5 * Q * 2
        M.place(self.seal, np.array([[s_, 0, 14 * Q * 2], [0, s_, H - sh_ * s_ - 7 * Q * 2]], np.float32), c2, 1.0, .55)
        img = c2[..., :3] + img * (1 - c2[..., 3:4] / 255)
        if info is not None: info.update(n=n, disp=dmax, env=e, star=star, mix=m[0])
        return np.clip(img, 0, 255).astype(np.uint8)

def PL_SEC(mk): return {s["id"]: (s["t0"], s["t1"]) for s in mk["secoes"]}

def M1_words(mk, S, segs, trans, tK):
    """palavras-chave fora dos refrões (estrofes, ponte, fechamento): mesmo desenho da v01."""
    LAY = {"E1_ESPERANCA": (.10, (.40, .80)), "E2_MANJEDOURA": (.10, (.58, .84)), "E2_MESSIAS": (.11, (.44, .82)),
           "P1_MARAVILHOSO": (.11, (.40, .76)), "P1_CONSELHEIRO": (.11, (.40, .80)), "P1_PRINCIPE": (.10, (.40, .78)), "P1_EMANUEL": (.15, (.40, .78)),
           "P2_MARAVILHOSO": (.13, (.40, .76)), "P2_CONSELHEIRO": (.13, (.40, .80)), "P2_PRINCIPE": (.115, (.40, .78)), "P2_EMANUEL": (.19, (.40, .78)),
           "F_JESUS": (.17, (.42, .78)), "F_FELIZNATAL": (.14, (.44, .80))}
    HOLD = {"MARAVILHOSO": 3.6, "CONSELHEIRO": 4.2, "PRÍNCIPE DA PAZ": 5.5, "EMANUEL": 5.0, "ESPERANÇA": 2.6, "MANJEDOURA": 2.8,
            "MESSIAS": 2.2, "JESUS": 2.0, "FELIZ NATAL": 3.6}
    seg_of = {nm: (a, b) for nm, a, b in segs}
    pal = sorted(mk["palavras"], key=lambda p: p["t_inicio"])
    cuts = sorted(tr[1] for tr in trans if tr[0] not in ("xf_lento",))
    out = []
    for i, p in enumerate(pal):
        t0 = p["t_inicio"]; sz, pos = LAY[p["id"]]
        t_off = t0 + HOLD[p["palavra"]]
        if i + 1 < len(pal): t_off = min(t_off, pal[i + 1]["t_inicio"] - .30)
        nx = [c for c in cuts if c > t0 + .3]
        if nx and nx[0] - .08 - t0 >= .9: t_off = min(t_off, nx[0] - .08)
        if p["id"] == "F_FELIZNATAL": t_off = tK - .9
        sc = next(nm for nm, a, b in segs if a <= t0 < b)
        out.append(M1.Word(p["id"], p["palavra"], t0, t_off, sz, pos, S[sc], seg_of[sc][1]))
    return out

# ============================================================ ferramentas
def configure(q): M1.configure(q)

def do_fit(mk):
    """zoom mínimo (soma em ln) por plano para não amostrar fora da placa fora das janelas de troca."""
    fit = {}
    PL.FIT.parent.mkdir(parents=True, exist_ok=True)
    for it in range(2):
        json.dump(fit, open(PL.FIT, "w"), indent=1)
        S, segs, trans, _, _ = PL.build(mk, Shot, M1.Flat)
        for nm, a, b in segs:
            sc = S[nm]
            if sc.flat: continue
            ex = [tr[1] for tr in trans if nm in tr[2:4] and tr[0].startswith(("estrela", "chicote"))]
            soft = lambda tt: any(abs(tr[1] - tt) < 0.05 and tr[0] in ("tinta", "tinta_desce", "pagina") for tr in trans)
            ea = 0.45 if soft(a) else 0.0; eb = 0.45 if soft(b) else 0.0     # tinta/página mostram as duas imagens: confere a sobra
            ts = [t for t in np.arange(max(a - ea, 0), min(b + eb, DUR), 0.1) if all(abs(t - e) > 0.25 for e in ex)]
            if not ts: continue
            base = {k: list(v) for k, v in sc.keys.items()}
            def worst(dz):
                sc.keys = {k: ([(t, v + dz, s) for t, v, s in base[k]] if k == "lz" else base[k]) for k in base}
                return max(M1.cov_coarse(sc, t) for t in ts)
            if worst(0.0) <= 0.002: sc.keys = base; continue
            lo, hi = 0.0, 1.5
            for _ in range(9):
                mid = (lo + hi) / 2
                if worst(mid) <= 0.002: hi = mid
                else: lo = mid
            sc.keys = base
            fit[nm] = round(fit.get(nm, 0.0) + hi + 0.01, 3); print(it, nm, fit[nm], flush=True)
    json.dump(fit, open(PL.FIT, "w"), indent=1)

def seg_job(args):
    f0, f1, out, q = args
    cv2.setNumThreads(1); configure(q)
    mk = json.load(open(MK, encoding="utf8")); C = Clip(mk)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{M1.W}x{M1.H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-crf", "16" if q < 0.9 else "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-g", "60", out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        pr.stdin.write(C.frame(fi).tobytes())
        if fi % 30 == 0: C.release(fi / FPS)
    pr.stdin.close(); pr.wait(); return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out"); ap.add_argument("--workers", type=int, default=8); ap.add_argument("--q", type=float, default=0.5)
    ap.add_argument("--audio", action="store_true"); ap.add_argument("--t0", type=float, default=0.0); ap.add_argument("--t1", type=float, default=None)
    ap.add_argument("--stills"); ap.add_argument("--times", default=""); ap.add_argument("--frames", default="")
    ap.add_argument("--stride", type=int, default=1); ap.add_argument("--diag", action="store_true"); ap.add_argument("--prep", action="store_true")
    ap.add_argument("--fit", action="store_true"); ap.add_argument("--keep", action="store_true")
    a = ap.parse_args(); configure(a.q)
    mk = json.load(open(MK, encoding="utf8"))
    if a.fit: do_fit(mk); return
    if a.prep:
        import multiprocessing as mp
        need = sorted({(s.n, s._ws) for s in PL.build(mk, Shot, M1.Flat)[0].values() if not s.flat})
        with mp.Pool(4) as pool: pool.map(_prep1, need)
        return
    C = Clip(mk)
    f0 = int(round(a.t0 * FPS)); f1 = NF if a.t1 is None else int(round(a.t1 * FPS))
    if a.diag:
        for fi in range(f0, f1, a.stride):
            t = fi / FPS; n, d = C.n_sub(t); m = C.mix(t)
            names = [m[1]] if m[0] == "one" else [m[1], m[2]]
            cov = max(M1.cov_coarse(C.S[x], t) for x in names); st = C.star_xy(t)
            print(f"{t:8.3f} {m[0]:6s} {'/'.join(names):24s} n={n:2d} disp={d:6.1f} cov={cov:.4f} star=({st[0]:6.1f},{st[1]:6.1f})", flush=True)
        return
    if a.stills:
        Path(a.stills).mkdir(parents=True, exist_ok=True)
        fis = [int(round(float(x) * FPS)) for x in a.times.split(",") if x]
        if a.frames: g0, g1, st = [int(v) for v in a.frames.split(":")]; fis += list(range(g0, g1, st))
        for fi in fis: Image.fromarray(C.frame(fi)).save(f"{a.stills}/f{fi:05d}_{fi / FPS:08.3f}.png")
        return
    out = Path(a.out).resolve(); tmp = out.parent / (out.stem + "_seg"); tmp.mkdir(parents=True, exist_ok=True)
    cuts = sorted({f0, f1} | {int(round(s["t0"] * FPS)) for s in mk["secoes"] if f0 < s["t0"] * FPS < f1})
    jobs = []
    for c0, c1 in zip(cuts[:-1], cuts[1:]):
        k = max(1, math.ceil((c1 - c0) / 90)); st = math.ceil((c1 - c0) / k)
        for f in range(c0, c1, st): jobs.append((f, min(f + st, c1), str(tmp / f"seg{f:05d}_{min(f + st, c1):05d}.mp4"), a.q))
    todo = [j for j in jobs if not (a.keep and Path(j[2]).exists() and Path(j[2]).stat().st_size > 1000)]
    import multiprocessing as mp; T = time.time()
    print(f"{len(jobs)} trechos ({len(todo)} a fazer), {f1 - f0} quadros, {M1.W}x{M1.H}", flush=True)
    with mp.Pool(a.workers, maxtasksperchild=4) as pool:
        for i, _ in enumerate(pool.imap_unordered(seg_job, todo)):
            print(f"trecho {i + 1}/{len(todo)} · {time.time() - T:.0f}s", flush=True)
    lst = tmp / "lista.txt"; lst.write_text("".join(f"file '{Path(j[2]).resolve().as_posix()}'\n" for j in jobs))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst)]
    if a.audio: cmd += ["-ss", f"{f0 / FPS}", "-t", f"{(f1 - f0) / FPS}", "-i", str(M1.AUDIO), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "copy", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    print("ok", out, f"{time.time() - T:.0f}s")

def _prep1(nw):
    T = time.time(); build_plate(*nw); print("placa", nw, f"{time.time() - T:.1f}s", flush=True)

if __name__ == "__main__":
    main()
