"""Gera _isaac/edicao/MM07_roteiro-de-edicao_v02.md a partir do plano e dos marcadores v03 (LOCAL)."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mm07_musica_v02 as X, mm07_plano_v02 as PL
R = X.ROOT

PLACA = {1: "estrela em detalhe", 2: "galhos de oliveira e estrela", 3: "caminho", 4: "Belém de perto", 5: "vista alta de Belém", 6: "roda dourada",
         7: "olival", 8: "horizonte dourado", 9: "Via Láctea sobre o deserto", 10: "lua crescente e névoa", 11: "estrada sob nuvens baixas",
         12: "cisterna de pedra", 13: "oliveiras e muro", 14: "brasas da fogueira", 15: "arco de pedra com a estrela", 16: "terraço com escada",
         17: "horizonte com nuvens douradas", 18: "porta com lamparina (vazia)", 19: "beco de Belém (vazio)", 20: "estábulo por fora (vazio)",
         21: "interior do estábulo, feixe (vazio)", 22: "vale com névoa e luzes", 23: "colunas de luz dourada", 24: "céu rasgado por raios",
         25: "amanhecer rosa-ouro", 26: "Belém com janelas acesas"}
CAM = {"_A_": "chega pela estrela, desacelera e assenta; sai em chicote para a direita",
       "_B_": "entra do chicote vindo da esquerda, deriva; depois vai à estrela e acelera o zoom",
       "_C_": "chega por giro na estrela, o giro assenta; inclina para baixo (chicote vertical)",
       "_D_": "entra do chicote vertical (a imagem sobe), assenta e deriva com dolly lento",
       "I1": "tilt lento do horizonte ao céu, leve giro", "I2": "deriva lateral com paralaxe das oliveiras e da névoa",
       "I3": "estrela em detalhe; zoom pela estrela na entrada da banda", "E1a": "chega pela estrela e recua revelando a estrada",
       "E1b": "plongée: desce para a estrada e avança; chicote para a esquerda", "E2": "travelling lateral (paralaxe das árvores)",
       "E3": "push-in lento na cisterna", "E4": "plano fechado nas brasas, tilt para cima; chicote vertical",
       "E5": "entra do chicote (o céu desce) e assenta", "E6": "avanço para o vale com névoa (ESPERANÇA)",
       "R1_pre": "dolly atravessando o arco até a estrela", "O_": "pull-out lento (respiro)", "S1": "plano próximo, deriva lenta",
       "S2": "dolly para dentro do beco (paralaxe forte dos muros)", "S3": "push-in na manjedoura vazia (MANJEDOURA)",
       "S4": "tilt do chão ao feixe e à estrela; zoom pela estrela", "PO1": "push-in contínuo pela coluna de luz",
       "PO": "avanço contínuo atravessando a estrela/coluna a cada título", "PO7": "giro pela estrela no EMANUEL, assenta",
       "F1": "pull-out lento na queda da banda", "F2": "grua subindo até a estrela na retomada", "FC": "settle e pull-out; FELIZ NATAL respira",
       "BEBE": "último bebê do MM-06, zoom lento", "COZINHA": "cozinha MM03-Q01 parada"}

def cam(nm):
    for k in sorted(CAM, key=len, reverse=True):
        if k in nm: return CAM[k] + (" (aproximação)" if nm.endswith("b") and "_D_" in nm else "")
    return ""

def tc(t): m, s = divmod(t, 60); return f"{int(m):02d}:{s:06.3f}"

def main():
    X.configure(0.5); mk = json.load(open(X.MK, encoding="utf8"))
    S, segs, trans, goldk, tK = PL.build(mk, X.Shot, X.M1.Flat)
    fit = json.load(open(PL.FIT)) if PL.FIT.exists() else {}
    sec = mk["secoes"]
    L = []
    L += ["# MM-07 · Nasceu em Belém · roteiro de edição da prévia v02 (ENSAIO) · LOCAL", "",
          "> Arquivo local (`_isaac/`), fora do Git. Contém tempos da letra só para o ensaio. Nada aqui é aprovação da direção.", "",
          "| Campo | Valor |", "| --- | --- |",
          "| Peça | MM-07 · Cena 3 · responsável Isaac · música Nasceu em Belém (Marcus Salles) |",
          "| Arquivo de revisão | `_isaac/out/HESED_C03_MM-07_nasceu-em-belem_ENSAIO_v02_540p-com-audio.mp4` (960×540, 30 fps, H.264 + AAC, só revisão) |",
          "| Arquivo sem áudio | `_isaac/out/HESED_C03_MM-07_nasceu-em-belem_ENSAIO_v02_540p.mp4` (D-54) |",
          "| Marcadores | `_isaac/edicao/MM07_marcadores_v03.json` (seções, palavras-chave, letra dos refrões, acertos) |",
          "| Letra dos refrões | `_isaac/edicao/MM07_letra_refroes_tempos.json` (palavra, início, fim estimado, margem, incerto, fonte) |",
          "| Áudio | `_isaac/audio/MM07_nasceu-em-belem_master.wav` (áudio do vídeo; **não é o master**, P-02) |",
          "| Motor | `_isaac/scripts/mm07_musica_v02.py` + `mm07_plano_v02.py` (importa o motor da v01 sem alterá-lo) |",
          "| Situação | ENSAIO. Estilo gravura, letra animada nos refrões e palavras de estrofe **pendentes de aprovação da direção** |", "",
          "## Decisão pendente: letra animada nos refrões", "",
          "Pedido do Isaac em 27/11/2026: nos refrões a letra aparece **inteira**, palavra por palavra no instante cantado; nas estrofes continuam só palavras-chave. "
          "Isso **contraria o briefing** (\"playback é coreografia com a música; nunca lyric video\") e **precisa de aprovação da direção** antes de virar decisão em `docs/decisoes.md`. "
          "Até lá, vale só para esta prévia. Alternativa pronta: voltar às palavras-chave da v01 (NASCEU, MENINO, SALVADOR, BELÉM).", "",
          "## Seções", "", "| Seção | Início | Fim |", "| --- | --- | --- |"]
    L += [f"| {s['nome']} | {tc(s['t0'])} | {tc(s['t1'])} |" for s in sec]
    L += ["", "## Roteiro por plano (timecode do MP4 = tempo da faixa)", "",
          "| # | Início | Fim | Plano | Placa | Câmera | Entra por | Zoom mín. (+ln) |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    tin = {tr[3]: tr[0] for tr in trans}
    for i, (nm, a, b) in enumerate(sorted(segs, key=lambda s: s[1])):
        s = S[nm]; n = getattr(s, "n", None)
        pl = f"P{n:02d} {PLACA[n]}" if n else ("bebê MM-06" if nm == "BEBE" else "cozinha MM03-Q01")
        L.append(f"| {i + 1} | {tc(a)} | {tc(min(b, X.DUR))} | `{nm}` | {pl} | {cam(nm)} | {tin.get(nm, 'início')} | {fit.get(nm, 0):.2f} |")
    L += ["", "## Transições", "", "| Tempo | Tipo | De → para |", "| --- | --- | --- |"]
    L += [f"| {tc(tr[1])} | {tr[0]} | `{tr[2]}` → `{tr[3]}` |" for tr in trans]
    L += ["", "## Palavras na tela", "", "### Estrofes, ponte e fechamento (palavras-chave, como na v01)", "",
          "| Palavra | Início na voz | Margem | Incerto | Tipo |", "| --- | --- | --- | --- | --- |"]
    L += [f"| {p['palavra']} | {tc(p['t_inicio'])} | ±{p['margem_s']:.2f} | {'sim' if p['incerto'] else ''} | {p['tipo']} |" for p in sorted(mk["palavras"], key=lambda p: p["t_inicio"])]
    L += ["", "### Refrões (letra inteira · pendente da direção)", "",
          "Cada linha é uma composição: NASCEU grande; MENINO, SALVADOR, BELÉM grandes; palavras funcionais menores e inclinadas. "
          "Cada palavra entra 0,06 s antes do início medido, com animação diferente da vizinha (desliza, tracking, corte, foco, letras, tinta, slam); "
          "todas ficam até o fim da linha e saem em cascata suave.", "",
          "| Linha | Palavra | Início | Margem | Incerto | Fonte |", "| --- | --- | --- | --- | --- | --- |"]
    for p in mk["letra_refroes"]:
        L.append(f"| {p['linha']} | {p['palavra']} | {tc(p['t_inicio'])} | ±{p['margem_s']:.2f} | {'**sim**' if p['incerto'] else ''} | {p['fonte']} |")
    L += ["", "## Marcadores (formato do guia de timecodes)", "",
          "| Marcador | Tempo no MP4 | Referência | Telão | Luz e transição | Situação |", "| --- | --- | --- | --- | --- | --- |",
          "| INÍCIO | 00:00:00.000 | Último bebê do MM-06 (mesmo quadro de saída do MM-06) | Iniciar playback junto com a faixa | Virar a página para o céu P09 (0:01,4–0:04,1) | Conferir em ensaio |"]
    for s in sec[1:-1]:
        L.append(f"| SEÇÃO · {s['nome']} | 00:{tc(s['t0'])} | Tempo da faixa (áudio do vídeo) | Troca de trecho | Ver transições | A conferir no master |")
    for k, v in sorted(mk["acertos"].items(), key=lambda kv: kv[1]):
        if k.endswith("NASCEU") or k.endswith("NASCEU2"):
            L.append(f"| SINC · NASCEU ({k}) | 00:{tc(v)} | Voz | Pulso de luz da estrela | Troca pela estrela | Medido por máquina; conferir a ouvido |")
    L += [f"| SAÍDA | 00:{tc(X.DUR)} | Último quadro: cozinha MM03-Q01 parada | Fica na cozinha (Cena 4) | Página vira para a cozinha em 00:{tc(tK - 1.1)}–00:{tc(tK + 1.1)} | Conferir em ensaio |", "",
          "## Incertezas e pendências", "",
          "- Tempos medidos por máquina (CTC + v01), sem ouvir a faixa. Os **incertos** estão marcados acima; os principais: NASCEU do 2º bloco de cada refrão (126,50 e 216,50, pela grade), RF4 e RF5 (299,05 e 309,05), as palavras curtas O/EM e os BELÉM de fim de linha.",
          "- O \"Nosso\" do RF3 e do RF5 e o \"Ninguém\" de vários blocos ficaram com confiança baixa; o tempo vem do modelo de linha (NASCEU + deslocamento médio).",
          "- O áudio é o do vídeo do YouTube, não o master (P-02). Se a faixa de palco for um recorte, todos os tempos mudam.",
          "- Direção: estilo gravura, letra animada nos refrões, palavras de estrofe (ESPERANÇA, MANJEDOURA, MESSIAS) e títulos da ponte.",
          "- Teste no LED não feito.", "",
          "## Comandos", "", "```",
          "python _isaac/scripts/mm07_letra_v02.py              # tempos da letra → marcadores v03",
          "python _isaac/scripts/mm07_musica_v02.py --prep       # camadas",
          "python _isaac/scripts/mm07_musica_v02.py --fit        # zoom mínimo por plano",
          "python _isaac/scripts/mm07_musica_v02.py --audio --workers 8 --out _isaac/out/HESED_C03_MM-07_nasceu-em-belem_ENSAIO_v02_540p-com-audio.mp4",
          "# 1080p (só depois da aprovação, sem áudio):",
          "python _isaac/scripts/mm07_musica_v02.py --prep --q 1.0",
          "python _isaac/scripts/mm07_musica_v02.py --q 1.0 --workers 4 --out _isaac/out/HESED_C03_MM-07_nasceu-em-belem_ENSAIO_v02_1080p.mp4",
          "```", ""]
    (R / "_isaac/edicao/MM07_roteiro-de-edicao_v02.md").write_text("\n".join(L), encoding="utf8")
    # transições e cenas também no JSON de marcadores
    mk["cenas"] = [dict(id=nm, placa=getattr(S[nm], "n", None), t0=round(a, 3), t1=round(min(b, X.DUR), 3)) for nm, a, b in sorted(segs, key=lambda s: s[1])]
    mk["transicoes"] = [dict(tipo=tr[0], t=round(tr[1], 3), de=tr[2], para=tr[3]) for tr in trans]
    json.dump(mk, open(X.MK, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print("ok")

if __name__ == "__main__":
    main()
