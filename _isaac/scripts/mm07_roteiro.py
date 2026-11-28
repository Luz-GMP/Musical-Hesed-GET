"""Exporta o plano da prévia (cenas, transições, palavras, pulsos) para o JSON de marcadores e gera as tabelas
do roteiro de edição (Markdown) a partir do MESMO plano que comanda o render. LOCAL (_isaac/).
  python _isaac/scripts/mm07_roteiro.py  → atualiza MM07_marcadores_v02.json (cenas/transicoes) e imprime as tabelas em _isaac/work/mm07m/roteiro_tabelas.md
"""
import json, math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import mm07_musica_v01 as E
import mm07_cena_v02 as V

NOMES = {1: "P01 estrela de perto", 2: "P02 oliveira/galhos (contra-plongée)", 3: "P03 estrada para Belém", 4: "P04 Belém de perto (ruas, muros)",
         5: "P05 vista alta das colinas", 6: "P06 roda dourada (céu com círculos)", 7: "P07 olival", 8: "P08 horizonte dourado com Belém"}
TR = {"estrela": "zoom pela estrela (match de posição)", "estrela_giro": "zoom pela estrela com giro", "chicote_h": "chicote horizontal",
      "chicote_v": "chicote vertical (desce)", "chicote_v_sobe": "chicote vertical (sobe)", "tinta": "tinta dourada subindo",
      "tinta_desce": "tinta dourada descendo", "pagina": "virar a página", "xf_lento": "fusão invisível (mesma placa, mesma câmera)", "luz": "fusão no clarão"}

def mmss(t): m = int(t // 60); return f"{m:02d}:{t - 60 * m:04.1f}"
def hms(t): h = int(t // 3600); m = int((t % 3600) // 60); return f"{h:02d}:{m:02d}:{t % 60:06.3f}"

def movimento(sc, a, b):
    if sc.flat: return "zoom lento" if abs(E.kf(sc.zk, a) - E.kf(sc.zk, b)) > .005 else "parado"
    c0, c1 = sc.cam(a + .05), sc.cam(b - .05); d = []
    dz = math.log(c1["z"] / c0["z"])
    if dz > .08: d.append("avanço (push-in)" if dz < .5 else "avanço rápido")
    elif dz < -.08: d.append("recuo (pull-out)")
    st0, st1 = sc.star_screen(a + .05), sc.star_screen(b - .05)
    dx, dy = (st1 - st0) / np.array([E.W, E.H])
    if abs(dy) > .12: d.append("inclina para baixo (tilt)" if dy < 0 else "inclina para cima (tilt)")
    if abs(dx) > .12: d.append("panorâmica")
    kx = sc.keys.get("cx"); ky = sc.keys.get("cy"); kz = sc.keys.get("cz")
    if kx and abs(V.herm(kx, b) - V.herm(kx, a)) > .03: d.append("dolly lateral (paralaxe)")
    if ky and abs(V.herm(ky, b) - V.herm(ky, a)) > .03: d.append("grua")
    if kz and V.herm(kz, b) - V.herm(kz, a) > .04: d.append("dolly para a frente")
    kr = sc.keys.get("roll")
    if kr and max(abs(V.herm(kr, t)) for t in np.linspace(a, b, 9)) > 1.5: d.append("giro")
    return ", ".join(d) or "deriva lenta"

def main():
    E.configure(0.5)
    mk = json.load(open(E.MK, encoding="utf8"))
    C = E.Clip(E.build(mk, E.Shot, E.Flat, E.Word))
    sec = mk["secoes"]
    def sec_of(t):
        r = [s["id"] for s in sec if s["t0"] <= t + 1e-6 < s["t1"]]
        return r[0] if r else "saida"
    tin = {tr[3]: tr for tr in C.trans}; tout = {tr[2]: tr for tr in C.trans}
    cenas, rows = [], []
    for nm, a, b in C.segs:
        b = min(b, E.DUR); sc = C.S[nm]
        placa = "bebê MM-06 (realista)" if nm == "BEBE" else ("cozinha MM03-Q01 (realista)" if nm == "COZINHA" else NOMES[sc.n])
        ang = "" if sc.flat else ("âncora na estrela" if sc.anchor == "star" else "âncora num ponto da paisagem")
        mov = movimento(sc, a, b)
        ws = [w for w in C.words if a <= w.t_voz < b]
        hits = [h for h in C.hits if a <= h[0] < b and h[1] >= .45]
        cenas.append(dict(id=nm, placa=placa, t0=round(a, 3), t1=round(b, 3), secao=sec_of(a), angulo=ang, movimento=mov,
                          entrada=TR[tin[nm][0]] if nm in tin else "início", saida=TR[tout[nm][0]] if nm in tout else "fim",
                          palavras=[{"id": w.wid, "palavra": w.txt, "t_voz": round(w.t_voz, 2), "t_saida": round(w.t_off, 2)} for w in ws]))
        rows.append(f"| {mmss(a)}–{mmss(b)} | {sec_of(a)} | {nm} · {placa} | {ang} | {mov} | {TR[tin[nm][0]] if nm in tin else 'início'} | "
                    f"{TR[tout[nm][0]] if nm in tout else 'fim'} | {'; '.join(f'{w.txt} {w.t_voz:.2f}' for w in ws) or '—'} | "
                    f"{', '.join(f'{h[0]:.2f}' for h in hits) or '—'} |")
    trans = [dict(tipo=tr[0], t=round(tr[1], 3), de=tr[2], para=tr[3]) for tr in C.trans]
    mk["cenas"] = cenas; mk["transicoes"] = trans
    json.dump(mk, open(E.MK, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    out = ["| Tempo (mm:ss.s) | Seção | Cena · placa | Ângulo | Movimento | Entra por | Sai por | Palavra (tempo na voz, s) | Pulso de luz (s) |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"] + rows
    out += ["", "TRANSICOES", "| Tempo no MP4 | Tipo | De → Para |", "| --- | --- | --- |"]
    out += [f"| {hms(tr[1])} | {TR[tr[0]]} | {tr[2]} → {tr[3]} |" for tr in C.trans]
    out += ["", "PALAVRAS", "| Palavra | Entra na tela (s) | Início na voz (s) | Sai (s) | Cena |", "| --- | --- | --- | --- | --- |"]
    for w in C.words:
        sc = next(nm for nm, a, b in C.segs if a <= w.t_voz < b)
        out.append(f"| {w.txt} | {w.t_on:.2f} | {w.t_voz:.2f} | {w.t_off:.2f} | {sc} |")
    Path(E.ROOT / "_isaac/work/mm07m/roteiro_tabelas.md").write_text("\n".join(out), encoding="utf8")
    print(len(cenas), "cenas,", len(trans), "transições,", len(C.words), "palavras")

if __name__ == "__main__":
    main()
