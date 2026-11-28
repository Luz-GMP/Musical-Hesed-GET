"""MM-07 · plano de câmera da música inteira (v01, ENSAIO). LOCAL (_isaac/).
Todos os tempos de troca vêm do JSON de marcadores (palavras medidas e seções); mudar o JSON move a edição.

Convenções (iguais às da v02):
  âncora "star": a estrela da placa aparece em (sx, sy) da tela · âncora "center": o ponto (ax, ay) da placa aparece em (sx, sy)
  lz = ln(zoom) · roll em graus · cx, cy, cz = translação da câmera (paralaxe) · chaves Hermite (t, valor, inclinação|None)
Transições: estrela / estrela_giro (zoom pela estrela, mesma posição na tela), chicote_h / chicote_v (troca no pico do
desfoque), tinta / tinta_desce (mancha orgânica com filete de ouro), pagina (virar a página), luz (não usada).
"""
import math
import numpy as np
ln = math.log

# estrela de cada placa (fração). P08: o detector automático pega o brilho do horizonte; posição medida à mão.
STAR = {1: (.518, .307), 2: (.726, .156), 3: (.722, .145), 4: (.715, .154), 5: (.712, .149), 6: (.723, .164),
        7: (.719, .138), 8: (.717, .150)}
WS = {1: 1920, 2: 1920, 3: 2560, 4: 2560, 5: 1920, 6: 1920, 7: 1920, 8: 1920}

def build(mk, Shot, Flat, Word):
    T = {p["id"]: p["t_inicio"] for p in mk["palavras"]}
    SEC = {s["id"]: (s["t0"], s["t1"]) for s in mk["secoes"]}
    S, segs, trans = {}, [], []

    def shot(name, n, keys, anchor="star", seed=0, Ws=None):
        s = Shot(n, Ws or WS[n], keys, anchor, seed)
        if anchor == "star" and n == 8:                       # posição da estrela medida à mão
            s._star_fix = STAR[8]
        S[name] = s; return s

    # ------------------------------------------------------------------ helpers de câmera
    def lz_link(t0, t1, z0, rate, arrive=None, leave=None, zend=None, s0=None):
        """zoom: chegada por estrela (desacelera), deriva com 'rate', saída por estrela (acelera)."""
        k = []
        if arrive == "estrela":
            k += [(t0, z0, 1.2), (t0 + .6, z0 + .30, .15)]; tc, zc = t0 + .6, z0 + .30
        else:
            k += [(t0, z0, rate if s0 is None else s0)]; tc, zc = t0, z0
        if leave == "estrela":
            tp = t1 - .75; zp = zc + rate * (tp - tc)
            k += [(tp, zp, .15), (t1, zend if zend is not None else zp + .85, 1.2)]
        else:
            k += [(t1, zc + rate * (t1 - tc) if zend is None else zend, rate)]
        return k

    # ================================================================== ENTRADA + INTRODUÇÃO (0 – 37,17)
    tE = SEC["estrofe1"][0]                                             # entrada cheia da banda
    S["BEBE"] = Flat("baby", [(0.0, 1.0), (4.2, 1.035)])
    t_pg = 2.75
    shot("I1_P06", 6, dict(sx=[(1.4, .66, 0.0), (13.4, .63, -.002)], sy=[(1.4, .25, 0.0), (13.4, .27, .002)],
                          lz=[(1.4, ln(1.72), .012), (13.4, ln(1.90), .01)], roll=[(1.4, -2.2, .18), (13.4, .3, .1)],
                          cz=[(1.4, 0.0, .006), (13.4, .06, .004)]), seed=11)
    t12 = 13.2
    shot("I2_P02", 2, dict(ax=[(12.7, .5, 0)], ay=[(12.7, .5, 0)],
                          sx=[(12.7, .57, -.004), (25.6, .51, -.004)], sy=[(12.7, .76, -.03), (25.6, .33, -.03)],
                          lz=[(12.7, .47, .004), (25.6, .53, .004)], cy=[(12.7, 0.0, -.002), (25.6, -.03, -.002)],
                          cz=[(12.7, 0.0, .003), (25.6, .04, .003)]), anchor="center", seed=12)
    t23 = 25.2
    shot("I3_P01", 1, dict(sx=[(24.7, .47, .002), (tE, .50, 0.0)], sy=[(24.7, .33, 0.0), (tE, .32, 0.0)],
                          lz=[(24.7, ln(1.20), -.008), (33.6, ln(1.12), 0.0), (36.4, ln(1.42), .42), (tE, ln(2.6), 1.3)],
                          roll=[(24.7, 1.0, -.06), (tE, 0.0, 0.0)], cz=[(24.7, 0.0, .004), (tE, .05, .01)]), seed=13)
    segs += [("BEBE", 0, t_pg), ("I1_P06", t_pg, t12), ("I2_P02", t12, t23), ("I3_P01", t23, tE)]
    trans += [("pagina", t_pg, "BEBE", "I1_P06", 2.7), ("tinta", t12, "I1_P06", "I2_P02"), ("tinta_desce", t23, "I2_P02", "I3_P01")]

    # ================================================================== ESTROFE 1 (37,17 – 96,5) · trocas a cada 8 compassos
    g = [46.42, 56.45, 66.48, 76.51, 86.54, 91.56]                       # tempos fortes (grade de 16 tempos da faixa)
    X, Y = .50, .32                                                     # estrela de I3 no instante da troca
    # E1 · P03 estrada: chega pela estrela, desacelera, recua revelando a estrada; sai num chicote para a esquerda
    shot("E1a_P03", 3, dict(sx=[(tE, X, 0.0), (40.2, .55, .02), (42.0, .58, .0)], sy=[(tE, Y, 0.0), (40.2, .25, -.02), (42.0, .21, .0)],
                           lz=[(tE, ln(2.4), 1.3), (37.9, ln(2.75), .1), (40.2, ln(2.25), -.16), (42.0, ln(1.95), -.1)],
                           cz=[(tE, 0.0, .05), (42.0, .07, .02)]), seed=21)
    shot("E1b_P03", 3, dict(ax=[(41.5, .62, 0)], ay=[(41.5, .55, 0)],
                           sx=[(41.5, "auto", None), (45.4, .58, .0), (g[0], .30, -.94)], sy=[(41.5, "auto", None), (g[0], .56, -.01)],
                           lz=[(41.5, "auto", None), (g[0], ln(1.72), -.03)], cz=[(41.5, "auto", None), (g[0], .14, .015)],
                           cx=[(41.5, 0.0, .004), (g[0], .02, .004)]), anchor="center", seed=21)
    # E2 · P07 olival: entra pelo chicote (âncora estrela vindo da direita), desacelera e vira dolly lateral (paralaxe das árvores)
    shot("E2_P07", 7, dict(sx=[(g[0], 1.03, -.94), (47.2, .80, -.05), (g[1], .72, -.005)],
                          sy=[(g[0], .17, 0.0), (g[1], .19, .002)],
                          lz=[(g[0], ln(1.6), 0.0), (g[1], ln(1.72), .01)],
                          cx=[(g[0], 0.0, .0), (47.4, .004, .012), (g[1], .11, .012)], cz=[(g[0], 0.0, .004), (g[1], .03, .003)]), seed=23)
    # E3 · P05 vista alta: tinta; avanço lento rumo à cidade (voz entra ~61 s)
    shot("E3_P05", 5, dict(ax=[(g[1] - .5, .55, 0)], ay=[(g[1] - .5, .55, 0)],
                          sx=[(g[1] - .5, .52, .003), (g[2] + .5, .56, .003)], sy=[(g[1] - .5, .52, .0), (g[2] + .5, .50, -.002)],
                          lz=[(g[1] - .5, ln(1.6), .012), (g[2] + .5, ln(1.85), .012)], cz=[(g[1] - .5, 0.0, .008), (g[2] + .5, .09, .008)]),
         anchor="center", seed=24)
    # E4 · P04 Belém: grua subindo devagar, paralaxe dos muros; termina em chicote vertical (para baixo → cima) no forte seguinte
    shot("E4_P04", 4, dict(ax=[(g[2] - .5, .55, 0)], ay=[(g[2] - .5, .53, 0)],
                          sx=[(g[2] - .5, .55, -.003), (g[3], .50, -.003)], sy=[(g[2] - .5, .50, .012), (g[3] - .95, .56, .0), (g[3], .86, .9)],
                          lz=[(g[2] - .5, ln(1.66), .006), (g[3], ln(1.76), .006)], cy=[(g[2] - .5, 0.0, -.008), (g[3], -.08, -.006)]),
         anchor="center", seed=25)
    # E5 · P06 roda dourada: entra do chicote vertical (o céu desce), assenta, gira bem devagar
    shot("E5_P06", 6, dict(sx=[(g[3], .64, 0.0), (g[4] + .5, .67, .002)], sy=[(g[3], -.12, .9), (g[3] + .9, .21, .02), (g[4] + .5, .25, .002)],
                          lz=[(g[3], ln(1.75), .0), (g[4] + .5, ln(1.92), .01)], roll=[(g[3], 0.0, .0), (g[4] + .5, 2.2, .1)],
                          cz=[(g[3], 0.0, .004)]), seed=26)
    # E6 · P08 horizonte dourado (ESPERANÇA): tinta subindo; avanço lento para a luz do horizonte
    shot("E6_P08", 8, dict(ax=[(g[4] - .5, .5, 0)], ay=[(g[4] - .5, .42, 0)],
                          sx=[(g[4] - .5, .52, -.004), (g[5] + .5, .49, -.004)], sy=[(g[4] - .5, .52, -.004), (g[5] + .5, .49, -.004)],
                          lz=[(g[4] - .5, ln(1.45), .02), (g[5] + .5, ln(1.58), .02)], cz=[(g[4] - .5, 0.0, .01), (g[5] + .5, .06, .01)]),
         anchor="center", seed=27)
    segs += [("E1a_P03", tE, 41.8), ("E1b_P03", 41.8, g[0]), ("E2_P07", g[0], g[1]), ("E3_P05", g[1], g[2]),
             ("E4_P04", g[2], g[3]), ("E5_P06", g[3], g[4]), ("E6_P08", g[4], g[5])]
    trans += [("estrela", tE, "I3_P01", "E1a_P03"), ("xf_lento", 41.8, "E1a_P03", "E1b_P03"), ("chicote_h", g[0], "E1b_P03", "E2_P07"),
              ("tinta", g[1], "E2_P07", "E3_P05"), ("tinta_desce", g[2], "E3_P05", "E4_P04"), ("chicote_v_sobe", g[3], "E4_P04", "E5_P06"),
              ("tinta", g[4], "E5_P06", "E6_P08")]

    # ================================================================== REFRÃO 1 (96,5 – 136,6) · bloco 1 = câmeras da v02
    V0 = 94.9
    shot("R1_P03", 3, dict(sx=[(g[5] - .5, .82, -.01), (V0, .79, 0.0), (95.6, .77, None), (96.5, .5, 0.0)],
                          sy=[(g[5] - .5, .11, -.004), (V0, .09, 0.0), (95.6, .11, None), (96.5, .29, 0.0)],
                          lz=[(g[5] - .5, ln(1.22), .006), (V0, ln(1.25), .04), (95.75, ln(1.33), .15), (96.5, ln(3.2), 1.2)],
                          cz=[(g[5] - .5, -.08, .03), (V0, 0.0, .20), (96.5, .30, .15)], cy=[(V0, 0.0, 0.0), (96.5, -.03, 0.0)]), seed=3)
    shot("R1_P01", 1, dict(sx=[(96.5, .5, 0.0), (99.5, .5, 0.0)], sy=[(96.5, .29, 0.0), (98.5, .26, -.04), (99.5, .02, -.35)],
                          lz=[(96.5, ln(1.1), 1.2), (97.1, .40, .2), (99.5, .58, .05)], cz=[(96.5, 0.0, .06), (99.95, .15, .03)]), seed=1)
    shot("R1_P02", 2, dict(ax=[(99.0, .5, 0)], ay=[(99.0, .5, 0)],
                          sx=[(99.1, .76, -.01), (101.6, .72, -.03), (102.55, .30, -.94)], sy=[(99.1, .78, -.35), (101.7, .23, -.03), (102.6, .21, -.01)],
                          lz=[(99.1, .47, .02), (102.6, .50, 0.0)], cy=[(99.1, 0.0, -.04), (102.6, -.08, -.02)], cz=[(99.1, 0.0, .03), (102.6, .06, .01)]),
         anchor="center", seed=2)
    shot("R1_P04", 4, dict(sx=[(102.55, 1.03, -.94), (103.3, .80, -.04), (105.5, .76, -.03), (106.55, .72, 0.0)],
                          sy=[(102.55, -.04, 0.0), (104.0, -.02, None), (105.4, .05, None), (106.55, .20, .05)],
                          lz=[(102.55, ln(1.55), 0.0), (105.6, .46, .05), (106.55, ln(2.6), .8)],
                          cy=[(102.55, 0.0, 0.0), (103.4, -.02, -.05), (106.55, -.12, -.03)], cz=[(102.55, 0.0, .02)],
                          roll=[(102.55, 0.0, 0.0), (106.0, 0.0, 0.0), (106.55, 4.0, 15.0)]), seed=4)
    shot("R1_P06", 6, dict(sx=[(106.55, .72, 0.0), (110.0, .70, None), (110.6, .70, 0.0)], sy=[(106.55, .20, 0.0), (109.6, .22, 0.0), (110.6, -.12, -.9)],
                          lz=[(106.55, ln(1.6), .8), (107.15, ln(1.6) + .20, .10), (110.6, ln(1.6) + .30, .03)],
                          roll=[(106.55, -3.0, 15.0), (107.1, 0.0, 0.0)], cz=[(106.55, 0.0, .05)]), seed=6)
    t5 = T["R1B2_NASCEU"]
    shot("R1_P05", 5, dict(ax=[(110.0, .5, 0)], ay=[(110.0, .5, 0)],
                          sx=[(110.6, .5, 0.0), (111.4, .48, -.04), (116.4, .17, -.06)], sy=[(110.6, .78, -.9), (111.3, .52, -.06), (116.4, .44, -.01)],
                          lz=[(110.6, .47, 0.0), (111.6, .48, .02), (116.4, ln(1.85), .03)],
                          cx=[(110.6, 0.0, 0.0), (111.6, .01, .02), (116.4, .10, .02)]), anchor="center", seed=5)
    segs += [("R1_P03", g[5], 96.5), ("R1_P01", 96.5, 99.5), ("R1_P02", 99.5, 102.55), ("R1_P04", 102.55, 106.55),
             ("R1_P06", 106.55, 110.6), ("R1_P05", 110.6, t5)]
    trans += [("tinta", g[5], "E6_P08", "R1_P03"), ("estrela", 96.5, "R1_P03", "R1_P01"), ("tinta", 99.5, "R1_P01", "R1_P02"),
              ("chicote_h", 102.55, "R1_P02", "R1_P04"), ("estrela_giro", 106.55, "R1_P04", "R1_P06"), ("chicote_v", 110.6, "R1_P06", "R1_P05")]

    # ---------------- refrão 1 · bloco 2 (repetição): ordem e ângulos novos
    tm, t6, tsv = T["R1B2_MENINO"] - .3, T["R1B2_NASCEU2"], T["R1B2_SALVADOR"] - .4
    tN = (t5 + tm) / 2                                                    # tinta no meio da frase
    # P05 (deriva) → estrela: P01 de perto, estrela onde estava a do P05; o avanço desacelera e gira de leve
    shot("R1b_P01", 1, dict(sx=[(t5 - .5, .50, 0.0), (tN, .55, .0)], sy=[(t5 - .5, .29, 0.0), (t5 + 1.2, .30, .0), (tN + .5, .36, .03)],
                           lz=[(t5 - .5, ln(1.3), .5), (t5 + .8, ln(1.3) + .32, .08), (tN + .5, ln(1.3) + .52, .05)],
                           roll=[(t5 - .5, 0.0, .3), (tN + .5, 2.0, .2)], cz=[(t5 - .5, 0.0, .05)]), seed=31)
    shot("R1b_P07", 7, dict(ax=[(tN - .5, .45, 0)], ay=[(tN - .5, .55, 0)],
                           sx=[(tN - .5, .60, -.01), (tm - .95, .66, .0), (tm, .26, -.94)], sy=[(tN - .5, .48, .0), (tm, .50, .0)],
                           lz=[(tN - .5, ln(1.62), .01), (tm, ln(1.68), .01)], cx=[(tN - .5, 0.0, -.02), (tm, -.06, -.03)],
                           cz=[(tN - .5, 0.0, .01)]), anchor="center", seed=32)
    shot("R1b_P03", 3, dict(sx=[(tm, 1.03, -.94), (tm + .75, .80, -.04), (t6 - .75, .70, .0), (t6, .68, 0.0)],
                           sy=[(tm, .19, .0), (t6 - .75, .22, .0), (t6, .26, .0)],
                           lz=[(tm, ln(1.6), .0), (t6 - .75, ln(1.85), .15), (t6, ln(3.0), 1.2)],
                           cz=[(tm, 0.0, .03), (t6, .12, .02)], roll=[(tm, 0.0, 0.0), (t6 - .5, 0.0, 0.0), (t6, -4.0, -15.0)]), seed=33)
    shot("R1b_P06", 6, dict(sx=[(t6, .68, 0.0), (tsv - .9, .62, .0), (tsv, .64, .0)], sy=[(t6, .26, 0.0), (tsv - .95, .24, 0.0), (tsv, -.10, -.9)],
                           lz=[(t6, ln(1.75), .8), (t6 + .6, ln(1.75) + .2, .08), (tsv, ln(1.75) + .3, .02)],
                           roll=[(t6, 3.0, -15.0), (t6 + .55, 0.0, 0.0), (tsv, -.8, -.1)]), seed=34)
    t7 = SEC["respiro"][0]
    shot("R1b_P04", 4, dict(ax=[(tsv, .5, 0)], ay=[(tsv, .52, 0)],
                           sx=[(tsv, .52, .0), (t7 + 2.5, .48, -.01)], sy=[(tsv, .80, -.9), (tsv + .75, .55, -.05), (t7 + 2.5, .46, -.01)],
                           lz=[(tsv, ln(1.65), .0), (t7 + 2.5, ln(1.85), .02)], cy=[(tsv, 0.0, .0), (tsv + .8, .01, .02), (t7 + 2.5, .08, .006)]),
         anchor="center", seed=35)
    segs += [("R1b_P01", t5, tN), ("R1b_P07", tN, tm), ("R1b_P03", tm, t6), ("R1b_P06", t6, tsv), ("R1b_P04", tsv, t7 + 2.5)]
    trans += [("tinta", t5 + .05, "R1_P05", "R1b_P01"), ("tinta_desce", tN, "R1b_P01", "R1b_P07"), ("chicote_h", tm, "R1b_P07", "R1b_P03"),
              ("estrela_giro", t6, "R1b_P03", "R1b_P06", -1.0), ("chicote_v", tsv, "R1b_P06", "R1b_P04")]

    # ================================================================== RESPIRO "Oh, oh" (136,6 – 146,6)
    tR, tE2 = t7 + 2.5, SEC["estrofe2"][0]
    shot("O_P02", 2, dict(ax=[(tR - .5, .5, 0)], ay=[(tR - .5, .5, 0)],
                         sx=[(tR - .5, .46, .004), (tE2 + .5, .50, .004)], sy=[(tR - .5, .30, .03), (tE2 + .5, .62, .03)],
                         lz=[(tR - .5, ln(1.62), .004), (tE2 + .5, ln(1.66), .004)], cy=[(tR - .5, 0.0, .004), (tE2 + .5, .03, .004)]),
         anchor="center", seed=41)
    segs += [("O_P02", tR, tE2)]
    trans += [("tinta", tR, "R1b_P04", "O_P02")]

    # ================================================================== ESTROFE 2 (146,6 – 186,5)
    tMJ, tMS, t8 = T["E2_MANJEDOURA"], T["E2_MESSIAS"], T["R2B1_NASCEU"]
    h = [tE2, tE2 + 10.03, tMJ - .5, tMJ + 10.0, 181.6]
    shot("S1_P03", 3, dict(ax=[(h[0] - .5, .55, 0)], ay=[(h[0] - .5, .62, 0)],
                          sx=[(h[0] - .5, .50, .003), (h[1] + .5, .53, .003)], sy=[(h[0] - .5, .50, -.002), (h[1] + .5, .48, -.002)],
                          lz=[(h[0] - .5, ln(1.55), .01), (h[1] + .5, ln(1.66), .01)], cy=[(h[0] - .5, 0.0, -.006), (h[1] + .5, -.065, -.006)],
                          cx=[(h[0] - .5, 0.0, .003), (h[1] + .5, .035, .003)]), anchor="center", seed=51)
    shot("S2_P07", 7, dict(ax=[(h[1] - .5, .5, 0)], ay=[(h[1] - .5, .55, 0)],
                          sx=[(h[1] - .5, .50, .0), (h[2] + .5, .50, .0)], sy=[(h[1] - .5, .53, .0), (h[2] + .5, .55, .002)],
                          lz=[(h[1] - .5, ln(1.5), .004), (h[2] + .5, ln(1.54), .004)], cx=[(h[1] - .5, 0.0, -.011), (h[2] + .5, -.12, -.011)]),
         anchor="center", seed=52)
    shot("S3_P04", 4, dict(ax=[(h[2] - .5, .60, 0)], ay=[(h[2] - .5, .60, 0)],
                          sx=[(h[2] - .5, .52, .0), (h[3] + .5, .50, .0)], sy=[(h[2] - .5, .56, .0), (h[3] + .5, .54, .0)],
                          lz=[(h[2] - .5, ln(1.55), .02), (h[3] + .5, ln(1.85), .015)], cz=[(h[2] - .5, 0.0, .012), (h[3] + .5, .13, .01)]),
         anchor="center", seed=53)
    shot("S4_P08", 8, dict(ax=[(h[3] - .5, .5, 0)], ay=[(h[3] - .5, .45, 0)],
                          sx=[(h[3] - .5, .48, .004), (h[4] + .5, .51, .004)], sy=[(h[3] - .5, .46, .006), (h[4] + .5, .50, .006)],
                          lz=[(h[3] - .5, ln(1.62), -.012), (h[4] + .5, ln(1.55), -.012)], cy=[(h[3] - .5, 0.0, -.005)]),
         anchor="center", seed=54)
    shot("S5_P01", 1, dict(sx=[(h[4] - .5, .5, 0.0), (t8, .52, 0.0)], sy=[(h[4] - .5, .36, 0.0), (t8, .34, 0.0)],
                          lz=lz_link(h[4] - .5, t8, ln(1.15), .07, leave="estrela", zend=ln(2.9)),
                          roll=[(h[4] - .5, -1.2, .12), (t8, 0.0, .0)]), seed=55)
    segs += [("S1_P03", h[0], h[1]), ("S2_P07", h[1], h[2]), ("S3_P04", h[2], h[3]), ("S4_P08", h[3], h[4]), ("S5_P01", h[4], t8)]
    trans += [("tinta_desce", h[0], "O_P02", "S1_P03"), ("tinta", h[1], "S1_P03", "S2_P07"), ("tinta_desce", h[2], "S2_P07", "S3_P04"),
              ("tinta", h[3], "S3_P04", "S4_P08"), ("tinta_desce", h[4], "S4_P08", "S5_P01")]

    # ================================================================== REFRÃO 2 (186,5 – 226,6) · ouro começa a subir
    tm1, t9, ts1 = T["R2B1_MENINO"] - .35, T["R2B1_NASCEU2"], T["R2B1_SALVADOR"] - .4
    t10, tm2, t11, ts2 = T["R2B2_NASCEU"], T["R2B2_MENINO"] - .35, T["R2B2_NASCEU2"], T["R2B2_SALVADOR"] - .4
    tP = SEC["ponte"][0]
    # P05: chega pela estrela, recua; chicote para a DIREITA (âncora estrela sobe para a direita)
    shot("Q1_P05", 5, dict(sx=[(t8, .52, 0.0), (t8 + 1.5, .56, .02), (tm1 - .95, .62, .0), (tm1, 1.04, .94)],
                          sy=[(t8, .34, 0.0), (t8 + 2.2, .24, -.01), (tm1, .21, .0)],
                          lz=[(t8, ln(2.4), 1.2), (t8 + .6, ln(2.4) + .25, .0), (t8 + 2.6, ln(1.75), -.06), (tm1, ln(1.6), -.02)],
                          cz=[(t8, 0.0, .03), (tm1, .1, .02)]), seed=61)
    shot("Q2a_P02", 2, dict(ax=[(tm1, .30, 0)], ay=[(tm1, .5, 0)],
                           sx=[(tm1, -.03, .94), (tm1 + .75, .20, .04), (t9 - 1.6, .27, .02)], sy=[(tm1, .52, .0), (t9 - 1.6, .48, -.01)],
                           lz=[(tm1, ln(1.55), .0), (t9 - 1.6, ln(1.68), .05)], cy=[(tm1, 0.0, .0), (t9 - 1.6, -.02, -.01)]), anchor="center", seed=62)
    shot("Q2b_P02", 2, dict(sx=[(t9 - 2.2, "auto", None), (t9, .66, 0.0)], sy=[(t9 - 2.2, "auto", None), (t9, .22, 0.0)],
                           lz=[(t9 - 2.2, "auto", .05), (t9 - .75, ln(1.9), .15), (t9, ln(2.8), 1.2)]), seed=62)
    shot("Q3_P06", 6, dict(sx=[(t9, .66, 0.0), (ts1 - .9, .62, .0), (ts1, .62, .0)], sy=[(t9, .22, 0.0), (ts1 - .95, .26, .0), (ts1, -.08, -.9)],
                          lz=[(t9, ln(1.6), .8), (t9 + .6, ln(1.6) + .2, .08), (ts1, ln(1.6) + .32, .02)],
                          roll=[(t9, -3.0, 15.0), (t9 + .55, 0.0, 0.0)]), seed=64)
    shot("Q4_P03", 3, dict(ax=[(ts1, .55, 0)], ay=[(ts1, .5, 0)],
                          sx=[(ts1, .50, .0), (t10 - .8, .46, -.01)], sy=[(ts1, .80, -.9), (ts1 + .75, .56, -.04), (t10 - .8, .48, -.01)],
                          lz=[(ts1, ln(1.66), .0), (t10 - .8, ln(1.8), .02)], cz=[(ts1, 0.0, .0), (ts1 + .8, .01, .03), (t10 - .8, .14, .02)]),
         anchor="center", seed=65)
    # bloco 2
    shot("Q4b_P03", 3, dict(sx=[(t10 - 1.6, "auto", None), (t10, .60, 0.0)], sy=[(t10 - 1.6, "auto", None), (t10, .24, 0.0)],
                           lz=[(t10 - 1.6, "auto", .03), (t10 - .75, ln(2.0), .15), (t10, ln(2.9), 1.2)], cz=[(t10 - 1.6, "auto", .02)]), seed=65)
    shot("Q5_P08", 8, dict(sx=[(t10, .60, 0.0), (t10 + 2.0, .58, .0), (tm2 - .95, .56, .0), (tm2, .98, .94)],
                          sy=[(t10, .24, 0.0), (t10 + 2.0, .22, .0), (tm2, .21, .0)],
                          lz=[(t10, ln(1.6), 1.0), (t10 + .6, ln(1.6) + .28, .06), (tm2, ln(1.6) + .40, .02)], cz=[(t10, 0.0, .02)]), seed=67)
    shot("Q6_P04", 4, dict(ax=[(tm2, .30, 0)], ay=[(tm2, .55, 0)],
                          sx=[(tm2, -.03, .94), (tm2 + .75, .20, .04), (t11 - 1.6, .26, .02)], sy=[(tm2, .52, .0), (t11 - 1.6, .50, .0)],
                          lz=[(tm2, ln(1.6), .0), (t11 - 1.6, ln(1.7), .04)], cy=[(tm2, 0.0, -.01), (t11 - 1.6, -.04, -.01)]), anchor="center", seed=68)
    shot("Q6b_P04", 4, dict(sx=[(t11 - 2.2, "auto", None), (t11, .64, 0.0)], sy=[(t11 - 2.2, "auto", None), (t11, .22, 0.0)],
                           lz=[(t11 - 2.2, "auto", .04), (t11 - .75, ln(1.95), .15), (t11, ln(2.8), 1.2)], cy=[(t11 - 2.2, "auto", -.01)],
                           roll=[(t11 - 2.2, 0.0, 0.0), (t11 - .5, 0.0, 0.0), (t11, 4.0, 15.0)]), seed=68)
    shot("Q7_P01", 1, dict(sx=[(t11, .64, 0.0), (t11 + 1.5, .58, -.02), (ts2, .56, .0)], sy=[(t11, .22, 0.0), (ts2 - .95, .28, .0), (ts2, -.06, -.9)],
                          lz=[(t11, ln(1.45), .8), (t11 + .6, ln(1.45) + .2, .06), (ts2, ln(1.45) + .3, .02)],
                          roll=[(t11, -3.0, 15.0), (t11 + .55, 0.0, 0.0)]), seed=70)
    shot("Q8_P05", 5, dict(ax=[(ts2, .5, 0)], ay=[(ts2, .5, 0)],
                          sx=[(ts2, .5, 0.0), (ts2 + .8, .52, .03), (tP + .5, .64, .02)], sy=[(ts2, .80, -.9), (ts2 + .7, .55, -.05), (tP + .5, .44, -.01)],
                          lz=[(ts2, ln(1.66), 0.0), (tP + .5, ln(1.85), .02)], cx=[(ts2, 0.0, 0.0), (ts2 + 1.0, -.01, -.02), (tP + .5, -.09, -.015)]),
         anchor="center", seed=71)
    segs += [("Q1_P05", t8, tm1), ("Q2a_P02", tm1, t9 - 1.9), ("Q2b_P02", t9 - 1.9, t9), ("Q3_P06", t9, ts1), ("Q4_P03", ts1, t10 - 1.1),
             ("Q4b_P03", t10 - 1.1, t10), ("Q5_P08", t10, tm2), ("Q6_P04", tm2, t11 - 1.9), ("Q6b_P04", t11 - 1.9, t11),
             ("Q7_P01", t11, ts2), ("Q8_P05", ts2, tP)]
    trans += [("estrela", t8, "S5_P01", "Q1_P05"), ("chicote_h", tm1, "Q1_P05", "Q2a_P02"), ("xf_lento", t9 - 1.9, "Q2a_P02", "Q2b_P02"),
              ("estrela_giro", t9, "Q2b_P02", "Q3_P06"), ("chicote_v", ts1, "Q3_P06", "Q4_P03"), ("xf_lento", t10 - 1.1, "Q4_P03", "Q4b_P03"),
              ("estrela", t10, "Q4b_P03", "Q5_P08"), ("chicote_h", tm2, "Q5_P08", "Q6_P04"), ("xf_lento", t11 - 1.9, "Q6_P04", "Q6b_P04"),
              ("estrela_giro", t11, "Q6b_P04", "Q7_P01"), ("chicote_v", ts2, "Q7_P01", "Q8_P05")]

    # ================================================================== PONTE (226,6 – 267,0) · avanço contínuo pela estrela
    p = [T["P1_PRINCIPE"], T["P1_EMANUEL"], T["P2_MARAVILHOSO"], T["P2_CONSELHEIRO"], T["P2_PRINCIPE"], T["P2_EMANUEL"]]
    tF = SEC["refrao_final"][0]
    J = [(.66, .20), (.62, .21), (.68, .19), (.60, .20), (.66, .21), (.62, .20)]      # posição da estrela em cada troca
    shot("PO1_P02", 2, dict(sx=[(tP - .5, .70, -.004), (p[0], J[0][0], 0.0)], sy=[(tP - .5, .21, .0), (p[0], J[0][1], 0.0)],
                           lz=lz_link(tP - .5, p[0], ln(1.5), .045, leave="estrela", zend=ln(2.7)), roll=[(tP - .5, .8, -.05), (p[0], 0.0, 0.0)],
                           cz=[(tP - .5, 0.0, .012)]), seed=81)
    seq = [("PO2_P06", 6), ("PO3_P01", 1), ("PO4_P07", 7), ("PO5_P05", 5), ("PO6_P08", 8)]
    prev = "PO1_P02"; segs.append(("PO1_P02", tP, p[0])); trans.append(("tinta", tP, "Q8_P05", "PO1_P02"))
    for i, (nm, n) in enumerate(seq):
        a, b = p[i], p[i + 1]; (xa, ya), (xb, yb) = J[i], J[i + 1]
        z0 = ln(1.55) if n != 1 else ln(1.3)
        shot(nm, n, dict(sx=[(a, xa, 0.0), (b, xb, 0.0)], sy=[(a, ya, 0.0), (b, yb, 0.0)],
                         lz=lz_link(a, b, z0, .045, arrive="estrela", leave="estrela", zend=z0 + 1.25),
                         roll=[(a, 0.0, 0.0), (b, 0.0, 0.0)] if i % 2 == 0 else [(a, 0.0, 0.0), ((a + b) / 2, .8, .0), (b, 0.0, 0.0)],
                         cz=[(a, 0.0, .01)]), seed=82 + i)
        segs.append((nm, a, b)); trans.append(("estrela", a, prev, nm)); prev = nm
    # EMANUEL (2ª vez): giro pela estrela para o P01 dourado, que assenta e segura a queda da banda
    xb, yb = J[5]
    shot("PO7_P01", 1, dict(sx=[(p[5], xb, 0.0), (p[5] + 3.0, .56, -.01), (tF + 4.0, .52, -.002)],
                           sy=[(p[5], yb, 0.0), (p[5] + 3.0, .27, .01), (tF + 4.0, .31, .002)],
                           lz=[(p[5], ln(1.35), .8), (p[5] + .6, ln(1.35) + .22, .06), (tF + 4.0, ln(1.35) + .40, .012)],
                           roll=[(p[5], -3.0, 15.0), (p[5] + .55, 0.0, 0.0), (tF + 4.0, -1.5, -.12)], cz=[(p[5], 0.0, .008)]), seed=88)
    segs.append(("PO7_P01", p[5], tF + 1.5)); trans.append(("estrela_giro", p[5], prev, "PO7_P01"))

    # ================================================================== REFRÃO FINAL (267,0 – 319,1) · clímax dourado
    rN = [T["RF1_NASCEU"], T["RF2_NASCEU"], T["RF3_NASCEU"], T["RF4_NASCEU"], T["RF5_NASCEU"]]
    rM1, rM2, rS1, rM3, rS2 = T["RF1_MENINO"], T["RF2_MENINO"] - .3, T["RF3_SALVADOR"] - .4, T["RF4_MENINO"] - .3, T["RF5_SALVADOR"] - .4
    tRet = SEC["retomada"][0]; tFC = SEC["fechamento"][0]
    # queda (só voz e pouco instrumento): o P01 dourado vira, devagar, a vista alta P05; na retomada a banda volta → P04 sobe à estrela
    shot("F1_P05", 5, dict(ax=[(tF + 1.0, .55, 0)], ay=[(tF + 1.0, .48, 0)],
                          sx=[(tF + 1.0, .50, .0), (tRet + .5, .53, .004)], sy=[(tF + 1.0, .50, .006), (tRet + .5, .56, .006)],
                          lz=[(tF + 1.0, ln(1.62), .01), (tRet + .5, ln(1.75), .012)], cz=[(tF + 1.0, 0.0, .008)]), anchor="center", seed=91)
    shot("F2_P04", 4, dict(sx=[(tRet - .5, .62, .01), (rN[1], .66, 0.0)], sy=[(tRet - .5, .12, .03), (rN[1], .22, 0.0)],
                          lz=[(tRet - .5, ln(1.7), .1), (rN[1] - .75, ln(1.95), .2), (rN[1], ln(2.8), 1.2)],
                          cy=[(tRet - .5, 0.0, -.02)], cz=[(tRet - .5, 0.0, .03)]), seed=92)
    shot("F3_P08", 8, dict(sx=[(rN[1], .66, 0.0), (rN[1] + 2.0, .62, -.01), (rM2 - .95, .60, .0), (rM2, 1.02, .94)],
                          sy=[(rN[1], .22, 0.0), (rM2, .21, .0)],
                          lz=[(rN[1], ln(1.6), 1.0), (rN[1] + .6, ln(1.6) + .26, .05), (rM2, ln(1.6) + .40, .02)], cz=[(rN[1], 0.0, .02)]), seed=93)
    shot("F4_P07", 7, dict(ax=[(rM2, .30, 0)], ay=[(rM2, .55, 0)],
                          sx=[(rM2, -.03, .94), (rM2 + .7, .22, .03), (rN[2] - 1.4, .28, .02)], sy=[(rM2, .50, .0), (rN[2] - 1.4, .50, .0)],
                          lz=[(rM2, ln(1.6), .0), (rN[2] - 1.4, ln(1.68), .03)], cx=[(rM2, 0.0, .02), (rN[2] - 1.4, .05, .02)]), anchor="center", seed=94)
    shot("F4b_P07", 7, dict(sx=[(rN[2] - 2.0, "auto", None), (rN[2], .64, 0.0)], sy=[(rN[2] - 2.0, "auto", None), (rN[2], .21, 0.0)],
                           lz=[(rN[2] - 2.0, "auto", .03), (rN[2] - .75, ln(1.95), .15), (rN[2], ln(2.8), 1.2)], cx=[(rN[2] - 2.0, "auto", .02)],
                           roll=[(rN[2] - 2.0, 0.0, 0.0), (rN[2] - .5, 0.0, 0.0), (rN[2], -4.0, -15.0)]), seed=94)
    shot("F5_P06", 6, dict(sx=[(rN[2], .64, 0.0), (rS1 - .9, .62, .0), (rS1, .62, .0)], sy=[(rN[2], .21, 0.0), (rS1 - .95, .25, .0), (rS1, -.09, -.9)],
                          lz=[(rN[2], ln(1.6), .8), (rN[2] + .6, ln(1.6) + .2, .06), (rS1, ln(1.6) + .32, .02)],
                          roll=[(rN[2], 3.0, -15.0), (rN[2] + .55, 0.0, 0.0)]), seed=96)
    shot("F6_P03", 3, dict(ax=[(rS1, .58, 0)], ay=[(rS1, .5, 0)],
                          sx=[(rS1, .5, .0), (rN[3] - 1.4, .47, -.01)], sy=[(rS1, .80, -.9), (rS1 + .75, .55, -.04), (rN[3] - 1.4, .48, -.01)],
                          lz=[(rS1, ln(1.66), .0), (rN[3] - 1.4, ln(1.78), .02)], cz=[(rS1, 0.0, .0), (rS1 + .8, .01, .03), (rN[3] - 1.4, .12, .02)]),
         anchor="center", seed=97)
    shot("F6b_P03", 3, dict(sx=[(rN[3] - 2.0, "auto", None), (rN[3], .60, 0.0)], sy=[(rN[3] - 2.0, "auto", None), (rN[3], .23, 0.0)],
                           lz=[(rN[3] - 2.0, "auto", .02), (rN[3] - .75, ln(2.0), .15), (rN[3], ln(2.9), 1.2)], cz=[(rN[3] - 2.0, "auto", .02)]), seed=97)
    shot("F7_P01", 1, dict(sx=[(rN[3], .60, 0.0), (rN[3] + 2.0, .55, -.01), (rM3 - .95, .52, .0), (rM3, .93, .94)],
                          sy=[(rN[3], .23, 0.0), (rN[3] + 2.0, .29, .01), (rM3, .31, .0)],
                          lz=[(rN[3], ln(1.3), 1.0), (rN[3] + .6, ln(1.3) + .25, .05), (rM3, ln(1.3) + .42, .02)]), seed=99)
    shot("F8_P02", 2, dict(ax=[(rM3, .30, 0)], ay=[(rM3, .5, 0)],
                          sx=[(rM3, -.03, .94), (rM3 + .7, .22, .03), (rN[4] - 1.4, .28, .02)], sy=[(rM3, .55, .0), (rN[4] - 1.4, .52, .0)],
                          lz=[(rM3, ln(1.6), .0), (rN[4] - 1.4, ln(1.66), .02)]), anchor="center", seed=100)
    shot("F8b_P02", 2, dict(sx=[(rN[4] - 2.0, "auto", None), (rN[4], .62, 0.0)], sy=[(rN[4] - 2.0, "auto", None), (rN[4], .22, 0.0)],
                           lz=[(rN[4] - 2.0, "auto", .02), (rN[4] - .75, ln(1.95), .15), (rN[4], ln(2.8), 1.2)],
                           roll=[(rN[4] - 2.0, 0.0, 0.0), (rN[4] - .5, 0.0, 0.0), (rN[4], 4.0, 15.0)]), seed=100)
    shot("F9_P05", 5, dict(sx=[(rN[4], .62, 0.0), (rS2 - .9, .60, .0), (rS2, .60, .0)], sy=[(rN[4], .22, 0.0), (rS2 - .95, .24, .0), (rS2, -.10, -.9)],
                          lz=[(rN[4], ln(1.6), .8), (rN[4] + .6, ln(1.6) + .2, .06), (rS2, ln(1.6) + .32, .02)],
                          roll=[(rN[4], -3.0, 15.0), (rN[4] + .55, 0.0, 0.0)]), seed=102)
    shot("F10_P04", 4, dict(ax=[(rS2, .55, 0)], ay=[(rS2, .52, 0)],
                           sx=[(rS2, .52, .0), (tFC + .6, .50, -.004)], sy=[(rS2, .80, -.9), (rS2 + .75, .55, -.04), (tFC + .6, .47, -.008)],
                           lz=[(rS2, ln(1.66), .0), (tFC + .6, ln(1.85), .02)], cy=[(rS2, 0.0, .0), (rS2 + .8, -.01, -.02), (tFC + .6, -.08, -.01)]),
         anchor="center", seed=103)
    segs += [("F1_P05", tF + 1.5, tRet), ("F2_P04", tRet, rN[1]), ("F3_P08", rN[1], rM2), ("F4_P07", rM2, rN[2] - 1.7), ("F4b_P07", rN[2] - 1.7, rN[2]),
             ("F5_P06", rN[2], rS1), ("F6_P03", rS1, rN[3] - 1.7), ("F6b_P03", rN[3] - 1.7, rN[3]), ("F7_P01", rN[3], rM3),
             ("F8_P02", rM3, rN[4] - 1.7), ("F8b_P02", rN[4] - 1.7, rN[4]), ("F9_P05", rN[4], rS2), ("F10_P04", rS2, tFC)]
    trans += [("tinta", tF + 1.5, "PO7_P01", "F1_P05"), ("tinta", tRet, "F1_P05", "F2_P04"), ("estrela", rN[1], "F2_P04", "F3_P08"),
              ("chicote_h", rM2, "F3_P08", "F4_P07"), ("xf_lento", rN[2] - 1.7, "F4_P07", "F4b_P07"), ("estrela_giro", rN[2], "F4b_P07", "F5_P06", -1.0),
              ("chicote_v", rS1, "F5_P06", "F6_P03"), ("xf_lento", rN[3] - 1.7, "F6_P03", "F6b_P03"), ("estrela", rN[3], "F6b_P03", "F7_P01"),
              ("chicote_h", rM3, "F7_P01", "F8_P02"), ("xf_lento", rN[4] - 1.7, "F8_P02", "F8b_P02"), ("estrela_giro", rN[4], "F8b_P02", "F9_P05"),
              ("chicote_v", rS2, "F9_P05", "F10_P04")]

    # ================================================================== FECHAMENTO (319,1 – 333,2) e SAÍDA (→ cozinha)
    tS = SEC["saida"][0]; tK = tS + 1.15
    shot("FC_P08", 8, dict(ax=[(tFC - .5, .5, 0)], ay=[(tFC - .5, .44, 0)],
                          sx=[(tFC - .5, .50, .0), (tK + 1.4, .50, .0)], sy=[(tFC - .5, .54, -.006), (tK + 1.4, .47, -.003)],
                          lz=[(tFC - .5, ln(1.95), -.035), (tK + 1.4, ln(1.42), -.02)], cy=[(tFC - .5, 0.0, -.004), (tK + 1.4, -.04, -.002)]),
         anchor="center", seed=111)
    S["COZINHA"] = Flat("kitchen", [(tK - 1.2, 1.045), (tK + 1.6, 1.0), (999, 1.0)])
    segs += [("FC_P08", tFC, tK), ("COZINHA", tK, 999)]
    trans += [("tinta_desce", tFC, "F10_P04", "FC_P08"), ("pagina", tK, "FC_P08", "COZINHA", 2.2)]

    # ------------------------------------------------------------------ resolver "match" / "auto"
    seg_of = {nm: (a, b) for nm, a, b in segs}
    def resolve():
        for tr in trans:
            kind, ts, A, B = tr[:4]
            if B not in S or S[B].flat: continue
            for par in list(S[B].keys):
                k = S[B].keys[par]
                if not any(isinstance(v[1], str) for v in k): continue
                new = []
                for (t, v, sl) in k:
                    if v == "match":                                   # estrela de B no mesmo ponto da tela que a de A
                        st = S[A].star_screen(ts); v = float(st[0] / W_() if par == "sx" else st[1] / H_())
                    elif v == "auto":                                  # continuidade com A (mesmo ponto da estrela/câmera)
                        v, sl2 = auto_val(S[A], S[B], par, t)
                        if sl is None: sl = sl2
                    new.append((t, v, sl))
                S[B].keys[par] = new
    def auto_val(A, B, par, t):
        """valor e derivada que reproduzem, em B, a câmera de A no instante t (mesma placa)."""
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
            f = lambda tt: math.log(A.cam(tt)["z"])
            return f(t), (f(t + dt) - f(t - dt)) / (2 * dt)
        k = A.keys.get(par)
        if k is None: return 0.0, 0.0
        return float(V.herm(k, t)), float((V.herm(k, t + dt) - V.herm(k, t - dt)) / (2 * dt))
    import mm07_cena_v02 as V
    def W_(): return V.W
    def H_(): return V.H
    resolve()

    # ------------------------------------------------------------------ palavras (só as cantadas, no tempo medido)
    LAY = {  # id: (tamanho em fração da altura, posição (x, y) na tela)
        "E1_ESPERANCA": (.10, (.40, .80)),
        "R1B1_NASCEU": (.17, (.50, .76)), "R1B1_MENINO": (.13, (.33, .76)), "R1B1_NASCEU2": (.17, (.40, .76)),
        "R1B1_SALVADOR": (.12, (.47, .80)), "R1B1_BELEM": (.16, (.40, .80)),
        "R1B2_NASCEU": (.17, (.40, .78)), "R1B2_MENINO": (.13, (.42, .78)), "R1B2_NASCEU2": (.17, (.36, .76)),
        "R1B2_SALVADOR": (.12, (.45, .80)), "R1B2_BELEM": (.16, (.42, .78)),
        "E2_MANJEDOURA": (.10, (.42, .82)), "E2_MESSIAS": (.11, (.44, .80)),
        "R2B1_NASCEU": (.18, (.40, .78)), "R2B1_MENINO": (.13, (.50, .78)), "R2B1_NASCEU2": (.18, (.36, .76)),
        "R2B1_SALVADOR": (.12, (.44, .80)), "R2B1_BELEM": (.16, (.42, .78)),
        "R2B2_NASCEU": (.18, (.38, .78)), "R2B2_MENINO": (.13, (.48, .78)), "R2B2_NASCEU2": (.18, (.40, .76)),
        "R2B2_SALVADOR": (.12, (.44, .80)), "R2B2_BELEM": (.16, (.40, .78)),
        "P1_MARAVILHOSO": (.11, (.38, .74)), "P1_CONSELHEIRO": (.11, (.40, .80)), "P1_PRINCIPE": (.10, (.38, .76)), "P1_EMANUEL": (.15, (.38, .76)),
        "P2_MARAVILHOSO": (.13, (.38, .74)), "P2_CONSELHEIRO": (.13, (.40, .80)), "P2_PRINCIPE": (.115, (.38, .76)), "P2_EMANUEL": (.19, (.40, .76)),
        "RF1_NASCEU": (.18, (.44, .76)), "RF1_MENINO": (.13, (.42, .78)),
        "RF2_NASCEU": (.20, (.38, .76)), "RF2_MENINO": (.14, (.48, .78)), "RF3_NASCEU": (.20, (.38, .76)),
        "RF3_SALVADOR": (.13, (.44, .80)), "RF3_BELEM": (.17, (.40, .78)), "RF4_NASCEU": (.20, (.38, .76)), "RF4_MENINO": (.14, (.48, .78)),
        "RF5_NASCEU": (.21, (.38, .76)), "RF5_SALVADOR": (.13, (.44, .80)), "RF5_BELEM": (.18, (.40, .78)),
        "F_JESUS": (.17, (.50, .76)), "F_FELIZNATAL": (.14, (.50, .78)),
    }
    HOLD = {"NASCEU": 2.6, "MENINO": 2.4, "SALVADOR": 2.6, "BELÉM": 2.3, "MARAVILHOSO": 3.6, "CONSELHEIRO": 4.2,
            "PRÍNCIPE DA PAZ": 5.5, "EMANUEL": 5.0, "ESPERANÇA": 2.6, "MANJEDOURA": 2.8, "MESSIAS": 2.2, "JESUS": 2.0, "FELIZ NATAL": 3.6}
    pal = [p for p in mk["palavras"] if p.get("na_tela", True)]
    pal.sort(key=lambda p: p["t_inicio"])
    cuts = sorted(tr[1] for tr in trans if tr[0] in ("estrela", "estrela_giro", "chicote_h", "chicote_v", "chicote_v_sobe", "pagina", "tinta", "tinta_desce"))
    words = []
    for i, pw_ in enumerate(pal):
        t0 = pw_["t_inicio"]; sz, pos = LAY[pw_["id"]]
        t_off = t0 + HOLD[pw_["palavra"]]
        if i + 1 < len(pal): t_off = min(t_off, pal[i + 1]["t_inicio"] - .30)
        nxt = [c for c in cuts if c > t0 + .3]
        if nxt and nxt[0] - .08 - t0 >= .9: t_off = min(t_off, nxt[0] - .08)
        if pw_["id"] == "F_FELIZNATAL": t_off = tK - .9                  # respira e sai antes da página
        sc = next(nm for nm, a, b in segs if a <= t0 < b)
        words.append(Word(pw_["id"], pw_["palavra"], t0, t_off, sz, pos, S[sc], seg_of[sc][1]))

    hits = []
    for pw_ in pal:
        k = {"NASCEU": 1.0, "EMANUEL": .8, "JESUS": .7, "FELIZ NATAL": .55, "BELÉM": .45}.get(pw_["palavra"], .3)
        if pw_["palavra"] in ("MARAVILHOSO", "CONSELHEIRO", "PRÍNCIPE DA PAZ"): k = .5
        if pw_["id"].startswith(("E1_", "E2_")): k = .2
        hits.append((pw_["t_inicio"], k))
    hits.append((tE, .8))                                                # entrada cheia da banda
    goldk = [(0, 0.0), (186.0, 0.0), (206.0, .10), (226.0, .18), (241.0, .35), (262.0, .58), (tRet, .62), (279.0, .78),
             (316.0, .85), (tFC + 4, .62), (tS, .50), (336.2, .50)]
    return S, segs, trans, words, hits, goldk
