"""Gera _isaac/edicao/MM07_marcadores.json (PROVISÓRIO) a partir de palavras-tempo + onsets.
Fonte da verdade depois de gerado: o JSON, editável à mão."""
import json, bisect
E = "_isaac/edicao/"
pal = json.load(open(E + "MM07_palavras-tempo.json", encoding="cp1252"))["chaves"]
ons = json.load(open(E + "MM07_analise-bruta.json", encoding="utf8"))["onsets"]
def snap(t, tol=0.2):
    i = bisect.bisect_left(ons, t); c = [ons[j] for j in (i-1, i) if 0 <= j < len(ons)]
    b = min(c, key=lambda o: abs(o - t)) if c else t
    return round(b if abs(b - t) <= tol else t, 3)
SEC = [("entrada", 0, 8), ("intro", 8, 36), ("estrofe1", 36, 94), ("refrao1", 94, 136), ("estrofe2", 136, 185),
       ("refrao2", 185, 227), ("ponte1", 227, 247), ("ponte2", 247, 267), ("refrao_final", 267, 322), ("fechamento", 322, 336.2)]
def sec_of(t):
    for n, a, b in SEC:
        if a <= t < b: return n
    return SEC[-1][0]
hits = [{"t": snap(c["t"]), "t_voz": c["t"], "secao": sec_of(c["t"])} for c in pal if c["palavra"] == "NASCEU" and c["t"] < 327]
bel = [{"t": round(c["t"], 2), "secao": sec_of(c["t"])} for c in pal if c["palavra"] == "BELÉM"]
# títulos da ponte: 2ª vez medida (249.3/253.6/258.0), 1ª vez e EMANUEL estimados pelo mesmo passo
tit = []
for base, sec in ((229.3, "ponte1"), (249.3, "ponte2")):
    for k, w in enumerate(["MARAVILHOSO", "CONSELHEIRO", "PRÍNCIPE DA PAZ", "EMANUEL"]):
        t = base + [0, 4.3, 8.7, 13.0][k] - (0 if k < 3 else 0.2)
        tit.append({"t": round(t, 2), "palavra": w, "secao": sec, "estimado": not (sec == "ponte2" and k < 3) and not (sec == "ponte1" and k == 0)})
out = {"versao": "provisorio-v01", "fps": 30, "duracao": 336.2,
       "aviso": "Tempos de voz por transcrição automática (±0,3 s) e batidas por librosa. CONFERIR A OUVIDO. Editar este arquivo é a forma de corrigir.",
       "secoes": [{"nome": n, "t0": a, "t1": b} for n, a, b in SEC],
       "acertos_nasceu": hits, "belem": bel, "titulos": tit,
       "feliz_natal": {"t": 329.4}, "impact_frames": [hits[0]["t"], tit[-1]["t"]]}
json.dump(out, open(E + "MM07_marcadores.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(len(hits), "acertos;", len(bel), "belém;", len(tit), "títulos")
