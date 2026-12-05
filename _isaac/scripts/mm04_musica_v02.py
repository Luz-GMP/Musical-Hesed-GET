"""MM-04 · Há Muito Tempo Atrás (Crianças Diante do Trono) · v02 · ENSAIO · sincronia corrigida + câmera/impacto no nível da Nasceu em Belém.
LOCAL (_isaac/), não vai para o repo. A v01 (mm04_musica_v01.py e o JSON v01) ficam intactos; este arquivo importa a v01 só para reaproveitar
imagens, profundidade, poeira e fusões.

O que muda em relação à v01:
  1. Tempos: o JSON v01 usava uma estrutura estimada (refrão em 58,5 s) que estava ERRADA. O v02 lê
     _isaac/edicao/MM04_v02_sincronia_dinamismo.json, com tempos por palavra de transcrição (faster-whisper large-v3).
  2. Câmera: enquadramentos que CORTAM com a letra (CÉU, MAR, ANIMAL, PRIMEIRO HOMEM...), chicote (borrão de movimento) no corte,
     balanço contínuo, respiração de zoom, zoom na batida (3/4, 160 bpm), intensidade que sobe e desce com a música.
  3. Impacto: soco de zoom + aberração cromática + tremida em cada palavra-chave; quadro em negativo (2 quadros) em "haja luz" e na
     entrada do refrão; refrão com corte de enquadramento a cada 2 compassos.
  4. Último quadro assenta no 1º quadro do loop da v01 (z 1,04, câmera parada).

Uso:
  python _isaac/scripts/mm04_musica_v02.py still 20,36.3,48 [guias]   -> JPGs em _isaac/work/stills (mm04v02_*)
  python _isaac/scripts/mm04_musica_v02.py main [t0 t1]                -> RGB cru 1920x1080@30 no stdout
  python _isaac/scripts/mm04_musica_v02.py render <saida.mp4> [t0 t1] [--workers N] [--sem-audio]   -> render em paralelo + áudio
"""
import sys, os, math, json, subprocess
from pathlib import Path
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import gen, fx
import mm04_musica_v01 as V
import mm07 as M
from parallax import render as prender
from mm05_a import finish

W, H, FPS = gen.W, gen.H, gen.FPS
ROOT = gen.ROOT
D = json.load(open(ROOT / "_isaac" / "edicao" / "MM04_v02_sincronia_dinamismo.json", encoding="utf8"))
DUR = D["duracao_s"]; NF = int(math.floor(DUR * FPS))
BEAT, BAR, DB0 = D["grade"]["batida_s"], D["grade"]["compasso_s"], D["grade"]["primeiro_tempo_forte_s"]
PH = DB0 % BEAT
STAGE_Y = V.STAGE_Y
LEAD = D["lead_s"]
ease = gen.ease
NAVY, SHADOW, AMBER, IVORY = V.NAVY, V.SHADOW, V.AMBER, V.IVORY
AUDIO = ROOT / "_isaac" / "audio" / "Ha-Muito-Tempo-Atras_CDT.mp3"
sst = V.sst; eout = V.eout

def lerp(a, b, k): return a + (b - a) * k

# ---------------------------------------------------------------- intensidade (0..1) ao longo da música
_IT = np.array([p[0] for p in D["intensidade"]]); _IV = np.array([p[1] for p in D["intensidade"]])
def I_of(t): return float(np.interp(t, _IT, _IV))

# ---------------------------------------------------------------- cartelas (copiadas da v01/MM-11 v02; ganham 'punch')
class Card:
    def __init__(self, c):
        self.txt, self.t_on, self.t_off, self.st = c["texto"], c["t"] - LEAD, c["fim"], c["estilo"]
        self.sz = int(round(c["tam"] * H)); self.x, self.y = c["x"] * W, 0.29 * H
        f = M.font(self.sz)
        self.whole, self.ax, self.ay = M.glyph_sprite(self.txt, self.sz)
        self.width = f.getlength(self.txt); self.cap = self.sz * 0.70
        self.adv = [f.getlength(ch) for ch in self.txt]; self.xs = np.cumsum([0] + self.adv[:-1])
        self.sp = {ch: M.glyph_sprite(ch, self.sz) for ch in set(self.txt) if ch != " "}
        self.blur = [cv2.GaussianBlur(self.whole, (0, 0), self.sz * k) for k in (0.04, 0.10)]
        self.scale0 = 0.9 * W / (self.width * 1.06) if self.width * 1.06 > 0.9 * W else 1.0
        self.amp = {"punch": 0.045, "luz": 0.03, "tinta": 0.02, "foco": 0.015, "tracking": 0.02}.get(self.st, 0.02)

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
            k = eout(u / 0.8, 2)
            if k >= 0.999: M.place(self.whole, Mw(), cv, 1.0, a_out)
            else:
                spr = self.whole.copy(); h, w = spr.shape[:2]
                xx = np.arange(w, dtype=np.float32)[None, :] / w; yy = np.arange(h, dtype=np.float32)[:, None] / h
                edge = -0.15 + 1.3 * k + 0.05 * np.sin(yy * 17 + len(self.txt)) + 0.03 * np.sin(yy * 41)
                spr = spr * np.clip((edge - xx) / 0.06, 0, 1)[..., None]
                M.place(spr, Mw(), cv, 1.0, a_out)
        else:
            k = eout(u / 1.1, 3); al = sst(u / 0.4) * a_out; spread = 0.7 + 0.3 * k
            for i, ch in enumerate(self.txt):
                if ch == " ": continue
                spr, ax, ay = self.sp[ch]
                lx = (self.xs[i] + self.adv[i] / 2 - self.width / 2) * s * spread
                M.place(spr, M.sprite_M(ax + self.adv[i] / 2, ay - self.cap / 2, cx + lx, cy, s, 0.0, 1.0), cv, 1.0, al)
        return True

CARDS = [Card(c) for c in D["cartelas"]]
HITS = [(c.t_on + LEAD, c.amp) for c in CARDS]                          # início medido da palavra e força do soco

def text_layer(t, fr):
    cv = np.zeros((H, W, 4), np.float32); on = False
    for c in CARDS: on |= c.draw(t, cv)
    if not on: return fr
    a = cv2.resize(cv[..., 3], (W // 4, H // 4), interpolation=cv2.INTER_AREA) / 255
    halo = cv2.resize(cv2.GaussianBlur(a, (0, 0), 9), (W, H), interpolation=cv2.INTER_LINEAR)
    m = halo > 0.05
    bg = float(((fr @ np.array([0.299, 0.587, 0.114], np.float32)) / 255)[m].mean()) if m.any() else 0.0
    k = 0.6 + 0.32 * min(max((bg - 0.45) / 0.35, 0.0), 1.0)                    # luz atrás da palavra: sombra mais forte
    halo = np.clip(halo * (1.8 + 1.2 * (k - 0.6) / 0.32), 0, 1)[..., None] * k
    fr = fr * (1 - halo) + SHADOW * halo
    return cv[..., :3] + fr * (1 - cv[..., 3:4] / 255)

# ---------------------------------------------------------------- plano de imagens e enquadramentos
class Seg:
    def __init__(self, im):
        self.q = im["quadro"]; self.t0, self.t1 = im["t0"], im["t1"]
        sa = im.get("saida") or {}; self.out_kind, self.out_dur = sa.get("tipo", "tinta"), sa.get("dur", 1.2)
        self.dust_k = "dark" if self.q == "Q01" else "motes"
        EN = D["enquadramentos"][self.q]
        if isinstance(EN, dict):                                         # Q08: ciclo de enquadramentos a cada 2 compassos
            L = EN["lista"]; step = EN["ciclo_a_cada_compassos"] * BAR; t = EN["comeca"]; E = []; k = 0
            while t < EN["termina"] - 0.5:
                e = dict(L[k % len(L)]); e["t"] = t; e["whip"] = 1 if k % 2 == 0 else -1; e.setdefault("deriva", 0.10); E.append(e); t += step; k += 1
            E[0]["whip"] = 0
            self.settle = EN["assenta_em"]
        else:
            E = EN; self.settle = None
        self.E = sorted(E, key=lambda e: e["t"])
SEGS = [Seg(im) for im in D["plano_imagens"]]
LAST = SEGS[-1]
WHIPS = [(e["t"], e.get("whip", 0)) for sg in SEGS for e in sg.E if e.get("whip")]
IMPS = D["impactos"]

def camera(sg, t):
    """(cam, z, off) deste segmento no instante t: enquadramento da letra + deriva + balanço + batida + socos."""
    E = sg.E; i = 0
    for j, e in enumerate(E):
        if e["t"] <= t: i = j
    e = E[i]; nxt = E[i + 1]["t"] if i + 1 < len(E) else max(sg.t1, e["t"] + 3.0)
    pr = min(max((t - e["t"]) / max(nxt - e["t"], 0.8), 0.0), 1.0)
    I = I_of(t); w = 0.0
    if sg.settle and t > sg.settle["t0"]: w = ease((t - sg.settle["t0"]) / (sg.settle["t1"] - sg.settle["t0"]))
    I = I * (1 - 0.8 * w)
    der = e.get("deriva", 0.10); sgn = 1 if i % 2 == 0 else -1
    z = e["z"] + der * (pr - 0.2)                                          # empurra devagar dentro do enquadramento
    ox = e["p"][0] - 0.5 + sgn * 0.016 * (pr - 0.5); oy = e["p"][1] - 0.5 + 0.009 * (pr - 0.5)
    ph = 2 * math.pi * t / (BAR * 4)
    dx = (0.010 + 0.016 * I) * math.sin(ph) + 0.004 * I * math.sin(ph * 2.3 + 0.7)
    dy = (0.006 + 0.009 * I) * math.sin(ph * 0.5 + 1.0)
    dz = 0.025 * I * (0.5 - 0.5 * math.cos(ph * 0.5))
    z += (0.012 + 0.03 * I) * (0.5 - 0.5 * math.cos(2 * math.pi * t / (BAR * 6)))      # respiração de zoom
    n = math.floor((t - PH) / BEAT); te = t - (PH + n * BEAT); eb = math.exp(-te / 0.17)
    down = ((n - round((DB0 - PH) / BEAT)) % 3 == 0)
    z += (0.016 if down else 0.005) * eb * (0.35 + 0.65 * I) * (1 - w)                  # zoom na batida (tempo forte do 3/4 mais forte)
    shk = 0.0
    for th, amp in HITS:                                                    # soco em cada palavra-chave
        dt = t - th
        if 0 <= dt < 1.0:
            z += amp * (0.6 + 0.6 * I) * math.exp(-dt / 0.22); shk = max(shk, amp * math.exp(-dt / 0.14))
    for im in IMPS:
        dt = t - im["t"]
        if 0 <= dt < 1.4: z += im["zoom"] * math.exp(-dt / 0.28); shk = max(shk, 0.9 * im["zoom"] * math.exp(-dt / 0.16))
    # o enquadramento nunca passa da borda: reduz o deslocamento até caber
    need = 2.0 * abs(ox) + 2.5 * abs(oy); bud = max(z - 1.0 - 2.5 * (abs(dx) + 0.012) - 0.01, 0.0)
    if need > bud: s = bud / need; ox *= s; oy *= s
    ox += 0.35 * shk * math.sin(t * 91); oy += 0.25 * shk * math.cos(t * 73)           # tremida curta no acerto
    cam = (dx, dy, dz)
    if w > 0:                                                               # assenta no 1º quadro do loop (z 1,04, câmera parada)
        cam = (dx * (1 - w), dy * (1 - w), dz * (1 - w)); z = lerp(z, sg.settle["z"], w); ox, oy = ox * (1 - w), oy * (1 - w)
    z = max(z, 1.0 + 2.5 * abs(cam[0]) + 2.0 * abs(ox) + 2.5 * abs(oy)) if w < 1 else sg.settle["z"]
    return cam, z, (ox, oy)

def seg_frame(sg, t):
    base, d, _ = V.scene(sg.q)
    cam, z, off = camera(sg, t)
    fr = prender(base, d, cam, W, H, zoom=z, off=off)
    tl = (t - LAST.t1) if sg is LAST else t                                # último segmento: fase presa ao loop
    fr = fx.pulse(fr, tl, amt=0.035 if sg.q != "Q01" else 0.0, period=5.0)
    T = 20.0 if sg is LAST else None
    return V.dust(sg.dust_k, T).add(fr, tl % 20.0 if T else t)

def picture(t):
    for i, sg in enumerate(SEGS):
        nxt = SEGS[i + 1] if i + 1 < len(SEGS) else None
        if nxt and abs(t - sg.t1) < sg.out_dur / 2:
            u = (t - (sg.t1 - sg.out_dur / 2)) / sg.out_dur
            A, B = seg_frame(sg, t), seg_frame(nxt, t)
            return V.light_mix(A, B, u) if sg.out_kind == "luz" else V.ink_mix(A, B, u, V.NZ)
        if sg.t0 <= t < sg.t1 or (nxt is None and t >= sg.t0):
            return seg_frame(sg, t)
    return seg_frame(SEGS[0], t)

# ---------------------------------------------------------------- efeitos de impacto
def whip(fr, t):
    """chicote: borrão horizontal de movimento ao redor de cada corte de enquadramento (o corte cai no pico do borrão)."""
    for tc, dr in WHIPS:
        dt = t - tc
        if -0.11 <= dt <= 0.11:
            k = math.sin(math.pi * (dt + 0.11) / 0.22) ** 1.5
            n = int(8 + 120 * k) | 1
            return cv2.blur(fr, (n, 1), borderType=cv2.BORDER_REPLICATE)
    return fr

def chroma(fr, px):
    """aberração cromática: vermelho e azul se afastam."""
    if px < 0.6: return fr
    out = fr.copy()
    for ch, s in ((0, px), (2, -px)):
        out[..., ch] = cv2.warpAffine(fr[..., ch], np.float32([[1, 0, s], [0, 1, 0]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return out

def aberration_of(t):
    a = 0.0
    for th, amp in HITS:
        dt = t - th
        if 0 <= dt < 0.4: a = max(a, 11.0 * (amp / 0.045) * math.exp(-dt / 0.09) if amp >= 0.03 else 4.0 * math.exp(-dt / 0.09))
    for im in IMPS:
        dt = t - im["t"]
        if 0 <= dt < 0.6: a = max(a, im["aberracao"] * 1.6 * math.exp(-dt / 0.12))
    return a

def bar_pulse(fr, t):
    """respiração de luz no tempo forte; só quando a intensidade passa de 0,8 (refrão e passagens fortes)."""
    k = min(max((I_of(t) - 0.8) / 0.2, 0.0), 1.0)
    if k <= 0: return fr
    n = math.floor((t - DB0) / BAR); p = math.exp(-(t - (DB0 + n * BAR)) / 0.32)
    lum = (fr @ np.array([0.299, 0.587, 0.114], np.float32)) / 255
    return fr * (1 + 0.06 * k * p * (lum[..., None] ** 2))

def impact(fr, t):
    for im in IMPS:
        dt = t - im["t"]
        if dt < -0.1 or dt > 1.8: continue
        if im["negativo"] and -0.5 / FPS <= dt < 2.5 / FPS:             # quadro em negativo (tinta ↔ papel), 2–3 quadros
            neg = np.clip(255 - fr, 0, 255) * np.array([0.92, 0.97, 1.0], np.float32)
            return fr * 0.15 + neg * 0.85
        k = (dt + 0.1) / 0.1 if dt < 0 else math.exp(-dt / 0.45)
        glow = np.exp(-(V.R_SUN / 0.8) ** 2)[..., None]
        fr = fr + (IVORY * 0.5 + AMBER * 0.5) * (0.5 * k * im["brilho"]) * (0.08 + 0.92 * glow)
    return fr

# ---------------------------------------------------------------- quadro
def frame(f, guides=False):
    t = f / FPS
    fr = picture(t)
    fr = whip(fr, t)
    fr = bar_pulse(fr, t)
    fr = impact(fr, t)
    fr = chroma(fr, aberration_of(t))
    fr = text_layer(t, fr)
    if t < 2.2: fr = fr * ease(t / 2.2)
    fr = finish(fr, np.random.default_rng(12000 + f), f, W, H)
    if guides:
        fr = np.ascontiguousarray(np.clip(fr, 0, 255).astype(np.uint8)); y = int(STAGE_Y * H); fr[y:y + 3] = (220, 60, 60)
        sg = next((s for s in SEGS if s.t0 <= t < s.t1), LAST)
        cv2.putText(fr, f"t={t:6.2f}s  {sg.q}  I={I_of(t):.2f}  zona do palco abaixo da linha", (30, y - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (220, 60, 60), 2)
        for c in CARDS:
            if c.t_on <= t <= c.t_off:
                x0, y0, x1, y1 = [int(v) for v in c.box(1 + 0.012 * (t - c.t_on))]
                cv2.rectangle(fr, (x0, y0), (x1, y1), (90, 220, 90), 2)
    return fr

# ---------------------------------------------------------------- render paralelo
def _enc_chunk(args):
    f0, f1, out = args
    cv2.setNumThreads(1)
    selo = [] if os.environ.get("MM04_SEM_SELO") == "1" else ["-vf", "drawtext=fontfile=_isaac/fonts/CinzelDecorative-Bold.ttf:text='ENSAIO v02':x=w-tw-36:y=h-th-30:fontsize=24:fontcolor=white@0.55:box=1:boxcolor=black@0.35:boxborderw=10"]
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + selo + [
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", "60", str(out)]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE, cwd=str(ROOT))
    for f in range(f0, f1): pr.stdin.write(np.clip(frame(f), 0, 255).astype(np.uint8).tobytes())
    pr.stdin.close(); pr.wait(); return out

def render_all(out, t0=0.0, t1=None, workers=4, audio=True):
    import multiprocessing as mp, time
    f0 = int(round(t0 * FPS)); f1 = NF if t1 is None else min(NF, int(round(t1 * FPS)))
    out = Path(out).resolve(); tmp = out.parent / (out.stem + "_chunks"); tmp.mkdir(parents=True, exist_ok=True)
    CH = 120; jobs = [(a, min(a + CH, f1), tmp / f"c{i:04d}.mp4") for i, a in enumerate(range(f0, f1, CH))]
    def ok(j):                                                       # retomada: trecho já pronto e com o nº certo de quadros
        if not j[2].exists(): return False
        r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", str(j[2])], capture_output=True, text=True)
        return r.stdout.strip() == str(j[1] - j[0])
    todo = [j for j in jobs if not ok(j)]
    T = time.time(); print(f"{len(jobs)} trechos ({len(todo)} a fazer), {f1 - f0} quadros, {workers} processos", flush=True)
    with mp.Pool(workers) as pool:
        for i, _ in enumerate(pool.imap_unordered(_enc_chunk, todo)): print(f"trecho {i + 1}/{len(todo)} · {time.time() - T:.0f}s", flush=True)
    lst = tmp / "lista.txt"; lst.write_text("".join(f"file '{j[2].resolve().as_posix()}'\n" for j in jobs))
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst)]
    if audio: cmd += ["-ss", f"{f0 / FPS}", "-t", f"{(f1 - f0) / FPS}", "-i", str(AUDIO), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k", "-shortest"]
    cmd += ["-c:v", "copy", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True); print("ok", out, f"{time.time() - T:.0f}s", flush=True)

if __name__ == "__main__":
    A = sys.argv[1:]; mode = A[0] if A else "main"
    if mode == "still":
        guides = len(A) > 2 and A[2] == "guias"; out = gen.WORK / "stills"; out.mkdir(parents=True, exist_ok=True)
        for x in A[1].split(","):
            f = min(int(round(float(x) * FPS)), NF - 1)
            fr = frame(f, guides)
            nm = f"mm04v02_{f / FPS:06.2f}{'_guias' if guides else ''}.jpg"
            cv2.imwrite(str(out / nm), cv2.cvtColor(np.clip(fr, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
            print(nm, file=sys.stderr)
    elif mode == "render":
        out = A[1]; rest = A[2:]; workers = 4; audio = True
        if "--workers" in rest: i = rest.index("--workers"); workers = int(rest[i + 1]); del rest[i:i + 2]
        if "--sem-audio" in rest: rest.remove("--sem-audio"); audio = False
        t0 = float(rest[0]) if len(rest) > 1 else 0.0; t1 = float(rest[1]) if len(rest) > 1 else None
        render_all(out, t0, t1, workers, audio)
    else:
        o = sys.stdout.buffer
        f0 = int(round(float(A[1]) * FPS)) if len(A) > 2 else 0; f1 = int(round(float(A[2]) * FPS)) if len(A) > 2 else NF
        for f in range(f0, min(f1, NF)): o.write(np.clip(frame(f), 0, 255).astype(np.uint8).tobytes())
