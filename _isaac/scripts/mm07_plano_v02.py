"""MM-07 · plano de câmera da música inteira · prévia v02 (ENSAIO). LOCAL (_isaac/).
Mesma linguagem da v01 (mm07_plano.py, intocado): âncora "star"/"center", lz = ln(zoom), Hermite (t, v, inclinação|None),
trocas estrela / estrela_giro / chicote_h / chicote_v / tinta / tinta_desce / pagina / xf_lento.
Novidade: 26 placas (P09–P26 novas), fundos próprios por trecho; as antigas só nos acertos, com outro ângulo.
Os refrões usam um padrão por bloco (ver refrao()): A chega pela estrela no NASCEU → chicote em "o menino" →
B entra do chicote e se aproxima da estrela → giro pela estrela no 2º NASCEU → C → chicote vertical em "Nosso" → D.
Zoom mínimo por plano (sem amostrar fora da placa) vem de _isaac/work/v02m/fit.json (mm07_musica_v02.py --fit).
"""
import json, math
from pathlib import Path
import numpy as np
ln = math.log
FIT = Path(__file__).resolve().parents[1] / "work/v02m/fit.json"

# estrela de cada placa (fração). P18: lamparina; P23: topo da coluna de luz central (sem estrela grande).
STAR = {1: (.518, .307), 2: (.726, .156), 3: (.722, .145), 4: (.715, .154), 5: (.712, .149), 6: (.723, .164),
        7: (.719, .138), 8: (.717, .150), 9: (.706, .125), 10: (.756, .159), 11: (.757, .115), 12: (.744, .062),
        13: (.895, .092), 14: (.752, .114), 15: (.511, .244), 16: (.736, .150), 17: (.331, .796), 18: (.370, .330),
        19: (.605, .075), 20: (.716, .139), 21: (.738, .075), 22: (.786, .287), 23: (.497, .180), 24: (.798, .099),
        25: (.717, .147), 26: (.795, .133)}
P23_DIR = (.800, .180)                                                     # coluna de luz da direita
WS = {3: 2560, 4: 2560}

def _h(s): return sum((i + 1) * ord(c) for i, c in enumerate(s))   # semente determinística (hash() muda por processo)

def build(mk, Shot, Flat, fit_on=True):
    T = dict(mk["acertos"]); T.update({p["id"]: p["t_inicio"] for p in mk["palavras"]}); T.update({p["id"]: p["t_inicio"] for p in mk["letra_refroes"]})
    SEC = {s["id"]: (s["t0"], s["t1"]) for s in mk["secoes"]}
    fit = json.load(open(FIT)) if (fit_on and FIT.exists()) else {}
    S, segs, trans = {}, [], []

    def shot(name, n, keys, anchor="star", seed=0, star=None):
        dz = fit.get(name, 0.0)
        if dz and "lz" in keys:
            keys["lz"] = [(t, v + dz if not isinstance(v, str) else v, s) for t, v, s in keys["lz"]]
        s = Shot(n, WS.get(n, 1920), keys, anchor, seed)
        s._star_fix = star or STAR[n]; s.name = name
        S[name] = s; return s

    def lz_link(t0, t1, z0, rate, arrive=None, leave=None, zend=None):
        k = []
        if arrive == "estrela": k += [(t0, z0, 1.2), (t0 + .6, z0 + .30, .15)]; tc, zc = t0 + .6, z0 + .30
        else: k += [(t0, z0, rate)]; tc, zc = t0, z0
        if leave == "estrela":
            tp = t1 - .75; zp = zc + rate * (tp - tc); k += [(tp, zp, .15), (t1, zend if zend is not None else zp + .85, 1.2)]
        else: k += [(t1, zc + rate * (t1 - tc) if zend is None else zend, rate)]
        return k

    # ------------------------------------------------------------- padrões do refrão (tempos medidos)
    def A(nm, n, t0, t1, x, y, z0, seed, star=None):
        """chega pela estrela (desacelera), assenta; sai num chicote para a direita."""
        shot(nm, n, dict(sx=[(t0, x, 0.0), (t0 + 2.0, x - .03, -.01), (t1 - .95, x - .05, .0), (t1, x + .40, .94)],
                         sy=[(t0, y, 0.0), (t0 + 2.2, y + .02, .005), (t1, y + .03, .0)],
                         lz=[(t0, z0, 1.0), (t0 + .6, z0 + .27, .05), (t1, z0 + .40, .02)], cz=[(t0, 0.0, .02)]), seed=seed, star=star)
    def B(nm, n, t0, t1, ax, ay, xe, ye, roll_end, seed, star=None, approach=2.2):
        """entra do chicote (vindo da esquerda), deriva; depois a câmera vai à estrela e acelera o zoom até a troca."""
        shot(nm + "a", n, dict(ax=[(t0, ax, 0)], ay=[(t0, ay, 0)],
                               sx=[(t0, -.03, .94), (t0 + .75, .20, .04), (t1 - approach + .3, .27, .02)], sy=[(t0, .52, .0), (t1 - approach + .3, .49, -.005)],
                               lz=[(t0, ln(1.55), .0), (t1 - approach + .3, ln(1.66), .04)], cy=[(t0, 0.0, -.01), (t1 - approach + .3, -.03, -.01)]),
             anchor="center", seed=seed, star=star)
        rk = [(t1 - approach, 0.0, 0.0), (t1 - .5, 0.0, 0.0), (t1, roll_end, 15.0 * (1 if roll_end > 0 else -1))] if roll_end else None
        k = dict(sx=[(t1 - approach, "auto", None), (t1, xe, 0.0)], sy=[(t1 - approach, "auto", None), (t1, ye, 0.0)],
                 lz=[(t1 - approach, "auto", .04), (t1 - .75, ln(1.95), .15), (t1, ln(2.8), 1.2)], cy=[(t1 - approach, "auto", -.01)])
        if rk: k["roll"] = rk
        shot(nm + "b", n, k, seed=seed, star=star)
        sw = t1 - approach + .3
        segs.extend([(nm + "a", t0, sw), (nm + "b", sw, t1)]); trans.append(("xf_lento", sw, nm + "a", nm + "b"))
    def C(nm, n, t0, t1, x, y, z0, rsign, seed, star=None):
        """chega por giro na estrela, o giro assenta; inclina para baixo (chicote vertical) em 'Nosso'."""
        shot(nm, n, dict(sx=[(t0, x, 0.0), (t1 - .9, x - .03, .0), (t1, x - .03, .0)], sy=[(t0, y, 0.0), (t1 - .95, y + .04, .0), (t1, y - .32, -.9)],
                         lz=[(t0, z0, .8), (t0 + .6, z0 + .2, .07), (t1, z0 + .32, .02)],
                         roll=[(t0, -3.0 * rsign, 15.0 * rsign), (t0 + .55, 0.0, 0.0)]), seed=seed, star=star)
    def D(nm, n, t0, t1, ax, ay, seed, drift=(-.012, .0), dolly=.02, star=None):
        """entra do chicote vertical (a imagem sobe), assenta e deriva devagar."""
        shot(nm, n, dict(ax=[(t0, ax, 0)], ay=[(t0, ay, 0)],
                         sx=[(t0, .5, 0.0), (t0 + .8, .51, drift[0] * 2), (t1, .51 + drift[0] * (t1 - t0 - .8), drift[0])],
                         sy=[(t0, .82, -.9), (t0 + .75, .55, -.05), (t1, .55 + drift[1] * (t1 - t0) - .05, drift[1] - .004)],
                         lz=[(t0, ln(1.62), 0.0), (t1, ln(1.62) + dolly * (t1 - t0) * .5, dolly * .5)],
                         cz=[(t0, 0.0, 0.0), (t0 + .8, .01, dolly), (t1, .01 + dolly * (t1 - t0 - .8), dolly)]), anchor="center", seed=seed, star=star)
    def Db(nm, n, t1, xe, ye, seed, star=None, dur=1.6):
        """continuação do D (mesma placa): a câmera vai à estrela e acelera o zoom para a troca 'estrela'."""
        shot(nm, n, dict(sx=[(t1 - dur, "auto", None), (t1, xe, 0.0)], sy=[(t1 - dur, "auto", None), (t1, ye, 0.0)],
                         lz=[(t1 - dur, "auto", .03), (t1 - .75, ln(2.0), .15), (t1, ln(2.9), 1.2)], cz=[(t1 - dur, "auto", .02)]), seed=seed, star=star)

    def bloco(tag, N1, M, N2, Ns, plates, link_in, end, nxt=None):
        """um bloco do refrão. plates: (A, B, C, D) como (n, star|None). link_in: (x, y) da estrela na chegada.
        end: tempo final do D; nxt: (tempo do NASCEU seguinte, x, y) se o D sai pela estrela."""
        (na, sa), (nb, sb), (nc, sc_), (nd, sd) = plates
        x, y = link_in; zA = ln(1.6)
        A(f"{tag}_A_P{na:02d}", na, N1, M, x, y, zA, _h(tag) % 97, sa)
        xe, ye = .64, .21
        B(f"{tag}_B_P{nb:02d}", nb, M, N2, .30, .55, xe, ye, 4.0, _h(tag) % 89 + 1, sb)
        C(f"{tag}_C_P{nc:02d}", nc, N2, Ns, xe, ye, ln(1.6), 1.0, _h(tag) % 83 + 2, sc_)
        segs.extend([(f"{tag}_A_P{na:02d}", N1, M), (f"{tag}_C_P{nc:02d}", N2, Ns)])
        trans.extend([("chicote_h", M, f"{tag}_A_P{na:02d}", f"{tag}_B_P{nb:02d}a"),
                      ("estrela_giro", N2, f"{tag}_B_P{nb:02d}b", f"{tag}_C_P{nc:02d}"),
                      ("chicote_v", Ns, f"{tag}_C_P{nc:02d}", f"{tag}_D_P{nd:02d}")])
        dn = f"{tag}_D_P{nd:02d}"
        if nxt:
            tN, x2, y2 = nxt
            D(dn, nd, Ns, tN - 1.1, .55, .52, _h(tag) % 79 + 3, star=sd)
            Db(dn + "b", nd, tN, x2, y2, _h(tag) % 79 + 3, star=sd)
            segs.extend([(dn, Ns, tN - 1.1), (dn + "b", tN - 1.1, tN)]); trans.append(("xf_lento", tN - 1.1, dn, dn + "b"))
            return dn + "b"
        D(dn, nd, Ns, end, .55, .52, _h(tag) % 79 + 3, star=sd); segs.append((dn, Ns, end))
        return dn

    def cut_menino(b, L): return T[f"{b}{L}_04_O"] - .12            # chicote logo antes de "o menino"
    def cut_nosso(b, L): return T[f"{b}{L}_01_NOSSO"] - .10          # chicote vertical em "Nosso"

    # ================================================================== ENTRADA + INTRODUÇÃO (0 – 37,17) · P09 · P10 · P01
    tE = SEC["estrofe1"][0]
    S["BEBE"] = Flat("baby", [(0.0, 1.0), (4.2, 1.035)])
    t_pg, t12, t23 = 2.75, 13.2, 25.2
    # P09 Via Láctea: tilt lento do horizonte ao céu (o ponto do horizonte desce na tela) com um leve giro
    shot("I1_P09", 9, dict(ax=[(1.4, .5, 0)], ay=[(1.4, .62, 0)],
                           sx=[(1.4, .50, .0), (13.7, .52, .002)], sy=[(1.4, .50, .008), (13.7, .66, .016)],
                           lz=[(1.4, ln(1.42), .006), (13.7, ln(1.50), .006)], roll=[(1.4, -1.6, .12), (13.7, .2, .1)],
                           cz=[(1.4, 0.0, .004), (13.7, .05, .004)]), anchor="center", seed=11)
    # P10 lua e névoa: deriva lateral (paralaxe das oliveiras e da névoa)
    shot("I2_P10", 10, dict(ax=[(12.7, .5, 0)], ay=[(12.7, .55, 0)],
                            sx=[(12.7, .57, -.006), (25.7, .49, -.006)], sy=[(12.7, .55, .0), (25.7, .53, -.001)],
                            lz=[(12.7, ln(1.45), .004), (25.7, ln(1.52), .004)], cx=[(12.7, 0.0, .006), (25.7, .08, .006)]),
         anchor="center", seed=12)
    shot("I3_P01", 1, dict(sx=[(24.7, .47, .002), (tE, .50, 0.0)], sy=[(24.7, .33, 0.0), (tE, .32, 0.0)],
                           lz=[(24.7, ln(1.20), -.008), (33.6, ln(1.12), 0.0), (36.4, ln(1.42), .42), (tE, ln(2.6), 1.3)],
                           roll=[(24.7, 1.0, -.06), (tE, 0.0, 0.0)], cz=[(24.7, 0.0, .004), (tE, .05, .01)]), seed=13)
    segs += [("BEBE", 0, t_pg), ("I1_P09", t_pg, t12), ("I2_P10", t12, t23), ("I3_P01", t23, tE)]
    trans += [("pagina", t_pg, "BEBE", "I1_P09", 2.7), ("tinta", t12, "I1_P09", "I2_P10"), ("tinta_desce", t23, "I2_P10", "I3_P01")]

    # ================================================================== ESTROFE 1 (37,17 – 96,5) · P11 · P13 · P12 · P14 · P07 · P10
    g = [46.42, 56.45, 66.48, 76.51, 86.54, 91.56]
    X, Y = .50, .32
    shot("E1a_P11", 11, dict(sx=[(tE, X, 0.0), (40.2, .55, .02), (42.0, .58, .0)], sy=[(tE, Y, 0.0), (40.2, .26, -.02), (42.0, .23, .0)],
                             lz=[(tE, ln(2.4), 1.3), (37.9, ln(2.75), .1), (40.2, ln(2.3), -.16), (42.0, ln(2.05), -.1)],
                             cz=[(tE, 0.0, .05), (42.0, .07, .02)]), seed=21)
    # P11 estrada vista do alto: a câmera desce para a estrada e avança (plongée), depois chicote para a esquerda
    shot("E1b_P11", 11, dict(ax=[(41.5, .55, 0)], ay=[(41.5, .62, 0)],
                             sx=[(41.5, "auto", None), (45.4, .56, .0), (g[0], .30, -.94)], sy=[(41.5, "auto", None), (44.5, .50, -.02), (g[0], .46, -.01)],
                             lz=[(41.5, "auto", None), (g[0], ln(1.80), -.02)], cz=[(41.5, "auto", None), (g[0], .14, .02)],
                             cy=[(41.5, 0.0, .006), (g[0], .03, .006)]), anchor="center", seed=21)
    # P13 oliveiras/muro: travelling lateral (vem do chicote pela direita), paralaxe das árvores
    shot("E2_P13", 13, dict(ax=[(g[0], .50, 0)], ay=[(g[0], .55, 0)],
                            sx=[(g[0], .92, -.94), (47.2, .74, -.05), (g[1], .70, -.006)], sy=[(g[0], .52, 0.0), (g[1], .53, .001)],
                            lz=[(g[0], ln(1.55), 0.0), (g[1], ln(1.62), .006)],
                            cx=[(g[0], 0.0, .0), (47.4, .004, .012), (g[1], .11, .012)]), anchor="center", seed=23)
    # P12 cisterna: push-in lento (a voz entra ~61 s)
    shot("E3_P12", 12, dict(ax=[(g[1] - .5, .62, 0)], ay=[(g[1] - .5, .62, 0)],
                            sx=[(g[1] - .5, .55, -.003), (g[2] + .5, .52, -.003)], sy=[(g[1] - .5, .56, .0), (g[2] + .5, .55, -.001)],
                            lz=[(g[1] - .5, ln(1.45), .014), (g[2] + .5, ln(1.75), .014)], cz=[(g[1] - .5, 0.0, .009), (g[2] + .5, .10, .009)]),
         anchor="center", seed=24)
    # P14 brasas: plano fechado no fogo; tilt para cima até o céu, sai num chicote vertical (a imagem desce)
    shot("E4_P14", 14, dict(ax=[(g[2] - .5, .46, 0)], ay=[(g[2] - .5, .80, 0)],
                            sx=[(g[2] - .5, .50, .0), (g[3], .52, .002)], sy=[(g[2] - .5, .58, .004), (g[3] - .95, .72, .02), (g[3], 1.02, .9)],
                            lz=[(g[2] - .5, ln(1.95), -.004), (g[3], ln(1.92), -.002)], cy=[(g[2] - .5, 0.0, -.004), (g[3], -.04, -.004)]),
         anchor="center", seed=25)
    # P07 olival antigo (só aqui na estrofe): entra do chicote vertical (o céu desce) e assenta
    shot("E5_P07", 7, dict(sx=[(g[3], .64, 0.0), (g[4] + .5, .67, .002)], sy=[(g[3], -.12, .9), (g[3] + .9, .21, .02), (g[4] + .5, .25, .002)],
                           lz=[(g[3], ln(1.75), .0), (g[4] + .5, ln(1.90), .01)], roll=[(g[3], 0.0, .0), (g[4] + .5, .8, .05)],
                           cz=[(g[3], 0.0, .004)]), seed=26)
    # P10 de novo, outro ângulo: avanço para o vale com névoa e as luzes de Belém (ESPERANÇA)
    shot("E6_P10", 10, dict(ax=[(g[4] - .5, .64, 0)], ay=[(g[4] - .5, .47, 0)],
                            sx=[(g[4] - .5, .56, -.004), (g[5] + .5, .53, -.004)], sy=[(g[4] - .5, .42, -.002), (g[5] + .5, .40, -.002)],
                            lz=[(g[4] - .5, ln(1.85), .03), (g[5] + .5, ln(2.05), .03)], cz=[(g[4] - .5, 0.0, .012), (g[5] + .5, .07, .012)]),
         anchor="center", seed=27)
    segs += [("E1a_P11", tE, 41.8), ("E1b_P11", 41.8, g[0]), ("E2_P13", g[0], g[1]), ("E3_P12", g[1], g[2]),
             ("E4_P14", g[2], g[3]), ("E5_P07", g[3], g[4]), ("E6_P10", g[4], g[5])]
    trans += [("estrela", tE, "I3_P01", "E1a_P11"), ("xf_lento", 41.8, "E1a_P11", "E1b_P11"), ("chicote_h", g[0], "E1b_P11", "E2_P13"),
              ("tinta", g[1], "E2_P13", "E3_P12"), ("tinta_desce", g[2], "E3_P12", "E4_P14"), ("chicote_v_sobe", g[3], "E4_P14", "E5_P07"),
              ("tinta", g[4], "E5_P07", "E6_P10")]

    # ================================================================== REFRÃO 1 (96,5 – 136,6)
    N = lambda b: T[f"{b}_NASCEU"]; N2 = lambda b: T[f"{b}_NASCEU2"]
    t7 = SEC["respiro"][0]; tR = t7 + 2.5
    # pré-refrão: P15, dolly atravessando o arco até a estrela; zoom pela estrela no 1º NASCEU
    N1 = N("R1B1")
    shot("R1_pre_P15", 15, dict(sx=[(g[5] - .5, .53, -.002), (N1, .50, 0.0)], sy=[(g[5] - .5, .36, -.004), (N1, .30, 0.0)],
                                lz=[(g[5] - .5, ln(1.10), .02), (N1 - .9, ln(1.30), .12), (N1, ln(3.0), 1.2)],
                                cz=[(g[5] - .5, 0.0, .015), (N1 - 1.6, .08, .08), (N1, .32, .3)]), seed=3)
    segs.append(("R1_pre_P15", g[5], N1)); trans.append(("tinta", g[5], "E6_P10", "R1_pre_P15"))
    trans.append(("estrela", N1, "R1_pre_P15", "R1B1_A_P01"))
    last = bloco("R1B1", N1, cut_menino("R1B1", "a"), N2("R1B1"), cut_nosso("R1B1", "b"),
                 [(1, None), (16, None), (6, None), (4, None)], (.50, .30), None, nxt=(N("R1B2"), .62, .22))
    trans.append(("estrela", N("R1B2"), last, "R1B2_A_P02"))
    last = bloco("R1B2", N("R1B2"), cut_menino("R1B2", "a"), N2("R1B2"), cut_nosso("R1B2", "b"),
                 [(2, None), (15, None), (5, None), (16, None)], (.62, .22), tR)
    # RESPIRO "Oh, oh" · P17 horizonte dourado com a estrela baixa: pull-out
    tE2 = SEC["estrofe2"][0]
    shot("O_P17", 17, dict(ax=[(tR - .5, .45, 0)], ay=[(tR - .5, .70, 0)],
                           sx=[(tR - .5, .48, .002), (tE2 + .5, .50, .002)], sy=[(tR - .5, .62, -.002), (tE2 + .5, .60, -.002)],
                           lz=[(tR - .5, ln(1.85), -.035), (tE2 + .5, ln(1.48), -.035)], cz=[(tR - .5, .10, -.006)]), anchor="center", seed=41)
    segs.append(("O_P17", tR, tE2)); trans.append(("tinta", tR, last, "O_P17"))

    # ================================================================== ESTROFE 2 (146,6 – 186,5) · P18 · P19 · P20 · P21 (vazias)
    tMJ, t8 = T["E2_MANJEDOURA"], N("R2B1")
    h = [tE2, tE2 + 10.03, tMJ - .5, tMJ + 10.0]
    shot("S1_P18", 18, dict(ax=[(h[0] - .5, .50, 0)], ay=[(h[0] - .5, .52, 0)],
                            sx=[(h[0] - .5, .53, -.004), (h[1] + .5, .49, -.004)], sy=[(h[0] - .5, .52, .0), (h[1] + .5, .52, .0)],
                            lz=[(h[0] - .5, ln(1.45), .008), (h[1] + .5, ln(1.54), .008)], cx=[(h[0] - .5, 0.0, -.004), (h[1] + .5, -.045, -.004)]),
         anchor="center", seed=51)
    shot("S2_P19", 19, dict(ax=[(h[1] - .5, .50, 0)], ay=[(h[1] - .5, .56, 0)],
                            sx=[(h[1] - .5, .50, .0), (h[2] + .5, .50, .0)], sy=[(h[1] - .5, .56, .0), (h[2] + .5, .55, .0)],
                            lz=[(h[1] - .5, ln(1.35), .006), (h[2] + .5, ln(1.42), .006)], cz=[(h[1] - .5, 0.0, .016), (h[2] + .5, .18, .016)]),
         anchor="center", seed=52)
    shot("S3_P20", 20, dict(ax=[(h[2] - .5, .33, 0)], ay=[(h[2] - .5, .60, 0)],
                            sx=[(h[2] - .5, .42, .004), (h[3] + .5, .46, .004)], sy=[(h[2] - .5, .58, .0), (h[3] + .5, .56, .0)],
                            lz=[(h[2] - .5, ln(1.40), .025), (h[3] + .5, ln(1.75), .02)], cz=[(h[2] - .5, 0.0, .012), (h[3] + .5, .13, .01)]),
         anchor="center", seed=53)
    # P21 interior: tilt do chão (manjedoura) até o feixe e a estrela; sai pela estrela no 1º NASCEU do refrão 2
    shot("S4_P21", 21, dict(sx=[(h[3] - .5, .62, .0), (t8, .66, 0.0)], sy=[(h[3] - .5, -.62, .02), (t8 - 3.0, -.10, .12), (t8 - .8, .15, .03), (t8, .16, 0.0)],
                            lz=[(h[3] - .5, ln(1.55), .005), (t8 - .75, ln(1.68), .15), (t8, ln(2.8), 1.2)],
                            cy=[(h[3] - .5, 0.0, -.006)]), seed=54)
    segs += [("S1_P18", h[0], h[1]), ("S2_P19", h[1], h[2]), ("S3_P20", h[2], h[3]), ("S4_P21", h[3], t8)]
    trans += [("tinta_desce", h[0], "O_P17", "S1_P18"), ("tinta", h[1], "S1_P18", "S2_P19"), ("tinta_desce", h[2], "S2_P19", "S3_P20"),
              ("tinta", h[3], "S3_P20", "S4_P21"), ("estrela", t8, "S4_P21", "R2B1_A_P22")]

    # ================================================================== REFRÃO 2 (186,5 – 226,6) · P22 · P20 · P15 · P21
    tP = SEC["ponte"][0]
    last = bloco("R2B1", t8, cut_menino("R2B1", "a"), N2("R2B1"), cut_nosso("R2B1", "b"),
                 [(22, None), (20, None), (6, None), (15, None)], (.66, .16), None, nxt=(N("R2B2"), .60, .24))
    trans.append(("estrela", N("R2B2"), last, "R2B2_A_P02"))
    last = bloco("R2B2", N("R2B2"), cut_menino("R2B2", "a"), N2("R2B2"), cut_nosso("R2B2", "b"),
                 [(2, None), (22, None), (1, None), (21, None)], (.60, .24), tP)

    # ================================================================== PONTE (226,6 – 267,0) · P23 protagonista, estrelas P06/P05/P02
    p = [T["P1_PRINCIPE"], T["P1_EMANUEL"], T["P2_MARAVILHOSO"], T["P2_CONSELHEIRO"], T["P2_PRINCIPE"], T["P2_EMANUEL"]]
    tF = SEC["refrao_final"][0]
    J = [(.52, .22), (.62, .21), (.60, .20), (.62, .20), (.52, .23), (.60, .20)]
    shot("PO1_P23", 23, dict(sx=[(tP - .5, .50, .0), (p[0], J[0][0], 0.0)], sy=[(tP - .5, .30, -.004), (p[0], J[0][1], 0.0)],
                             lz=lz_link(tP - .5, p[0], ln(1.30), .05, leave="estrela", zend=ln(2.7)), cz=[(tP - .5, 0.0, .014)]), seed=81)
    segs.append(("PO1_P23", tP, p[0])); trans.append(("tinta", tP, last, "PO1_P23"))
    seq = [("PO2_P06", 6, None), ("PO3_P23d", 23, P23_DIR), ("PO4_P05", 5, None), ("PO5_P02", 2, None), ("PO6_P23", 23, None)]
    prev = "PO1_P23"
    for i, (nm, n, st) in enumerate(seq):
        a, b = p[i], p[i + 1]; (xa, ya), (xb, yb) = J[i], J[i + 1]
        z0 = ln(1.55) if n != 23 else ln(1.45)
        shot(nm, n, dict(sx=[(a, xa, 0.0), (b, xb, 0.0)], sy=[(a, ya, 0.0), (b, yb, 0.0)],
                         lz=lz_link(a, b, z0, .045, arrive="estrela", leave="estrela", zend=z0 + 1.25),
                         roll=[(a, 0.0, 0.0), (b, 0.0, 0.0)] if i % 2 == 0 else [(a, 0.0, 0.0), ((a + b) / 2, .8, .0), (b, 0.0, 0.0)],
                         cz=[(a, 0.0, .012 if n == 23 else .01)]), seed=82 + i, star=st)
        segs.append((nm, a, b)); trans.append(("estrela", a, prev, nm)); prev = nm
    xb, yb = J[5]
    shot("PO7_P01", 1, dict(sx=[(p[5], xb, 0.0), (p[5] + 3.0, .56, -.01), (tF + 4.0, .52, -.002)],
                            sy=[(p[5], yb, 0.0), (p[5] + 3.0, .27, .01), (tF + 4.0, .31, .002)],
                            lz=[(p[5], ln(1.35), .8), (p[5] + .6, ln(1.35) + .22, .06), (tF + 4.0, ln(1.35) + .40, .012)],
                            roll=[(p[5], -3.0, 15.0), (p[5] + .55, 0.0, 0.0), (tF + 4.0, -1.5, -.12)], cz=[(p[5], 0.0, .008)]), seed=88)
    segs.append(("PO7_P01", p[5], tF + 1.5)); trans.append(("estrela_giro", p[5], prev, "PO7_P01"))

    # ================================================================== REFRÃO FINAL (267,0 – 319,1) · P25 · P24 · P08 · P23 · P06 · P05 · P01
    tRet, tFC = SEC["retomada"][0], SEC["fechamento"][0]
    nF2 = T["RF2_NASCEU"]
    # queda: P25 amanhecer, pull-out lento; retomada: P24 céu rasgado, grua subindo até a estrela
    shot("F1_P25", 25, dict(ax=[(tF + 1.0, .50, 0)], ay=[(tF + 1.0, .55, 0)],
                            sx=[(tF + 1.0, .50, .0), (tRet + .5, .52, .002)], sy=[(tF + 1.0, .52, .002), (tRet + .5, .55, .003)],
                            lz=[(tF + 1.0, ln(1.80), -.022), (tRet + .5, ln(1.58), -.022)], cz=[(tF + 1.0, .06, -.005)]), anchor="center", seed=91)
    shot("F2_P24", 24, dict(sx=[(tRet - .5, .62, .006), (nF2, .64, 0.0)], sy=[(tRet - .5, -.10, .08), (nF2 - 1.2, .16, .04), (nF2, .19, 0.0)],
                            lz=[(tRet - .5, ln(1.75), .02), (nF2 - .75, ln(1.98), .2), (nF2, ln(2.8), 1.2)], cz=[(tRet - .5, 0.0, .02)]), seed=92)
    segs += [("F1_P25", tF + 1.5, tRet), ("F2_P24", tRet, nF2)]
    trans += [("tinta", tF + 1.5, "PO7_P01", "F1_P25"), ("tinta", tRet, "F1_P25", "F2_P24"), ("estrela", nF2, "F2_P24", "RF2_A_P08")]
    last = bloco("RF2", nF2, cut_menino("RF2", "a"), T["RF3_NASCEU"], cut_nosso("RF3", "b"),
                 [(8, None), (23, None), (6, None), (25, None)], (.64, .19), None, nxt=(T["RF4_NASCEU"], .62, .20))
    trans.append(("estrela", T["RF4_NASCEU"], last, "RF4_A_P05"))
    last = bloco("RF4", T["RF4_NASCEU"], cut_menino("RF4", "a"), T["RF5_NASCEU"], cut_nosso("RF5", "b"),
                 [(5, None), (24, None), (1, None), (23, P23_DIR)], (.62, .20), tFC)

    # ================================================================== FECHAMENTO (319,1 – 333,2) · P26 · SAÍDA (→ cozinha)
    tS = SEC["saida"][0]; tK = tS + 1.15
    shot("FC_P26", 26, dict(ax=[(tFC - .5, .52, 0)], ay=[(tFC - .5, .62, 0)],
                            sx=[(tFC - .5, .50, .0), (tK + 1.4, .50, .0)], sy=[(tFC - .5, .64, -.004), (tK + 1.4, .60, -.002)],
                            lz=[(tFC - .5, ln(1.90), -.03), (tK + 1.4, ln(1.45), -.018)], cz=[(tFC - .5, .06, -.003)]), anchor="center", seed=111)
    S["COZINHA"] = Flat("kitchen", [(tK - 1.2, 1.045), (tK + 1.6, 1.0), (999, 1.0)])
    segs += [("FC_P26", tFC, tK), ("COZINHA", tK, 999)]
    trans += [("tinta_desce", tFC, last, "FC_P26"), ("pagina", tK, "FC_P26", "COZINHA", 2.2)]

    segs.sort(key=lambda s: s[1]); trans.sort(key=lambda s: s[1])
    resolve(S, trans)
    goldk = [(0, 0.0), (186.0, 0.0), (206.0, .06), (226.0, .10), (241.0, .18), (262.0, .30), (tRet, .32), (279.0, .38),
             (316.0, .42), (tFC + 4, .30), (tS, .25), (336.2, .25)]
    return S, segs, trans, goldk, tK

def resolve(S, trans):
    import mm07_cena_v02 as V
    def auto_val(A, B, par, t):
        dt = 1 / 30
        if par in ("sx", "sy"):
            if B.anchor == "star": P = lambda tt: A.star_screen(tt)
            else:
                ax, ay = B.keys["ax"][0][1], B.keys["ay"][0][1]
                P = lambda tt: A.project(tt, np.array([[ax * A.Ws], [ay * A.Hs]]), V.invz(0.0))[:, 0]
            i, d = (0, V.W) if par == "sx" else (1, V.H)
            f = lambda tt: float(P(tt)[i] / d)
            return f(t), (f(t + dt) - f(t - dt)) / (2 * dt)
        if par == "lz":
            f = lambda tt: math.log(A.cam(tt)["z"]); return f(t), (f(t + dt) - f(t - dt)) / (2 * dt)
        k = A.keys.get(par)
        if k is None: return 0.0, 0.0
        return float(V.herm(k, t)), float((V.herm(k, t + dt) - V.herm(k, t - dt)) / (2 * dt))
    for tr in trans:
        kind, ts, A, B = tr[:4]
        if B not in S or S[B].flat: continue
        for par in list(S[B].keys):
            k = S[B].keys[par]
            if not any(isinstance(v[1], str) for v in k): continue
            new = []
            for (t, v, sl) in k:
                if v == "auto":
                    v, sl2 = auto_val(S[A], S[B], par, t)
                    if sl is None: sl = sl2
                new.append((t, v, sl))
            S[B].keys[par] = new
