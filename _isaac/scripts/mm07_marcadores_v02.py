"""Gera _isaac/edicao/MM07_marcadores_v02.json (fonte da verdade da prévia da música inteira v01). LOCAL.
Só palavras-chave e tempos; nada da letra. Editar a tabela abaixo (ou o JSON) é a forma de corrigir.

Fontes de cada tempo (campo "fonte"):
  v02      = medido na prévia de cena v02 (janelas cortadas + espectrograma), já conferido em quadros
  modelos  = consenso faster-whisper large-v3 (canal central e mono) + small (central e mono), palavra a palavra
  grade    = tempo forte da grade de batidas (librosa, ~95,7 bpm, período de 16 tempos = 10,03 s) + espectrograma do canal central
  janelas  = janelas cortadas progressivamente (a palavra some quando a janela começa depois do início)
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]

# id, palavra na tela, t_inicio (s), incerteza (s), incerto?, fonte, nota
P = [
    ("E1_ESPERANCA", "ESPERANÇA", 87.95, .15, False, "modelos+janelas", "estrofe 1 · palavra de estrofe PROPOSTA (aprovar ou cortar)"),
    ("R1B1_NASCEU", "NASCEU", 96.50, .10, False, "v02", ""),
    ("R1B1_MENINO", "MENINO", 102.90, .15, False, "v02", ""),
    ("R1B1_NASCEU2", "NASCEU", 106.55, .10, False, "v02", ""),
    ("R1B1_SALVADOR", "SALVADOR", 111.10, .15, False, "v02", ""),
    ("R1B1_BELEM", "BELÉM", 114.05, .20, True, "v02", "já era o mais incerto na v02"),
    ("R1B2_NASCEU", "NASCEU", 116.50, .15, False, "grade+espectrograma", "modelos marcam só o início do trecho; método validado: janelas large-v3 confirmam 96,50 e 106,55 (v02) e o tempo forte cai no mesmo ponto"),
    ("R1B2_MENINO", "MENINO", 122.95, .15, False, "modelos+janelas", "large-v3 122,86/122,90; small 123,18; janela ≤123,1"),
    ("R1B2_NASCEU2", "NASCEU", 126.50, .15, False, "grade+espectrograma", ""),
    ("R1B2_SALVADOR", "SALVADOR", 131.00, .15, False, "modelos+janelas", "large-v3 130,96/131,00; janela ≤131,1"),
    ("R1B2_BELEM", "BELÉM", 134.00, .20, True, "modelos", "large-v3 133,98; small 134,15; janelas não reconheceram"),
    ("E2_MANJEDOURA", "MANJEDOURA", 166.75, .30, True, "modelos", "estrofe 2 · PROPOSTA · modelos ouviram mal a palavra; trecho começa 166,42 com uma palavra curta antes"),
    ("E2_MESSIAS", "MESSIAS", 184.05, .20, False, "modelos", "estrofe 2 · PROPOSTA · large-v3 184,06 (central e mono)"),
    ("R2B1_NASCEU", "NASCEU", 186.52, .15, False, "grade+espectrograma", ""),
    ("R2B1_MENINO", "MENINO", 192.95, .15, False, "modelos+janelas", "large-v3 192,86/192,98; janela ≤193,1"),
    ("R2B1_NASCEU2", "NASCEU", 196.52, .12, False, "grade+modelos", "large-v3 196,58/196,62"),
    ("R2B1_SALVADOR", "SALVADOR", 201.15, .15, False, "modelos", "large-v3 201,16/201,18"),
    ("R2B1_BELEM", "BELÉM", 203.90, .20, True, "modelos", "large-v3 203,86/203,88; small 204,0"),
    ("R2B2_NASCEU", "NASCEU", 206.52, .15, False, "grade+modelos", "large-v3 (mono) 206,62"),
    ("R2B2_MENINO", "MENINO", 212.92, .15, False, "modelos", "large-v3 212,90/212,92"),
    ("R2B2_NASCEU2", "NASCEU", 216.50, .15, False, "grade+espectrograma", ""),
    ("R2B2_SALVADOR", "SALVADOR", 221.10, .15, False, "modelos+janelas", "large-v3 221,0/221,2; janela ≤221,3"),
    ("R2B2_BELEM", "BELÉM", 224.00, .20, True, "modelos", "large-v3 224,00/224,02"),
    ("P1_MARAVILHOSO", "MARAVILHOSO", 229.20, .30, True, "modelos", "1ª vez · large-v3 central 229,28, mono 228,28; small 229,28"),
    ("P1_CONSELHEIRO", "CONSELHEIRO", 230.70, .15, False, "modelos", "1ª vez · repetido em ~233,7 (a palavra fica na tela)"),
    ("P1_PRINCIPE", "PRÍNCIPE DA PAZ", 235.10, .20, False, "modelos", "1ª vez · repetido em ~237,7 (fica na tela)"),
    ("P1_EMANUEL", "EMANUEL", 241.70, .30, True, "modelos", "1ª vez · large-v3 241,56; small 242,4; repetido ~242,3"),
    ("P2_MARAVILHOSO", "MARAVILHOSO", 248.90, .20, False, "modelos", "2ª vez"),
    ("P2_CONSELHEIRO", "CONSELHEIRO", 253.45, .15, False, "modelos", "2ª vez"),
    ("P2_PRINCIPE", "PRÍNCIPE DA PAZ", 257.90, .15, False, "modelos", "2ª vez"),
    ("P2_EMANUEL", "EMANUEL", 262.40, .30, True, "modelos", "2ª vez · large-v3 262,36"),
    ("RF1_NASCEU", "NASCEU", 269.05, .30, True, "espectrograma+modelos", "queda da banda; small 269,34; janelas large-v3 não reconheceram"),
    ("RF1_MENINO", "MENINO", 275.50, .15, False, "modelos", ""),
    ("RF2_NASCEU", "NASCEU", 279.05, .15, False, "grade+janelas", "o 'Nasceu' extra do refrão final; janelas large-v3: reconhece até 279,06, some a partir de 279,21"),
    ("RF2_MENINO", "MENINO", 285.45, .15, False, "modelos", ""),
    ("RF3_NASCEU", "NASCEU", 289.00, .25, True, "grade+janelas", "janelas large-v3 ainda reconhecem com início em 288,9; grade 289,07; modelos 288,46-289,1"),
    ("RF3_SALVADOR", "SALVADOR", 293.60, .15, False, "modelos", ""),
    ("RF3_BELEM", "BELÉM", 296.50, .20, True, "modelos", ""),
    ("RF4_NASCEU", "NASCEU", 298.60, .40, True, "modelos+espectrograma", "MUITO INCERTO: modelos 297,6-298,0, grade 299,07, janelas não reconheceram"),
    ("RF4_MENINO", "MENINO", 305.35, .15, False, "modelos", ""),
    ("RF5_NASCEU", "NASCEU", 308.30, .40, True, "modelos+espectrograma", "MUITO INCERTO: large-v3 308,14, small 310,1, grade 309,07, janelas não reconheceram"),
    ("RF5_SALVADOR", "SALVADOR", 313.70, .15, False, "modelos", ""),
    ("RF5_BELEM", "BELÉM", 316.47, .20, True, "modelos", ""),
    ("F_JESUS", "JESUS", 326.60, .35, True, "modelos", "large-v3 326,50 (início do trecho); small 327,4"),
    ("F_FELIZNATAL", "FELIZ NATAL", 328.90, .20, False, "modelos", "large-v3 328,84/328,78; NATAL ~330,0"),
]
# palavras cantadas que NÃO entram na tela (registradas para a direção decidir)
FORA = [
    ("E1_SALVADOR_fim", "SALVADOR", 93.76, "fim da estrofe 1, antes do 1º refrão (como na v02)"),
    ("E2_ESPERANCA", "ESPERANÇA", 177.10, "estrofe 2 · candidata não usada (repetiria a da estrofe 1)"),
    ("E2_JESUS", "JESUS", 181.97, "estrofe 2 · candidata não usada (JESUS fica para o fechamento)"),
    ("P1_CONSELHEIRO_rep", "CONSELHEIRO", 233.70, "repetição na 1ª vez da ponte (a palavra já está na tela)"),
    ("P1_PRINCIPE_rep", "PRÍNCIPE DA PAZ", 237.68, "repetição na 1ª vez da ponte (a palavra já está na tela)"),
    ("P1_EMANUEL_rep", "EMANUEL", 242.30, "repetição (a palavra já está na tela)"),
]
SECOES = [
    ("entrada", "Entrada · último bebê do MM-06 → virar a página → céu", 0.0, 3.75),
    ("introducao", "Introdução instrumental calma", 3.75, 37.17),
    ("estrofe1", "Estrofe 1 (banda cheia em 37,17; voz a partir de ~61,0)", 37.17, 96.45),
    ("refrao1", "Refrão 1 (dobrado: blocos 96,45 e 116,45)", 96.45, 136.58),
    ("respiro", "\"Oh, oh\" · respiro", 136.58, 146.61),
    ("estrofe2", "Estrofe 2 (voz ~147,7)", 146.61, 186.45),
    ("refrao2", "Refrão 2 (dobrado: blocos 186,45 e 206,45)", 186.45, 226.58),
    ("ponte", "Ponte · títulos de Is 9:6 (1ª vez ~229–245; 2ª vez ~249–266)", 226.58, 266.60),
    ("refrao_final", "Refrão final · queda da banda (só voz e pouco instrumento)", 266.60, 276.60),
    ("retomada", "Refrão final · retomada da banda e clímax dourado", 276.60, 319.10),
    ("fechamento", "Fechamento (\"Jesus nasceu / Feliz Natal\"; a faixa se esvai a partir de ~322)", 319.10, 333.20),
    ("saida", "Saída · virar a página para a cozinha MM03-Q01 (Cena 4)", 333.20, 336.155),
]

def main():
    out = {
        "versao": "v02 · 27/11/2026 · PRÉVIA (ENSAIO) · tempos provisórios, conferir a ouvido",
        "faixa": "_isaac/audio/MM07_nasceu-em-belem_master.wav (áudio extraído de vídeo 640×360; NÃO é o master definitivo, P-02 aberta)",
        "duracao_s": 336.155, "fps": 30, "bpm_detectado": 95.7,
        "aviso": "Só palavras-chave, sem a letra. Estilo gravura e lista de palavras NÃO aprovados pela direção. Tempos = início da palavra na voz, tempo absoluto da faixa = tempo no MP4 da prévia (o MP4 começa em 0,000 da faixa).",
        "secoes": [{"id": a, "nome": b, "t0": c, "t1": d} for a, b, c, d in SECOES],
        "palavras": [{"id": a, "palavra": b, "t_inicio": c, "margem_s": d, "incerto": e, "fonte": f, "nota": g,
                      "tipo": "estrofe (proposta)" if a.startswith(("E1_", "E2_")) else ("ponte" if a.startswith("P") else ("fechamento" if a.startswith("F_") else "refrão"))}
                     for a, b, c, d, e, f, g in P],
        "cantadas_fora_da_tela": [{"id": a, "palavra": b, "t_aprox": c, "motivo": d} for a, b, c, d in FORA],
        "impact_frame": None,
    }
    p = ROOT / "_isaac/edicao/MM07_marcadores_v02.json"
    old = json.load(open(p, encoding="utf8")) if p.exists() else {}
    for k in ("cenas", "transicoes", "impact_frame"):                 # preenchidos pelo motor (--export)
        if k in old and old[k] is not None: out[k] = old[k]
    json.dump(out, open(p, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print("ok", p, len(P), "palavras")

if __name__ == "__main__":
    main()
