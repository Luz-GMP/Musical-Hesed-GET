"""MM-04 · Há Muito Tempo Atrás (Crianças Diante do Trono) · clipe da música inteira em gravura · v01 · ENSAIO.
LOCAL (_isaac/), não vai para o repo. Mesmo esquema do MM-07: imagens que trocam por seção, palavras-chave
(1–4 palavras, nunca a letra inteira) em pontos-chave e nos refrões. Tempos, cartelas e plano de imagens vêm de
_isaac/edicao/MM04_letra_refroes_tempos.json (PROVISÓRIO: sem ouvir a faixa, sem alinhamento de letra).

Imagens: _isaac/bases/MM04M_Q01_gravura.png ... Q08 (pedidas ao ChatGPT, ver _isaac/recados/PROMPTS-GPT-MM04-MUSICA.md).
Enquanto não existirem, cada quadro usa a base realista MM04_Q01_base.png com reenquadramento, luz própria
(trevas, amanhecer, glória) e um filtro de prévia na paleta D-63. Basta salvar as gravuras: o script troca sozinho.

Uso:
  python _isaac/scripts/mm04_musica_v01.py main [t0 t1]        -> RGB cru 1920x1080@30 no stdout (ver .sh)
  python _isaac/scripts/mm04_musica_v01.py loop                -> loop de 20 s do último quadro
  python _isaac/scripts/mm04_musica_v01.py main still 0,19,60 [guias]   -> JPGs em _isaac/work/stills
  python _isaac/scripts/mm04_musica_v01.py estado              -> lista quais gravuras existem
Motor: gen.py (parallax por profundidade, poeira, pulso), mm07.py (tipografia Uncial), mm05_a.finish (grão que ferve).
"""
import sys, os, math, json
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import gen, fx
import mm13_mm04  # noqa: F401  registra o canvas 'cover + nitidez' para chaves MM04*
import mm07 as M
from parallax import render
from mm05_a import finish

W, H, FPS = gen.W, gen.H, gen.FPS
ROOT, BASES = gen.ROOT, gen.BASES
JS = ROOT / "_isaac" / "edicao" / "MM04_letra_refroes_tempos.json"
D = json.load(open(JS, encoding="utf8"))
DUR = D["duracao_s"]; NF = int(math.floor(DUR * FPS))
GR = D["grade"]; BAR, DB0 = GR["compasso_s"], GR["primeiro_tempo_forte_s"]
STAGE_Y = D["zona_do_palco"]["y_min"]
ease, lerp = gen.ease, gen.lerp

NAVY = np.array([0x14, 0x2B, 0x49], np.float32); SHADOW = np.array([0x10, 0x1B, 0x29], np.float32)
AMBER = np.array([0xD3, 0xA1, 0x5B], np.float32); IVORY = np.array([0xE8, 0xDF, 0xCF], np.float32)
SUN = (0.95, 0.31)                                   # posição do sol na base (fração do quadro)

# ---------------------------------------------------------------- imagens (gravura ou reserva)
FB = "MM04B_Q01"; gen.IMG[FB] = BASES / "MM04_Q01_base.png"
HAVE = {}
for q in range(1, 9):
    k = f"MM04M_Q0{q}"; p = BASES / f"{k}_gravura.png"
    gen.IMG[k] = p; HAVE[f"Q0{q}"] = p.exists()

# câmera com a gravura pronta (movimento lento, sentido alternado) e reserva (reenquadramento na base única)
CAM = {
    "Q01": dict(z=(1.0, 1.05), dz=(0, 0.03), dx=(-0.004, 0.004)),
    "Q02": dict(z=(1.0, 1.07), dz=(0, 0.04), off=((0, 0), (0.015, -0.01))),
    "Q03": dict(z=(1.06, 1.0), dx=(0.008, -0.008), dz=(0.03, 0)),
    "Q04": dict(z=(1.0, 1.06), dx=(-0.008, 0.008), dz=(0, 0.035)),
    "Q05": dict(z=(1.0, 1.08), dx=(-0.006, 0.006), dz=(0, 0.04)),
    "Q05b": dict(z=(1.08, 1.0), dx=(0.006, -0.006), dz=(0.04, 0.0), off=((0.02, 0), (0, 0))),
    "Q06": dict(z=(1.0, 1.06), dz=(0, 0.04), off=((0, 0), (-0.01, 0))),
    "Q07": dict(z=(1.06, 1.0), dx=(-0.006, 0.006), dz=(0.03, 0)),
    "Q08": dict(z=(1.0, 1.04), dx=(-0.004, 0.0), dz=(0, 0.0)),        # termina em z=1,04 parado = 1º quadro do loop
}
CAM_FB = {
    "Q01": dict(z=(1.0, 1.04), dz=(0, 0.02)),
    "Q02": dict(z=(1.04, 1.08), dz=(0.0, 0.03), off=((0, 0), (0.01, -0.01))),
    "Q03": dict(z=(1.24, 1.30), dx=(-0.006, 0.006), off=((0.0, 0.07), (0.01, 0.065))),     # rio no primeiro plano
    "Q04": dict(z=(1.32, 1.26), dx=(0.008, -0.008), off=((0.085, 0.03), (0.07, 0.03))),    # margem direita, arbustos
    "Q05": dict(z=(1.0, 1.07), dx=(-0.006, 0.006), dz=(0, 0.04)),
    "Q05b": dict(z=(1.07, 1.0), dx=(0.006, -0.006), dz=(0.04, 0.0)),
    "Q06": dict(z=(1.30, 1.25), dx=(0.006, -0.006), off=((-0.095, 0.0), (-0.085, 0.01))),  # a árvore (lugar do homem)
    "Q07": dict(z=(1.22, 1.28), dx=(-0.006, 0.006), off=((0.0, 0.02), (0.01, 0.02))),      # rio ao fundo (lugar do casal)
    "Q08": dict(z=(1.0, 1.04), dx=(-0.004, 0.0), dz=(0, 0.0)),
}
GRADE_FB = {"Q01": "trevas", "Q02": "amanhecer", "Q08": "gloria"}
MOTES = dict(gen.MOTES, n=70, alpha=0.4)
DARKMOTES = dict(gen.MOTES, n=50, alpha=0.18, color=(200, 214, 255), speed=8.0)

_prev = {}
def prev_gravura(img):
    """Filtro de PRÉVIA (só na reserva): mapa de gradiente na paleta D-63 + hachura diagonal leve nas sombras."""
    g = (img @ np.array([0.299, 0.587, 0.114], np.float32)) / 255
    stops = np.array([0.0, 0.32, 0.62, 0.86, 1.0], np.float32)
    cols = np.stack([SHADOW, NAVY, AMBER * 0.92, AMBER, IVORY]).astype(np.float32)
    gm = np.stack([np.interp(g, stops, cols[:, c]) for c in range(3)], -1)
    cool_cols = np.stack([SHADOW, NAVY, np.array([0x5E, 0x78, 0x9C], np.float32), np.array([0xA9, 0xB8, 0xC8], np.float32), IVORY])
    gc = np.stack([np.interp(g, stops, cool_cols[:, c]) for c in range(3)], -1)
    cool = cv2.GaussianBlur(np.clip((img[..., 2] - img[..., 0]) / 70, 0, 1), (0, 0), 3)[..., None]   # céu e água ficam azuis
    gm = gm * (1 - cool) + gc * cool
    desat = img * 0.45 + (g[..., None] * 255) * 0.55
    out = gm * 0.72 + desat * np.array([0.80, 0.86, 1.0], np.float32) * 0.28
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]].astype(np.float32)
    h1 = (np.sin((xx + yy) * (2 * math.pi / 7.0)) > 0.55).astype(np.float32)
    h2 = (np.sin((xx - yy) * (2 * math.pi / 7.0)) > 0.65).astype(np.float32)
    hat = cv2.GaussianBlur(h1 * np.clip((0.62 - g) / 0.4, 0, 1) + h2 * np.clip((0.36 - g) / 0.3, 0, 1), (0, 0), 0.7)
    return np.clip(out * (1 - 0.28 * hat[..., None]), 0, 255).astype(np.float32)

def scene(q):
    """(base, profundidade, é_reserva). Q05b é Q05 com outro movimento. Q08 sem gravura usa Q05 (se houver) ou a base."""
    qq = "Q05" if q == "Q05b" else q
    if HAVE.get(qq):
        S = gen.scene(f"MM04M_{qq}"); return S["base"], S["d"], False
    # Escolha do usuario (28/11): sem figuras Q06/Q07; sustentar o jardim em gravura.
    if qq in ("Q06", "Q07") and HAVE.get("Q05"):
        S = gen.scene("MM04M_Q05"); return S["base"], S["d"], False
    if qq == "Q08" and HAVE.get("Q05"):
        S = gen.scene("MM04M_Q05"); return S["base"], S["d"], "Q05"
    if FB not in _prev:
        S = gen.scene(FB); _prev[FB] = (prev_gravura(S["base"]), S["d"])
    b, d = _prev[FB]; return b, d, True

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
R_SUN = np.sqrt(((XX / W - SUN[0]) * 16 / 9) ** 2 + (YY / H - SUN[1]) ** 2)

def grade(fr, kind, u, t=0.0):
    """luz própria dos quadros de reserva (com a gravura pronta, a luz já vem desenhada)."""
    lum = (fr @ np.array([0.299, 0.587, 0.114], np.float32))[..., None] / 255
    if kind == "trevas":                              # terra sem forma: quase só azul-noturno, um vestígio de relevo
        dark = SHADOW * (0.55 + 0.9 * lum) + NAVY * 0.35 * lum
        return dark * (0.85 + 0.15 * np.exp(-((YY / H - 0.62) ** 2) / 0.02))[..., None]
    if kind == "amanhecer":                           # 'haja luz': a luz se espalha do alto à direita em ~4 s
        k = ease((t - D["impact_frame"]["t"] + 0.6) / 4.0)
        reach = 0.1 + 1.9 * k
        m = np.clip((reach - R_SUN) / 0.45, 0, 1)[..., None]; m = m * m * (3 - 2 * m)
        dark = grade(fr, "trevas", u)
        lit = fr * (0.75 + 0.25 * k) + AMBER * 0.16 * np.exp(-(R_SUN / 0.35) ** 2)[..., None]
        return dark * (1 - m) + lit * m
    if kind == "gloria":                              # refrão final: mais calor nas luzes, nada estourado
        return fr * (1 - 0.18 * lum ** 2) + AMBER * (0.20 * lum ** 2) + IVORY * 0.04 * np.exp(-(R_SUN / 0.5) ** 2)[..., None]
    return fr

# ---------------------------------------------------------------- plano de imagens
class Seg:
    def __init__(self, im, i):
        self.q = im["quadro"]; self.t0, self.t1 = im["t0"], im["t1"]
        if self.q == "Q05" and i > 4: self.q = "Q05b"                 # 2ª aparição do jardim: outro movimento
        tr = im.get("transicao_saida") or {}
        self.out_kind, self.out_dur = tr.get("tipo", "tinta"), tr.get("dur", 3.0)
        self.pulse_win = im.get("pulso_compasso")
        self.in_dur = 0.0
        self.dust_k = "dark" if self.q == "Q01" else "motes"
SEGS = [Seg(im, i) for i, im in enumerate(D["plano_imagens"])]
for a, b in zip(SEGS[:-1], SEGS[1:]): b.in_dur = a.out_dur
LAST = SEGS[-1]

_dust = {}
def dust(kind, T=None):
    k = (kind, T)
    if k not in _dust: _dust[k] = fx.Dust(W, H, T=T, **(DARKMOTES if kind == "dark" else MOTES))
    return _dust[k]

def seg_frame(sg, t, loop_T=None):
    base, d, fb = scene(sg.q)
    a, b = sg.t0 - sg.in_dur / 2, sg.t1 + (sg.out_dur / 2 if sg is not LAST else 0)
    u = min(max((t - a) / (b - a), 0.0), 1.0)
    c = (CAM if fb is False else CAM_FB)[sg.q if not (fb == "Q05") else "Q08"]
    if loop_T:
        ph = 2 * math.pi * t / loop_T; kk = (1 - math.cos(ph)) / 2
        cam = (0.004 * math.sin(ph), 0.003 * math.sin(ph), 0.02 * kk)
        z, off = 1.04 + 0.025 * kk, (0.004 * math.sin(ph), 0.003 * math.sin(2 * ph))
    else:
        cam, z, off = gen.cam_of(c, u)
    fr = render(base, d, cam, W, H, zoom=z, off=off)
    if fb:
        kind = GRADE_FB.get("Q08" if fb == "Q05" else sg.q.rstrip("b"))
        if kind: fr = grade(fr, kind, 1.0 if loop_T else u, t)
    tl = (t if loop_T else t - LAST.t1) if sg is LAST else t           # último quadro: fase presa ao loop (emenda)
    fr = fx.pulse(fr, tl, amt=0.035 if sg.q != "Q01" else 0.0, period=5.0)
    T = 20.0 if sg is LAST else None
    return dust(sg.dust_k, T).add(fr, tl % 20.0 if T else t)

def ink_mix(a, b, u, nz):
    """fusão 'tinta': a imagem nova entra por manchas orgânicas (ruído), devagar."""
    e = ease(u); m = np.clip((e - nz) / 0.25 + e, 0, 1)
    m = m * m * (3 - 2 * m)
    return a * (1 - m[..., None]) + b * m[..., None]

def light_mix(a, b, u):
    """'haja luz': a imagem nova se abre a partir do sol (alto à direita)."""
    e = ease(u); reach = 0.05 + 2.2 * e
    m = np.clip((reach - R_SUN) / 0.35, 0, 1); m = m * m * (3 - 2 * m)
    return a * (1 - m[..., None]) + b * m[..., None]

_rng = np.random.default_rng(5)
NZ = cv2.GaussianBlur(_rng.random((H // 10, W // 10)).astype(np.float32), (0, 0), 2.5)
NZ = cv2.resize((NZ - NZ.min()) / (NZ.max() - NZ.min()), (W, H), interpolation=cv2.INTER_CUBIC)

def picture(t):
    for i, sg in enumerate(SEGS):
        nxt = SEGS[i + 1] if i + 1 < len(SEGS) else None
        if nxt and abs(t - sg.t1) < sg.out_dur / 2:
            u = (t - (sg.t1 - sg.out_dur / 2)) / sg.out_dur
            A, B = seg_frame(sg, t), seg_frame(nxt, t)
            return light_mix(A, B, u) if sg.out_kind == "luz" else ink_mix(A, B, u, NZ)
        if sg.t0 <= t < sg.t1 or (nxt is None and t >= sg.t0):
            return seg_frame(sg, t)
    return seg_frame(SEGS[0], t)

def bar_pulse(fr, t):
    """respiração no tempo forte, só nos refrões (sutil: realça os claros por ~0,35 s)."""
    if not any(sg.pulse_win and sg.pulse_win[0] <= t < sg.pulse_win[1] for sg in SEGS): return fr
    n = math.floor((t - DB0) / BAR); tb = DB0 + n * BAR
    p = math.exp(-(t - tb) / 0.35)
    lum = (fr @ np.array([0.299, 0.587, 0.114], np.float32)) / 255
    return fr * (1 + 0.03 * p * (lum[..., None] ** 2))

def impact(fr, t):
    """único impact frame da peça: clarão dourado suave em 'haja luz' (não é negativo, não pisca)."""
    ti = D["impact_frame"]["t"]; dt = t - ti
    if dt < -0.10 or dt > 1.6: return fr
    k = (dt + 0.10) / 0.10 if dt < 0 else math.exp(-dt / 0.4)
    glow = np.exp(-(R_SUN / 0.75) ** 2)[..., None]                    # nasce do sol, quase não toca o chão (palco)
    return fr + (IVORY * 0.5 + AMBER * 0.5) * (0.55 * k) * (0.08 + 0.92 * glow)

# ---------------------------------------------------------------- cartelas (palavras-chave)
def sst(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def eout(x, p=3): x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** p

class Card:
    def __init__(self, c):
        self.txt, self.t_on, self.t_off, self.st = c["texto"], c["t_inicio"], c["t_fim"], c["estilo"]
        self.sz = int(round(c["tamanho"] * H)); self.x, self.y = c["pos"][0] * W, c["pos"][1] * H
        f = M.font(self.sz)
        self.whole, self.ax, self.ay = M.glyph_sprite(self.txt, self.sz)
        self.width = f.getlength(self.txt); self.cap = self.sz * 0.70
        self.adv = [f.getlength(ch) for ch in self.txt]; self.xs = np.cumsum([0] + self.adv[:-1])
        self.sp = {ch: M.glyph_sprite(ch, self.sz) for ch in set(self.txt) if ch != " "}
        self.blur = [cv2.GaussianBlur(self.whole, (0, 0), self.sz * k) for k in (0.04, 0.10)]
        if self.width * 1.06 > 0.9 * W:                               # nunca maior que 90% da largura
            self.scale0 = 0.9 * W / (self.width * 1.06)
        else: self.scale0 = 1.0

    def box(self, s=1.0):
        w = self.width * s * self.scale0 * 1.06; h = self.sz * 0.95 * s * self.scale0
        return (self.x - w / 2, self.y - h * 0.62, self.x + w / 2, self.y + h * 0.38)

    def draw(self, t, cv):
        u = t - self.t_on
        if u < 0 or t > self.t_off + 0.05: return False
        oe = self.t_off - t; a_out = sst(oe / 0.6); oy = -0.05 * self.sz * (1 - a_out)
        s = self.scale0 * (1 + 0.012 * u); cx, cy = self.x, self.y + oy - 2.0 * u
        Mw = lambda sc=1.0, ox=0.0: M.sprite_M(self.ax + self.width / 2, self.ay - self.cap / 2, cx + ox, cy, s * sc, 0.0, 1.0)
        st = self.st
        if st == "foco":                                              # desfoque que foca, devagar
            k = eout(u / 0.9, 3); al = sst(u / 0.3) * a_out
            M.place(self.whole, Mw(1 + 0.05 * (1 - k)), cv, 1.0, al * k)
            M.place(self.blur[0], Mw(1 + 0.05 * (1 - k)), cv, 1.0, al * (1 - k) * min(1, 2 * k + .3))
            M.place(self.blur[1], Mw(1 + 0.05 * (1 - k)), cv, 1.0, al * (1 - k) * max(0, 1 - 2 * k))
        elif st == "luz":                                             # nasce do brilho (haja luz)
            k = eout(u / 1.1, 3); al = sst(u / 0.25) * a_out
            M.place(self.blur[1], Mw(1.10 - 0.08 * k), cv, 1.0, al * 0.9 * (1 - 0.6 * k))
            M.place(self.whole, Mw(1.08 - 0.08 * k), cv, 1.0, al * sst(u / 0.6))
        elif st == "tinta":                                           # a tinta corre da esquerda para a direita
            k = eout(u / 1.0, 2)
            if k >= 0.999: M.place(self.whole, Mw(), cv, 1.0, a_out)
            else:
                spr = self.whole.copy(); h, w = spr.shape[:2]
                xx = np.arange(w, dtype=np.float32)[None, :] / w; yy = np.arange(h, dtype=np.float32)[:, None] / h
                edge = -0.15 + 1.3 * k + 0.05 * np.sin(yy * 17 + len(self.txt)) + 0.03 * np.sin(yy * 41)
                spr = spr * np.clip((edge - xx) / 0.06, 0, 1)[..., None]
                M.place(spr, Mw(), cv, 1.0, a_out)
        else:                                                         # tracking: as letras se aproximam até o normal
            k = eout(u / 1.3, 3); al = sst(u / 0.45) * a_out; spread = 0.7 + 0.3 * k
            for i, ch in enumerate(self.txt):
                if ch == " ": continue
                spr, ax, ay = self.sp[ch]
                lx = (self.xs[i] + self.adv[i] / 2 - self.width / 2) * s * spread
                M.place(spr, M.sprite_M(ax + self.adv[i] / 2, ay - self.cap / 2, cx + lx, cy, s, 0.0, 1.0), cv, 1.0, al)
        return True

CARDS = [Card(c) for c in D["cartelas"]]

def text_layer(t, fr):
    cv = np.zeros((H, W, 4), np.float32); on = False
    for c in CARDS: on |= c.draw(t, cv)
    if not on: return fr
    a = cv2.resize(cv[..., 3], (W // 4, H // 4), interpolation=cv2.INTER_AREA) / 255
    halo = cv2.resize(cv2.GaussianBlur(a, (0, 0), 9), (W, H), interpolation=cv2.INTER_LINEAR)
    halo = np.clip(halo * 1.8, 0, 1)[..., None] * 0.6                 # sombra azul-noturno atrás da palavra (leitura)
    fr = fr * (1 - halo) + SHADOW * halo
    return cv[..., :3] + fr * (1 - cv[..., 3:4] / 255)

# ---------------------------------------------------------------- quadro
def frame(f, guides=False):
    t = f / FPS
    fr = picture(t)
    fr = bar_pulse(fr, t)
    fr = impact(fr, t)
    fr = text_layer(t, fr)
    if t < 2.2: fr = fr * ease(t / 2.2)                                # entra junto com o fade-in da faixa
    fr = finish(fr, np.random.default_rng(9000 + f), f, W, H)
    if guides:
        fr = np.ascontiguousarray(np.clip(fr, 0, 255).astype(np.uint8)); y = int(STAGE_Y * H); fr[y:y + 3] = (220, 60, 60)
        cv2.putText(fr, f"t={t:6.2f}s  zona do palco abaixo da linha", (30, y - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (220, 60, 60), 2)
        for c in CARDS:
            if c.t_on <= t <= c.t_off:
                x0, y0, x1, y1 = [int(v) for v in c.box(1 + 0.012 * (t - c.t_on))]
                cv2.rectangle(fr, (x0, y0), (x1, y1), (90, 220, 90), 2)
    return fr

def loop_frame(f):
    T = 20.0; t = f / FPS
    fr = seg_frame(LAST, t, loop_T=T)
    return finish(fr, np.random.default_rng(70000 + f), f, W, H)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "estado":
        for q, ok in HAVE.items():
            fallback = "usa Q05 em gravura" if q in ("Q06", "Q07", "Q08") and HAVE.get("Q05") else "usa a base realista com reenquadramento"
            print(f"MM04M_{q}_gravura.png", "OK" if ok else f"ausente ({fallback})")
        sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        guides = len(sys.argv) > 4 and sys.argv[4] == "guias"
        out = gen.WORK / "stills"; out.mkdir(parents=True, exist_ok=True)
        for x in sys.argv[3].split(","):
            f = min(int(round(float(x) * FPS)), NF - 1)
            fr = loop_frame(f) if mode == "loop" else frame(f, guides)
            nm = f"mm04m_{mode}_{f / FPS:06.2f}{'_guias' if guides else ''}.jpg"
            cv2.imwrite(str(out / nm), cv2.cvtColor(np.clip(fr, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
            print(nm, file=sys.stderr)
        sys.exit()
    o = sys.stdout.buffer
    if mode == "loop":
        for f in range(int(20 * FPS)): o.write(np.clip(loop_frame(f), 0, 255).astype(np.uint8).tobytes())
    else:
        f0 = int(round(float(sys.argv[2]) * FPS)) if len(sys.argv) > 3 else 0
        f1 = int(round(float(sys.argv[3]) * FPS)) if len(sys.argv) > 3 else NF
        for f in range(f0, min(f1, NF)): o.write(np.clip(frame(f), 0, 255).astype(np.uint8).tobytes())
