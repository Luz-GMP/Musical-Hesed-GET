"""MM-11 · Luz do Mundo (Fernandinho) · v02 · ENSAIO: letra completa no refrão, câmera dinâmica no vídeo todo, refrão como clímax.
Base = mm11_musica_v01.py (intocado). Extras em _isaac/edicao/MM11_v02_letra_dinamismo.json (tempos das palavras ESTIMADOS).

(v01) MM-11 · Luz do Mundo (Fernandinho) · clipe da música inteira em gravura, com PARALLAX POR CAMADAS · v01 · ENSAIO.
LOCAL (_isaac/), não vai para o repo. Mesmo esquema do MM-04/MM-07: imagens que trocam por seção, palavras-chave
(1–4 palavras, nunca a letra inteira) em pontos-chave e nos refrões. Tempos, cartelas e plano de imagens vêm de
_isaac/edicao/MM11_letra_refroes_tempos.json (PROVISÓRIO: sem ouvir a faixa, sem alinhamento de letra).
Conceito visual = PROPOSTA, não aprovada; não substitui o "mundinho" (D-65).

Imagens (ver _isaac/recados/PROMPTS-GPT-MM11-MUSICA.md), em _isaac/bases/:
  MM11M_Qxx_ref.png    composição completa (1º passo de cada conjunto; também é a reserva de imagem única)
  MM11M_Qxx_fundo.png  cena inteira SEM os elementos de meio/frente (opaca)
  MM11M_Qxx_meio.png   / _frente.png   elementos sólidos sobre verde #00FF00 (chroma) OU luz sobre preto (screen)
  MM11M_Qxx_luz.png    opcional: luz sobre preto (screen), pode ser revelada no tempo (JSON "revelar_luz")
Ordem de uso por quadro: (1) fundo+meio+frente presentes → composição em camadas com deslocamento diferencial;
(2) falta alguma → _ref.png como imagem única com profundidade (Depth Anything, gen.py); (3) sem _ref → gravura do
MM-10 indicada em "reserva" (só para a peça funcionar HOJE; repete imagens da MM-10).

Uso:
  python _isaac/scripts/mm11_musica_v01.py main [t0 t1]                 -> RGB cru 1920x1080@30 no stdout (ver .sh)
  python _isaac/scripts/mm11_musica_v01.py main still 0,20,60 [guias]   -> JPGs mm11m_* em _isaac/work/stills
  python _isaac/scripts/mm11_musica_v01.py estado                       -> o que existe e qual caminho cada quadro usa
  python _isaac/scripts/mm11_musica_v01.py recorte Q03                  -> folha de conferência do recorte das camadas
  --bases DIR (antes do modo) troca a pasta das imagens (teste com camadas sintéticas)
Motor: gen.py (profundidade, poeira, pulso), mm07.py (tipografia Uncial), mm05_a.finish (grão que ferve).
"""
import sys, os, math, json
from pathlib import Path
from collections import OrderedDict
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import gen, fx
import mm07 as M
from parallax import render
from mm05_a import finish

ARGS = sys.argv[1:]
if "--bases" in ARGS:
    i = ARGS.index("--bases"); BASES = Path(ARGS[i + 1]); del ARGS[i:i + 2]
else:
    BASES = gen.BASES
W, H, FPS = gen.W, gen.H, gen.FPS
NW, NH = gen.NW, gen.NH
ROOT = gen.ROOT
JS = ROOT / "_isaac" / "edicao" / "MM11_letra_refroes_tempos.json"
D = json.load(open(JS, encoding="utf8"))
E = json.load(open(ROOT / "_isaac" / "edicao" / "MM11_v02_letra_dinamismo.json", encoding="utf8"))
D["cartelas"] = [c for c in D["cartelas"] if c["secao"] not in ("refrao1", "refrao_final")]   # as palavras-chave do refrão dão lugar à letra inteira
D["pulso_na_batida"] = dict(D["pulso_na_batida"], janelas=E["pulso_batida"]["janelas"], amt=E["pulso_batida"]["amt"])
DIN = E["dinamismo"]
DUR = D["duracao_s"]; NF = int(math.floor(DUR * FPS))
GR = D["grade"]; BEAT, PH = GR["batida_s"], GR["fase_da_batida_s"]
STAGE_Y = D["zona_do_palco"]["y_min"]
ease, lerp = gen.ease, gen.lerp

NAVY = np.array([0x14, 0x2B, 0x49], np.float32); SHADOW = np.array([0x10, 0x1B, 0x29], np.float32)
AMBER = np.array([0xD3, 0xA1, 0x5B], np.float32); IVORY = np.array([0xE8, 0xDF, 0xCF], np.float32)
WHITEHOT = np.array([0xF6, 0xEB, 0xD2], np.float32)                 # acento proposto: marfim luminoso

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
_rng = np.random.default_rng(11)
NZ = cv2.GaussianBlur(_rng.random((H // 10, W // 10)).astype(np.float32), (0, 0), 2.5)
NZ = cv2.resize((NZ - NZ.min()) / (NZ.max() - NZ.min()), (W, H), interpolation=cv2.INTER_CUBIC)

def radial(p, s=1.0):
    return np.sqrt(((XX / W - p[0]) * 16 / 9) ** 2 + (YY / H - p[1]) ** 2) / s

# ---------------------------------------------------------------- imagens: reservas do MM-10
GRV = gen.ST / "_gravura-ensaio" / "MM-10"
for k in ("Q01", "Q02", "Q06", "Q07", "Q12"):
    gen.IMG[f"MM10_{k}"] = GRV / f"MM10-{k}-gravura.png"
OPEN = "MM11_ABERTURA"; gen.IMG[OPEN] = ROOT / D["abertura"]["imagem_mm10"]

def lpath(q, name): return BASES / f"MM11M_{q}_{name}.png"

# ---------------------------------------------------------------- camadas: leitura, recorte e alinhamento
def load_rgb(p):
    im = cv2.imread(str(p), cv2.IMREAD_UNCHANGED)
    if im is None: raise FileNotFoundError(p)
    if im.ndim == 3 and im.shape[2] == 4:                             # PNG com alpha de verdade: usa direto
        a = im[..., 3].astype(np.float32) / 255
        return cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2RGB).astype(np.float32), a
    if im.ndim == 2: im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32), None

def cover(im, interp=cv2.INTER_AREA):
    """mesmo recorte para todas as camadas: cobre NW×NH, centrado (como gen.canvas)."""
    h, w = im.shape[:2]; s = max(NW / w, NH / h)
    r = cv2.resize(im, (int(w * s + .5), int(h * s + .5)), interpolation=cv2.INTER_CUBIC if s > 1 else interp)
    x0 = (r.shape[1] - NW) // 2; y0 = (r.shape[0] - NH) // 2
    return np.clip(r[y0:y0 + NH, x0:x0 + NW], 0, 255).astype(np.float32)

def border(im, f=0.02):
    h, w = im.shape[:2]; b = max(2, int(min(h, w) * f))
    return np.concatenate([im[:b].reshape(-1, 3), im[-b:].reshape(-1, 3), im[:, :b].reshape(-1, 3), im[:, -b:].reshape(-1, 3)])

def detect_mode(im):
    """verde chapado na borda → chroma; preto → screen; senão opaca."""
    bd = border(im); med = np.median(bd, 0)
    if med[1] > 120 and med[1] - max(med[0], med[2]) > 70: return "chroma"
    if med.max() < 40: return "screen"
    return "opaca"

def key_chroma(im):
    """recorte por dominância do verde (robusto a verde irregular do GPT), fecha furos entre hachuras,
    tira a franja verde (despill) e devolve (rgb, alpha) com alpha em 0..1."""
    R, G, B = im[..., 0], im[..., 1], im[..., 2]
    gd = G - np.maximum(R, B)
    k0 = float(np.median(np.clip(border(im)[:, 1] - np.maximum(border(im)[:, 0], border(im)[:, 2]), 0, 255)))
    k0 = max(k0, 60.0)
    lo, hi = 0.18 * k0, 0.55 * k0                                     # gd<=lo: elemento; gd>=hi: fundo verde
    a0 = np.clip((hi - gd) / (hi - lo), 0, 1).astype(np.float32)
    s = max(3, int(round(min(im.shape[:2]) * 0.004)) | 1)              # ~4 px a 1000 px de altura
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (s, s))
    a = cv2.morphologyEx(a0, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))   # tira pontinhos
    a = np.maximum(a, cv2.morphologyEx(a, cv2.MORPH_CLOSE, ker))      # fecha furos finos entre hachuras
    # furos fechados (verde cercado pelo elemento, sem contato com a borda) e pequenos: preenche
    bg = (a < 0.5).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(bg, 8)
    hh, ww = a.shape; amax = 0.0015 * hh * ww
    edge_lab = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist())
    small = np.array([i not in edge_lab and st[i, cv2.CC_STAT_AREA] < amax for i in range(n)])
    small[0] = False                                                   # rótulo 0 = o próprio elemento
    a = np.where(small[lab] & (bg > 0), 1.0, a).astype(np.float32)
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((2, 2), np.uint8)), (0, 0), 0.8)   # come 1 px da franja e suaviza
    # 'desmistura' da franja: pixel = (1-b)*elemento + b*verde, com b estimado pela dominância do verde
    K = np.median(border(im), 0).astype(np.float32)
    b = np.clip(gd / k0, 0, 0.85)[..., None]
    rgb = np.clip((im - b * K) / (1 - b), 0, 255)
    rgb[..., 1] = np.minimum(rgb[..., 1], np.maximum(rgb[..., 0], rgb[..., 2]) + 6)   # trava final contra verde
    # furos fechados: a cor vem dos vizinhos do próprio elemento (convolução normalizada), nunca do verde
    w0 = cv2.GaussianBlur(a0, (0, 0), s); num = cv2.GaussianBlur(rgb * a0[..., None], (0, 0), s)
    fill = num / np.maximum(w0, 1e-4)[..., None]
    wgt = np.where(a >= 0.99, a0 ** 3, a0)[..., None]                 # no interior, pixel meio-verde puxa mais a cor vizinha
    rgb = rgb * wgt + fill * (1 - wgt)
    return np.clip(rgb, 0, 255).astype(np.float32), np.clip(a, 0, 1).astype(np.float32)

def key_screen(im):
    """luz sobre preto: tira o preto 'quase preto' do GPT (ponto de preto pela borda) e devolve RGB para 'screen'."""
    bp = np.percentile(border(im), 90, axis=0)
    return np.clip((im - bp) / np.maximum(255 - bp, 1) * 255, 0, 255).astype(np.float32)

def align_to(ref, rgb, alpha, name=""):
    """alinha a camada à composição completa (_ref): pontos SIFT só dentro do elemento, casamento com teste de razão,
    similaridade (escala+rotação+deslocamento) por RANSAC. Recusa ajuste absurdo ou com poucos pontos."""
    s = 0.5
    g_ref = cv2.resize(cv2.cvtColor(np.clip(ref, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY), None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    g_in = cv2.resize(cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY), None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    msk = None
    if alpha is not None:
        msk = (cv2.erode(cv2.resize(alpha, (g_in.shape[1], g_in.shape[0])), np.ones((5, 5), np.uint8)) > 0.6).astype(np.uint8) * 255
        if (msk > 0).mean() < 0.005: return rgb, alpha, "sem área para alinhar"
    det = cv2.SIFT_create(nfeatures=3000)
    k1, d1 = det.detectAndCompute(g_in, msk); k2, d2 = det.detectAndCompute(g_ref, None)
    if d1 is None or d2 is None or len(k1) < 12: return rgb, alpha, "poucos pontos (sem alinhamento)"
    mt = cv2.BFMatcher(cv2.NORM_L2).knnMatch(d1, d2, k=2)
    good = [m[0] for m in mt if len(m) == 2 and m[0].distance < 0.8 * m[1].distance]
    if len(good) < 12: return rgb, alpha, f"poucos pares ({len(good)}) (sem alinhamento)"
    p1 = np.float32([k1[m.queryIdx].pt for m in good]) / s; p2 = np.float32([k2[m.trainIdx].pt for m in good]) / s
    A, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=4.0, maxIters=4000)
    if A is None or inl.sum() < 12: return rgb, alpha, "RANSAC sem consenso (sem alinhamento)"
    sc = math.sqrt(abs(np.linalg.det(A[:, :2])))
    hh, ww = rgb.shape[:2]
    cxy = A[:, :2] @ np.array([ww / 2, hh / 2]) + A[:, 2] - np.array([ww / 2, hh / 2])     # deslocamento do centro
    if abs(sc - 1) > 0.05 or abs(cxy[0]) > 0.06 * ww or abs(cxy[1]) > 0.06 * hh:
        return rgb, alpha, f"ajuste recusado (escala {sc:.3f}, desloc {cxy[0]:.0f},{cxy[1]:.0f} px, {int(inl.sum())} pares)"
    if abs(sc - 1) < 0.002 and np.abs(cxy).max() < 1.0: return rgb, alpha, f"já alinhada ({int(inl.sum())} pares)"
    A = A.astype(np.float32)
    rgb = cv2.warpAffine(rgb, A, (ww, hh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if alpha is not None:
        alpha = cv2.warpAffine(alpha, A, (ww, hh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)   # elemento que toca a borda continua
    return rgb, alpha, f"alinhada (escala {sc:.4f}, desloc centro {cxy[0]:+.1f},{cxy[1]:+.1f} px, {int(inl.sum())} pares)"

PLAN = {im["quadro"]: im for im in D["plano_imagens"]}
ORDER = ("fundo", "meio", "frente", "luz")

def layer_file(q, name):
    """arquivo da camada, seguindo 'herda' (ex.: Q04 usa o meio do Q03)."""
    p = lpath(q, name)
    if p.exists(): return p
    h = PLAN[q].get("herda", {}).get(name)
    return lpath(h, name) if h and lpath(h, name).exists() else None

def path_of(q):
    """'camadas' | 'ref' | 'reserva' — qual caminho o quadro usa com os arquivos de hoje."""
    need = [n for n in ("fundo", "meio", "frente") if n in PLAN[q]["camadas"]]
    if all(layer_file(q, n) for n in need): return "camadas"
    return "ref" if lpath(q, "ref").exists() else "reserva"

_sets = OrderedDict(); LOG = {}
def layer_set(q):
    """carrega/recorta/alinha as camadas do quadro (cache dos 3 últimos)."""
    if q in _sets: _sets.move_to_end(q); return _sets[q]
    ref = None
    if lpath(q, "ref").exists(): ref = load_rgb(lpath(q, "ref"))[0]
    out = []
    for n in ORDER:
        if n not in PLAN[q]["camadas"]: continue
        p = layer_file(q, n)
        if p is None: continue
        im, a = load_rgb(p)
        mode = PLAN[q].get("modos", {}).get(n) or ("alpha" if a is not None else ("opaca" if n == "fundo" else detect_mode(im)))
        if mode == "chroma": im, a = key_chroma(im)
        elif mode == "screen": im, a = key_screen(im), None
        msg = ""
        if ref is not None and n != "fundo" and ref.shape[:2] == im.shape[:2] and p.name.startswith(f"MM11M_{q}_"):
            if mode == "screen":                                        # luz: alinha pelas áreas claras
                lm = (cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_RGB2GRAY) > 40).astype(np.float32)
                im, _, msg = align_to(ref, im, lm)
            else:
                im, a, msg = align_to(ref, im, a)
        LOG[(q, n)] = f"{p.name}: {mode}" + (f"; {msg}" if msg else "")
        rgb = cover(im); al = None if a is None else np.clip(cover(np.repeat(a[..., None], 3, 2))[..., 0], 0, 1)
        out.append(dict(name=n, rgb=rgb, a=al, mode=mode, speed=float(PLAN[q]["camadas"][n])))
    _sets[q] = out
    while len(_sets) > 3: _sets.popitem(last=False)
    return out

def warp_layer(L, cam, z, off):
    """deslocamento diferencial: quanto maior a 'speed' da camada, mais ela anda e cresce no push-in."""
    dx, dy, dz = cam; sp = L["speed"]
    sc = z * (1 + dz * (0.25 + 0.75 * sp))
    cx, cy = NW / 2 + off[0] * NW, NH / 2 + off[1] * NH
    tx, ty = dx * NW * sp * 0.96 * sc, dy * NW * sp * 0.96 * sc
    Mx = np.float32([[sc, 0, W / 2 - sc * cx + tx], [0, sc, H / 2 - sc * cy + ty]])
    bm = cv2.BORDER_REFLECT if L["name"] == "fundo" else cv2.BORDER_CONSTANT
    rgb = cv2.warpAffine(L["rgb"], Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=bm)
    a = None if L["a"] is None else cv2.warpAffine(L["a"], Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return rgb, a

def reveal_mask(rv, t):
    if not rv: return 1.0
    k = ease((t - rv["t0"]) / rv["dur"])
    if k <= 0: return 0.0
    if k >= 1: return 1.0
    v = {"do_alto": YY / H, "esq_dir": XX / W}.get(rv["modo"], radial((0.5, 0.3)) / 1.2)
    v = v * 0.75 + NZ * 0.25
    return np.clip((k * 1.3 - v) / 0.18, 0, 1)

def compose_layers(sg, S, cam, z, off, t, dust=None):
    fr = None
    for L in S:
        rgb, a = warp_layer(L, cam, z, off)
        if fr is None: fr = rgb; continue
        if L["name"] == "frente" and dust is not None: fr = dust(fr)            # poeira ENTRE meio e frente
        if L["mode"] == "screen":
            m = reveal_mask(sg.rv, t) if L["name"] == "luz" else 1.0
            lit = rgb * (m[..., None] if isinstance(m, np.ndarray) else m)
            fr = 255 - (255 - fr) * (255 - lit) / 255
        elif a is not None:
            if L["name"] == "luz": a = a * reveal_mask(sg.rv, t)
            fr = fr * (1 - a[..., None]) + rgb * a[..., None]
        else:
            fr = rgb
    if dust is not None and not any(L["name"] == "frente" for L in S): fr = dust(fr)
    return fr

# ---------------------------------------------------------------- imagem única (ref ou reserva) com profundidade
_prev = {}
def single(sg):
    if sg.path == "ref":
        key = f"MM11M_{sg.q}_REF"; gen.IMG[key] = lpath(sg.q, "ref")
    else:
        key = sg.fb["img"]
    S = gen.scene(key); return S["base"], S["d"]

def grade(fr, sg, t):
    """luz própria só nos quadros de reserva (a gravura do MM-10 não foi desenhada para esta música)."""
    kind = sg.fb.get("luz") if sg.path == "reserva" else None
    if not kind: return fr
    lum = (fr @ np.array([0.299, 0.587, 0.114], np.float32))[..., None] / 255
    R = sg.R
    if kind in ("trevas_luz", "noite"):
        dark = SHADOW * (0.75 + 1.2 * lum) + NAVY * 0.5 * lum              # trevas com detalhe, nunca preto chapado (LED)
        if kind == "noite": return fr * 0.35 + dark * 0.65
        k = ease((t - sg.rv["t0"]) / sg.rv["dur"]) if sg.rv else 0.0
        reach = 0.05 + 1.6 * k
        m = np.clip((reach - R) / 0.4, 0, 1)[..., None]; m = m * m * (3 - 2 * m)
        lit = fr * (0.8 + 0.2 * k) + WHITEHOT * 0.18 * np.exp(-(R / 0.3) ** 2)[..., None]
        return dark * (1 - m) + lit * m
    if kind == "amanhecer":
        u = (t - sg.t0) / (sg.t1 - sg.t0)
        reach = 0.2 + 1.8 * ease(u / 0.8)
        m = np.clip((reach - R) / 0.5, 0, 1)[..., None]; m = m * m * (3 - 2 * m)
        dark = SHADOW * (0.55 + 0.9 * lum) + NAVY * 0.35 * lum
        return dark * (1 - m) + (fr + AMBER * 0.10 * np.exp(-(R / 0.35) ** 2)[..., None]) * m
    if kind == "gloria":
        return fr * (1 - 0.15 * lum ** 2) + AMBER * (0.16 * lum ** 2) + WHITEHOT * 0.05 * np.exp(-(R / 0.5) ** 2)[..., None]
    return fr

# ---------------------------------------------------------------- plano
def sst(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
DUSTS = {"estrelas": dict(gen.STARS, n=120, alpha=0.7), "motes": dict(gen.MOTES, n=70, alpha=0.4),
         "escura": dict(gen.MOTES, n=50, alpha=0.18, color=(200, 214, 255), speed=8.0), "brasas": dict(gen.EMBER, n=45, alpha=0.5)}
_dust = {}
def dust_of(kind):
    if kind not in _dust: _dust[kind] = fx.Dust(W, H, **DUSTS[kind])
    return _dust[kind]

class Seg:
    def __init__(self, im):
        self.q = im["quadro"]; self.t0, self.t1 = im["t0"], im["t1"]
        self.cam, self.fb = im["cam"], im["reserva"]
        tr = im.get("transicao_saida") or {}
        self.out_kind, self.out_dur = tr.get("tipo", "tinta"), max(0.9, tr.get("dur", 3.0) * DIN["transicao_fator"])
        self.foco_saida = im.get("foco_luz_saida", (0.5, 0.35))
        self.rv = im.get("revelar_luz"); self.dust = im.get("poeira", "motes")
        self.R = radial(self.fb.get("foco", (0.5, 0.3)))
        self.in_dur = 0.0
    @property
    def path(self): return path_of(self.q)
BAR = 4 * BEAT
JAN = DIN["janelas_refrao"]; CUTS = DIN["cortes_refrao"]; IMPS = E["impactos"]

def intensidade(t):
    """0,35 fora do refrão; sobe até 1 nos 2 s antes de cada refrão e fica 1 dentro dele."""
    I = DIN["intensidade_fora_do_refrao"]
    for a, b in JAN:
        up = DIN["subida_s"]
        if a - up <= t < a: I = max(I, I + (1 - I) * sst((t - (a - up)) / up))
        elif a <= t <= b: I = 1.0
    return I

def dyn(t, cam, z, off):
    """amplia a câmera planejada, balança, bate zoom na batida, corta de enquadramento no refrão e dá o soco nos impactos."""
    I = intensidade(t)
    dx, dy, dz = [v * (2.0 + 1.6 * I) for v in cam]
    z = 1 + (z - 1) * (1.8 + 1.2 * I)
    ph = 2 * math.pi * t / (BAR * 2)
    bf, br = DIN["balanco"]["fora"], DIN["balanco"]["refrao"]; zf, zr = DIN["respiracao_z"]["fora"], DIN["respiracao_z"]["refrao"]
    dx += (bf[0] + (br[0] - bf[0]) * I) * math.sin(ph) + 0.4 * (bf[0] + (br[0] - bf[0]) * I) * math.sin(ph * 2.3 + 0.7)
    dy += (bf[1] + (br[1] - bf[1]) * I) * math.sin(ph * 0.5 + 1.0)
    z += (zf + (zr - zf) * I) * (0.5 - 0.5 * math.cos(ph * 0.5))          # respiração: aproxima e afasta devagar
    ox, oy = off
    n = math.floor((t - PH) / BEAT); e = math.exp(-(t - (PH + n * BEAT)) / 0.20)
    forte = 1.0 if n % 2 == 0 else 0.55
    z += (DIN["punch_batida"] * forte * e) if I > 0.9 else (0.004 * e if n % 4 == 0 else 0.0)
    if I > 0.99:                                                       # refrão: corte de enquadramento a cada 2 compassos
        span = DIN["corte_a_cada_compassos"] * BAR
        idx = int(math.floor((t - PH) / span)); c = CUTS[idx % len(CUTS)]
        pr = ((t - PH) % span) / span
        z += c[0] + 0.07 * pr; ox += c[1] * (1 - 0.8 * pr); oy += c[2] * (1 - 0.5 * pr)     # cada corte já entra andando
        ox += DIN["tremida"] * math.sin(t * 90) * e * forte; oy += DIN["tremida"] * 0.7 * math.cos(t * 77) * e * forte   # tremida leve na batida
    for im in IMPS:                                                    # soco de zoom nos impactos
        dt = t - im["t"]
        if 0 <= dt < 1.2: z += im["zoom"] * math.exp(-dt / 0.25); ox += 0.01 * im["forca"] * math.sin(dt * 70) * math.exp(-dt / 0.2)
    z = max(z, 1.0 + 2.5 * abs(dx) + 2.0 * abs(ox) + 2.5 * abs(oy))      # nunca mostra a borda da imagem
    return (dx, dy, dz), z, (ox, oy)

SEGS = [Seg(im) for im in D["plano_imagens"]]
for a, b in zip(SEGS[:-1], SEGS[1:]): b.in_dur = a.out_dur
LAST = SEGS[-1]

def seg_frame(sg, t):
    a, b = sg.t0 - sg.in_dur / 2, sg.t1 + (sg.out_dur / 2 if sg is not LAST else 0)
    u = min(max((t - a) / (b - a), 0.0), 1.0)
    dfn = (lambda fr: dust_of(sg.dust).add(fr, t))
    if sg.path == "camadas":
        cam, z, off = dyn(t, *gen.cam_of(sg.cam, u))
        fr = compose_layers(sg, layer_set(sg.q), cam, z, off, t, dust=dfn)
    else:
        base, d = single(sg)
        cam, z, off = dyn(t, *gen.cam_of(sg.cam if sg.path == "ref" else sg.fb["cam"], u))
        fr = render(base, d, cam, W, H, zoom=z, off=off)
        fr = grade(fr, sg, t)
        fr = dfn(fr)
    return fx.pulse(fr, t, amt=0.03 if sg.q != "Q03" else 0.0, period=5.0)

def ink_mix(a, b, u):
    e = ease(u); m = np.clip((e - NZ) / 0.25 + e, 0, 1); m = m * m * (3 - 2 * m)
    return a * (1 - m[..., None]) + b * m[..., None]

def light_mix(a, b, u, p):
    e = ease(u); R = radial(p); m = np.clip((0.05 + 2.2 * e - R) / 0.35, 0, 1); m = m * m * (3 - 2 * m)
    glow = (WHITEHOT * 0.35 * math.sin(math.pi * e)) * np.exp(-(R / 0.6) ** 2)[..., None]
    return a * (1 - m[..., None]) + b * m[..., None] + glow

_open = {}
def opening():
    """último estado do loop da MM-10 (Q12, zoom 1,05, câmera parada), para o corte MM-10 → MM-11 não pular."""
    if "f" not in _open:
        S = gen.scene(OPEN); _open["f"] = render(S["base"], S["d"], (0, 0, 0), W, H, zoom=D["abertura"]["zoom"], off=(0, 0))
    return _open["f"]

def picture(t):
    f0, f1 = D["abertura"]["fusao_s"]
    for i, sg in enumerate(SEGS):
        nxt = SEGS[i + 1] if i + 1 < len(SEGS) else None
        if nxt and abs(t - sg.t1) < sg.out_dur / 2:
            u = (t - (sg.t1 - sg.out_dur / 2)) / sg.out_dur
            A, B = seg_frame(sg, t), seg_frame(nxt, t)
            return light_mix(A, B, u, sg.foco_saida) if sg.out_kind == "luz" else ink_mix(A, B, u)
        if sg.t0 <= t < sg.t1 or (nxt is None and t >= sg.t0):
            fr = seg_frame(sg, t)
            if sg is SEGS[0] and t < f1:                                    # nasce do último quadro da MM-10
                op = dust_of("estrelas").add(opening(), t)
                fr = ink_mix(op, fr, (t - f0) / (f1 - f0)) if t > f0 else op
            return fr
    return seg_frame(SEGS[0], t)

def beat_pulse(fr, t):
    """brilho na batida (0,48 s), só nos refrões; mais forte a cada 2 batidas (o tempo forte não ficou claro)."""
    P = D["pulso_na_batida"]
    if not any(a <= t < b for a, b in P["janelas"]): return fr
    n = math.floor((t - PH) / BEAT); tb = PH + n * BEAT
    p = math.exp(-(t - tb) / 0.28) * (1.0 if n % 2 == 0 else 0.55)
    lum = (fr @ np.array([0.299, 0.587, 0.114], np.float32)) / 255
    return fr * (1 + P["amt"] * p * (lum[..., None] ** 2))

R_IMP = radial((0.5, 0.3))
def impact(fr, t):
    for im in IMPS:
        dt = t - im["t"]
        if dt < -0.10 or dt > 1.8: continue
        k = (dt + 0.10) / 0.10 if dt < 0 else math.exp(-dt / 0.45)
        glow = np.exp(-(R_IMP / 0.75) ** 2)[..., None]
        fr = fr + (WHITEHOT * 0.6 + AMBER * 0.4) * (0.5 * k * im["forca"]) * (0.08 + 0.92 * glow)
        if im["onda"] and 0 <= dt < 1.1:                                    # onda de choque de luz saindo do centro
            r = dt * 1.5; ring = np.exp(-((R_IMP - r) / 0.045) ** 2)[..., None] * math.exp(-dt / 0.45)
            fr = fr + WHITEHOT * 0.55 * ring
    return fr

SB = D["saida_brilho"]; R_OUT = radial(SB["pos"])
def ending(fr, t):
    """no fade da faixa a luz se recolhe a um brilho quente à direita (lugar da lâmpada da cozinha)."""
    if t < SB["t0"]: return fr
    k = ease((t - SB["t0"]) / (SB["t1"] - SB["t0"]))
    dark = SHADOW * 0.55 + AMBER * 0.55 * np.exp(-(R_OUT / 0.16) ** 2)[..., None] + WHITEHOT * 0.25 * np.exp(-(R_OUT / 0.05) ** 2)[..., None]
    return fr * (1 - k) + dark * k

# ---------------------------------------------------------------- cartelas (copiado do mm04_musica_v01, sem alterar aquele arquivo)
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
        self.scale0 = 0.9 * W / (self.width * 1.06) if self.width * 1.06 > 0.9 * W else 1.0

    def box(self, s=1.0):
        w = self.width * s * self.scale0 * 1.06; h = self.sz * 0.95 * s * self.scale0
        return (self.x - w / 2, self.y - h * 0.62, self.x + w / 2, self.y + h * 0.38)

    def draw(self, t, cv):
        u = t - self.t_on
        if u < 0 or t > self.t_off + 0.05: return False
        oe = self.t_off - t; a_out = sst(oe / 0.6); oy = -0.05 * self.sz * (1 - a_out)
        s = self.scale0 * (1 + 0.012 * u); cx, cy = self.x, self.y + oy - 2.0 * u
        Mw = lambda sc=1.0: M.sprite_M(self.ax + self.width / 2, self.ay - self.cap / 2, cx, cy, s * sc, 0.0, 1.0)
        st = self.st
        if st == "foco":
            k = eout(u / 0.9, 3); al = sst(u / 0.3) * a_out
            M.place(self.whole, Mw(1 + 0.05 * (1 - k)), cv, 1.0, al * k)
            M.place(self.blur[0], Mw(1 + 0.05 * (1 - k)), cv, 1.0, al * (1 - k) * min(1, 2 * k + .3))
            M.place(self.blur[1], Mw(1 + 0.05 * (1 - k)), cv, 1.0, al * (1 - k) * max(0, 1 - 2 * k))
        elif st == "luz":
            k = eout(u / 1.1, 3); al = sst(u / 0.25) * a_out
            M.place(self.blur[1], Mw(1.10 - 0.08 * k), cv, 1.0, al * 0.9 * (1 - 0.6 * k))
            M.place(self.whole, Mw(1.08 - 0.08 * k), cv, 1.0, al * sst(u / 0.6))
        elif st == "punch":
            k = eout(u / 0.28, 3); al = sst(u / 0.07) * a_out
            M.place(self.blur[1], Mw(1.30 - 0.22 * k), cv, 1.0, al * 0.95 * (1 - 0.55 * k))
            M.place(self.whole, Mw(1.0 + 0.55 * (1 - k)), cv, 1.0, al)
        elif st == "tinta":
            k = eout(u / 1.0, 2)
            if k >= 0.999: M.place(self.whole, Mw(), cv, 1.0, a_out)
            else:
                spr = self.whole.copy(); h, w = spr.shape[:2]
                xx = np.arange(w, dtype=np.float32)[None, :] / w; yy = np.arange(h, dtype=np.float32)[:, None] / h
                edge = -0.15 + 1.3 * k + 0.05 * np.sin(yy * 17 + len(self.txt)) + 0.03 * np.sin(yy * 41)
                spr = spr * np.clip((edge - xx) / 0.06, 0, 1)[..., None]
                M.place(spr, Mw(), cv, 1.0, a_out)
        else:
            k = eout(u / 1.3, 3); al = sst(u / 0.45) * a_out; spread = 0.7 + 0.3 * k
            for i, ch in enumerate(self.txt):
                if ch == " ": continue
                spr, ax, ay = self.sp[ch]
                lx = (self.xs[i] + self.adv[i] / 2 - self.width / 2) * s * spread
                M.place(spr, M.sprite_M(ax + self.adv[i] / 2, ay - self.cap / 2, cx + lx, cy, s, 0.0, 1.0), cv, 1.0, al)
        return True

def letra_refrao():
    out = []; ESP = 0.45; LEAD = E["adiantar_s"]
    L = E["linhas"]
    for i, ln in enumerate(L):
        t0 = min(p[1] for r in ln["rows"] for p in r["p"])
        nxt = min(p[1] for r in L[i + 1]["rows"] for p in r["p"]) if i + 1 < len(L) else None
        t1 = ln.get("fim") or (nxt - 0.15 if nxt else t0 + 6)
        if nxt and nxt - t1 > 3.0 and not ln.get("fim"): t1 = t0 + 6
        for row in ln["rows"]:
            tm = row["tam"]
            while True:                                               # cabe na largura: reduz o corpo se precisar
                sz = int(round(tm * H)); f = M.font(sz); ws = [f.getlength(w) for w, _ in row["p"]]
                tot = sum(ws) + ESP * sz * (len(ws) - 1)
                if tot <= 0.86 * W: break
                tm *= 0.95
            x = W / 2 - tot / 2
            for (w, tt), wd in zip(row["p"], ws):
                out.append(dict(texto=w, t_inicio=round(tt - LEAD, 3), t_fim=t1, estilo="punch", tamanho=tm, pos=[(x + wd / 2) / W, row["y"]]))
                x += wd + ESP * int(round(tm * H))
    return out
CARDS = [Card(c) for c in D["cartelas"]] + [Card(c) for c in letra_refrao()]

def text_layer(t, fr):
    cv = np.zeros((H, W, 4), np.float32); on = False
    for c in CARDS: on |= c.draw(t, cv)
    if not on: return fr
    a = cv2.resize(cv[..., 3], (W // 4, H // 4), interpolation=cv2.INTER_AREA) / 255
    halo = cv2.resize(cv2.GaussianBlur(a, (0, 0), 9), (W, H), interpolation=cv2.INTER_LINEAR)
    # sombra azul-noturno atrás da palavra; mais forte quando o fundo atrás dela é claro (luz atrás da cartela)
    m = halo > 0.05
    bg = float(((fr @ np.array([0.299, 0.587, 0.114], np.float32)) / 255)[m].mean()) if m.any() else 0.0
    k = 0.6 + 0.32 * min(max((bg - 0.45) / 0.35, 0.0), 1.0)
    halo = np.clip(halo * (1.8 + 1.2 * (k - 0.6) / 0.32), 0, 1)[..., None] * k
    fr = fr * (1 - halo) + SHADOW * halo
    return cv[..., :3] + fr * (1 - cv[..., 3:4] / 255)

# ---------------------------------------------------------------- quadro
def frame(f, guides=False):
    t = f / FPS
    fr = picture(t)
    fr = beat_pulse(fr, t)
    fr = impact(fr, t)
    fr = ending(fr, t)
    fr = text_layer(t, fr)
    fr = finish(fr, np.random.default_rng(11000 + f), f, W, H)
    if guides:
        fr = np.ascontiguousarray(np.clip(fr, 0, 255).astype(np.uint8)); y = int(STAGE_Y * H); fr[y:y + 3] = (220, 60, 60)
        sg = next((s for s in SEGS if s.t0 <= t < s.t1), LAST)
        cv2.putText(fr, f"t={t:6.2f}s  {sg.q} ({sg.path})  zona do palco abaixo da linha", (30, y - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (220, 60, 60), 2)
        for c in CARDS:
            if c.t_on <= t <= c.t_off:
                x0, y0, x1, y1 = [int(v) for v in c.box(1 + 0.012 * (t - c.t_on))]
                cv2.rectangle(fr, (x0, y0), (x1, y1), (90, 220, 90), 2)
    return fr

def sheet_recorte(q):
    """folha de conferência: cada camada recortada sobre xadrez magenta (furos e franjas ficam visíveis)."""
    S = layer_set(q); tiles = []
    chk = ((XX // 32 + YY // 32) % 2)[..., None] * np.array([255, 0, 255], np.float32) + (1 - ((XX // 32 + YY // 32) % 2))[..., None] * 60
    for L in S:
        rgb, a = warp_layer(L, (0, 0, 0), 1.0, (0, 0))
        if L["mode"] == "screen": v = rgb
        elif a is None: v = rgb
        else: v = chk * (1 - a[..., None]) + rgb * a[..., None]
        v = np.clip(v, 0, 255).astype(np.uint8).copy()
        cv2.putText(v, f"{q} {L['name']} [{L['mode']}] speed {L['speed']}", (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.6, (255, 255, 0), 3)
        tiles.append(cv2.resize(v, (960, 540), interpolation=cv2.INTER_AREA))
    sg = next(s for s in SEGS if s.q == q)
    comp = compose_layers(sg, S, (0, 0, 0), 1.0, (0, 0), sg.t1 - 0.01)
    tiles.append(cv2.resize(np.clip(comp, 0, 255).astype(np.uint8), (960, 540), interpolation=cv2.INTER_AREA))
    while len(tiles) % 2: tiles.append(np.zeros_like(tiles[0]))
    return np.vstack([np.hstack(tiles[i:i + 2]) for i in range(0, len(tiles), 2)])

if __name__ == "__main__":
    mode = ARGS[0] if ARGS else "main"
    if mode == "estado":
        print(f"pasta das imagens: {BASES}")
        for sg in SEGS:
            q = sg.q; files = []
            for n in ("ref",) + ORDER:
                if n != "ref" and n not in PLAN[q]["camadas"]: continue
                p = (lpath(q, n) if lpath(q, n).exists() else None) if n == "ref" else layer_file(q, n)
                files.append(f"{n}:{'OK' if p else '-'}" + (f"({p.stem.split('_')[1]})" if p and n != 'ref' and p.stem.split('_')[1] != q else ""))
            pth = sg.path
            alvo = {"camadas": "composição em camadas", "ref": f"imagem única MM11M_{q}_ref.png + profundidade",
                    "reserva": f"reserva {sg.fb['img']} (gravura do MM-10) + profundidade"}[pth]
            print(f"{q} {sg.t0:6.1f}-{sg.t1:6.1f} s  {' '.join(files):60s} -> {alvo}")
            if pth == "camadas":
                layer_set(q)
                for n in ORDER:
                    if (q, n) in LOG: print(f"      {LOG[(q, n)]}")
        sys.exit()
    if mode == "recorte":
        out = gen.WORK / "stills"; out.mkdir(parents=True, exist_ok=True)
        for q in ARGS[1].split(","):
            nm = f"mm11m_recorte_{q}.jpg"
            cv2.imwrite(str(out / nm), cv2.cvtColor(sheet_recorte(q), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
            for n in ORDER:
                if (q, n) in LOG: print(LOG[(q, n)], file=sys.stderr)
            print(nm, file=sys.stderr)
        sys.exit()
    if len(ARGS) > 1 and ARGS[1] == "still":
        guides = len(ARGS) > 3 and ARGS[3] == "guias"
        tag = os.environ.get("MM11_TAG", "")
        out = gen.WORK / "stills"; out.mkdir(parents=True, exist_ok=True)
        for x in ARGS[2].split(","):
            f = min(int(round(float(x) * FPS)), NF - 1)
            fr = frame(f, guides)
            nm = f"mm11v02_{mode}{tag}_{f / FPS:06.2f}{'_guias' if guides else ''}.jpg"
            cv2.imwrite(str(out / nm), cv2.cvtColor(np.clip(fr, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
            print(nm, file=sys.stderr)
        sys.exit()
    o = sys.stdout.buffer
    f0 = int(round(float(ARGS[1]) * FPS)) if len(ARGS) > 2 else 0
    f1 = int(round(float(ARGS[2]) * FPS)) if len(ARGS) > 2 else NF
    for f in range(f0, min(f1, NF)): o.write(np.clip(frame(f), 0, 255).astype(np.uint8).tobytes())
