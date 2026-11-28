"""MM-07 · tempos por palavra dos REFRÕES (letra inteira) + marcadores v03. LOCAL (_isaac/), nunca vai para o repo.
Entrada: alinhamento CTC (mm07_alinha_v02.py / mm07_alinha2_v02.py; valores copiados abaixo) + NASCEU medidos na v01.
Correção: o CTC marca as palavras do meio da linha ~0,15–0,28 s depois do que as janelas do whisper (v01) confirmaram
(MENINO, SALVADOR, BELÉM); usa-se CTC − 0,15 s. NASCEU isolado: sem correção (CTC = v01 ± 0,06 s).
"""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[2]
COR = 0.15
TA = [("NINGUÉM", 4.05), ("PÔDE", 4.43), ("IMPEDIR", 5.13), ("O", 6.58), ("MENINO", 6.69), ("NASCEU", 7.33)]
TB = [("NOSSO", 4.39), ("SALVADOR", 4.87), ("NASCEU", 6.55), ("EM", 7.46), ("BELÉM", 7.70)]
# CTC (melhor passada) [(início, conf)] por linha, na ordem de TA/TB
CTC = {
 "R1B1a": [(100.53, .36), (100.87, .37), (101.59, .48), (103.07, .18), (103.19, .69), (104.20, .36)],
 "R1B1b": [(110.78, .78), (111.26, .71), (113.04, .76), (113.99, .48), (114.21, .59)],
 "R1B2a": [(120.63, .56), (120.99, .32), (121.65, .71), (123.09, .49), (123.21, .53), (123.84, .41)],
 "R1B2b": [(130.91, .74), (131.43, .51), (133.05, .97), (133.96, .92), (134.20, .59)],
 "R2B1a": [(190.57, .16), (190.97, .63), (191.65, .35), (193.11, .96), (193.21, .98), (193.84, .26)],
 "R2B1b": [(200.89, .57), (201.33, .56), (203.07, .57), (204.12, .38), (204.34, .28)],
 "R2B2a": [(210.56, .04), (210.88, .31), (211.71, .40), (213.15, .34), (213.23, .27), (214.35, .30)],
 "R2B2b": [(220.91, .98), (221.43, .68), (223.09, .46), (223.96, .12), (224.20, .35)],
 "RF1a":  [(273.03, .24), (273.39, .60), (274.00, .50), (275.62, 1.0), (275.70, 1.0), (276.72, .28)],
 "RF2a":  [(283.03, .18), (283.35, .53), (284.18, .37), (285.60, .86), (285.72, .65), (286.54, .13)],
 "RF3b":  [(293.38, .13), (293.87, .27), (295.57, .59), (296.41, .50), (296.65, .02)],
 "RF4a":  [(303.73, .12), (304.32, .52), (304.72, .43), (305.58, .20), (305.70, .58), (306.62, .38)],
 "RF5b":  [(313.36, .14), (313.86, .30), (315.56, .49), (316.52, .44), (316.72, .02)],
}
# NASCEU isolados: (tempo, margem, incerto, fonte)
NS = {"R1B1": (96.50, .10, False, "v02 janelas + CTC 96,56"), "R1B1b": (106.55, .10, False, "v02 janelas + CTC 106,47"),
      "R1B2": (116.50, .15, False, "grade + CTC 116,56"), "R1B2b": (126.50, .20, True, "grade; CTC 125,84 com conf. baixa"),
      "R2B1": (186.52, .12, False, "grade + CTC 186,52"), "R2B1b": (196.52, .12, False, "grade + modelos + CTC 196,52"),
      "R2B2": (206.52, .12, False, "grade + CTC 206,53"), "R2B2b": (216.50, .20, True, "grade; CTC 216,94 com conf. baixa"),
      "RF1": (269.10, .15, False, "CTC 269,09/269,18 + v01 269,05"), "RF2": (279.05, .10, False, "v01 janelas + CTC 279,01"),
      "RF3": (289.02, .15, False, "CTC 289,02/289,03 + v01"), "RF4": (299.05, .25, True, "deduzido de MENINO (CTC) e da grade 299,07; NASCEU não alinhou"),
      "RF5": (309.05, .20, True, "CTC 309,14 (conf. baixa) + SALVADOR − 4,87 = 308,99")}
LINES = [("R1B1", "a"), ("R1B1b", "b"), ("R1B2", "a"), ("R1B2b", "b"), ("R2B1", "a"), ("R2B1b", "b"), ("R2B2", "a"), ("R2B2b", "b"),
         ("RF1", "a"), ("RF2", "a"), ("RF3", "b"), ("RF4", "a"), ("RF5", "b")]
SEC = {"R1": "refrao1", "R2": "refrao2", "RF": "refrao_final"}

def main():
    pal = []; ac = {}
    for key, kind in LINES:
        blk = key[:4] if not key.startswith("RF") else key[:3]
        tN, mg, inc, src = NS[key]
        lid = f"{blk}{kind}"                         # linha do texto (a = ninguém…, b = nosso…)
        nid = f"{lid}_N"
        pal.append(dict(id=nid, linha=lid + "0", palavra="NASCEU", t_inicio=tN, margem_s=mg, incerto=inc, fonte=src, papel="nasceu"))
        T = TA if kind == "a" else TB; c = CTC[lid]
        for i, ((w, rel), (tc, cf)) in enumerate(zip(T, c)):
            tmpl = tN + rel - COR; est = tc - COR
            lim = 1.2 if lid == "RF4a" else 0.35      # RF4: o cantor atrasa "pôde impedir" (2 passadas concordam)
            if cf < 0.10 or abs(est - tmpl) > lim:
                t, inc2, f = tmpl, True, f"modelo de linha (NASCEU + {rel:.2f} s); CTC {tc:.2f} conf {cf:.2f} descartado"
            else:
                t, inc2, f = est, cf < 0.3, f"CTC {tc:.2f} − {COR} (conf {cf:.2f})"
            pal.append(dict(id=f"{lid}_{i + 1:02d}_{w}", linha=lid + "1", palavra=w, t_inicio=round(t, 2),
                            margem_s=0.15 if not inc2 else 0.3, incerto=inc2, fonte=f, papel="linha"))
    pal.sort(key=lambda p: p["t_inicio"])
    for i, p in enumerate(pal):
        nx = pal[i + 1]["t_inicio"] if i + 1 < len(pal) else p["t_inicio"] + 1.5
        p["t_fim_est"] = round(min(nx, p["t_inicio"] + (2.6 if p["papel"] == "nasceu" else 1.4)), 2)
    # acertos (ids da v01, usados pelo plano para as trocas)
    g = {p["id"]: p["t_inicio"] for p in pal}
    for blk, L in [("R1B1", "R1B1"), ("R1B2", "R1B2"), ("R2B1", "R2B1"), ("R2B2", "R2B2")]:
        ac[f"{blk}_NASCEU"] = g[f"{L}a_N"]; ac[f"{blk}_MENINO"] = g[f"{L}a_05_MENINO"]
        ac[f"{blk}_NASCEU2"] = g[f"{L}b_N"]; ac[f"{blk}_SALVADOR"] = g[f"{L}b_02_SALVADOR"]; ac[f"{blk}_BELEM"] = g[f"{L}b_05_BELÉM"]
    for k in ("RF1", "RF2", "RF4"): ac[f"{k}_NASCEU"] = g[f"{k}a_N"]; ac[f"{k}_MENINO"] = g[f"{k}a_05_MENINO"]
    for k in ("RF3", "RF5"): ac[f"{k}_NASCEU"] = g[f"{k}b_N"]; ac[f"{k}_SALVADOR"] = g[f"{k}b_02_SALVADOR"]; ac[f"{k}_BELEM"] = g[f"{k}b_05_BELÉM"]
    out = dict(aviso="LOCAL · letra só para o ensaio (decisão do Isaac 27/11/2026, PENDENTE de aprovação da direção: contraria 'playback não é lyric video'). Não subir ao repo.",
               metodo="Alinhamento forçado CTC (wav2vec2 XLSR-53 pt, Viterbi próprio) no canal central do áudio do vídeo (não é o master, P-02), janela por linha em volta do NASCEU; 2ª passada com janelas divididas nos blocos fracos; correção −0,15 s; valores fora do modelo de linha (> 0,35 s) ou conf < 0,15 → modelo de linha (incerto).",
               palavras=pal, acertos=ac)
    json.dump(out, open(R / "_isaac/edicao/MM07_letra_refroes_tempos.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    mk = json.load(open(R / "_isaac/edicao/MM07_marcadores_v02.json", encoding="utf8"))
    keep = [p for p in mk["palavras"] if not (p["id"].startswith(("R1", "R2", "RF")))]
    mk["versao"] = "v03 (prévia v02 da música · ENSAIO)"; mk["palavras"] = keep; mk["letra_refroes"] = pal; mk["acertos"] = ac
    mk["aviso_letra"] = out["aviso"]
    json.dump(mk, open(R / "_isaac/edicao/MM07_marcadores_v03.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    for p in pal: print(f'{p["id"]:22s} {p["t_inicio"]:8.2f} {"*" if p["incerto"] else " "}')
    print(ac)

if __name__ == "__main__":
    main()
