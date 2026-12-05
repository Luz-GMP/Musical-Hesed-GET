# Como renderizar as MM do Isaac em outro computador

Atualizado em 05/12/2026. Tudo aqui é **ENSAIO**: nada foi aprovado pela direção nem testado no LED.
Os comandos abaixo valem a partir da **raiz do repositório** (`Musical-Hesed-GET`), na branch `isaac/ensaios-2026-11-27-28`.

## 1. Preparar o computador (uma vez)

1. `git pull` na branch `isaac/ensaios-2026-11-27-28`.
2. **ffmpeg** no PATH (`ffmpeg -version` tem que responder).
3. **Python 3.10 ou mais novo** com:
   `pip install numpy opencv-python scipy pillow transformers torch`
   (`faster-whisper` e `librosa` só servem para analisar áudio, não para renderizar.)
4. **Internet na primeira execução**: o modelo de profundidade Depth Anything V2 (small) é baixado sozinho e fica em cache.
5. Memória: use **no máximo 3 processos** (`--workers 3`). Com 6 a memória estourou (PC de 16 GB).
6. No Windows, rode os `.sh` pelo Git Bash. Digite `python` (não `python3`) onde o comando disser `python`.

## 2. O que NÃO vem pelo Git (copie do Drive ou de pendrive)

O repositório é **público**: música comercial não vai para o Git (o `.gitignore` bloqueia `*.mp3` e `*.wav`).

| Arquivo | Pasta de destino | Para quê |
| --- | --- | --- |
| `Ha-Muito-Tempo-Atras_CDT.mp3` | `_isaac/audio/` | MM-04 |
| `Luz-do-Mundo_cortada-3m38s-fade.mp3` | `_isaac/audio/` | MM-11 |
| `MM07_nasceu-em-belem_master.wav` | `_isaac/audio/` | MM-07 **com áudio** (ver seção 4) |

Mantenha exatamente esses nomes. O áudio é um **corte local**, não o master de palco (P-02).
Vídeos (`*.mp4`) ficam fora do Git: saem em `_isaac/out/` e vão para o Drive.

## 3. Comandos por peça

### MM-04 · Há Muito Tempo Atrás (v02, atual)
```
python _isaac/scripts/mm04_musica_v02.py render _isaac/out/MM04_v02.mp4 --workers 3
```
- Já mixa o áudio. Dura cerca de 28 minutos com 3 processos.
- Retomável: se travar, rode o mesmo comando de novo. Os trechos prontos são pulados.
- **Sem o selo ENSAIO:** defina `MM04_SEM_SELO=1` antes do comando (`MM04_SEM_SELO=1 python ...`).
- Trecho só: `... render saida.mp4 36 48 --workers 3`. Quadros avulsos: `python _isaac/scripts/mm04_musica_v02.py still 36.3,178 guias`.
- Tempos, cartelas e enquadramentos ficam em `_isaac/edicao/MM04_v02_sincronia_dinamismo.json`. Corrija lá e renderize de novo.
- v01 (antiga): `bash _isaac/scripts/mm04_musica_v01.sh main saida.mp4`. Loop de 20 s: `bash _isaac/scripts/mm04_musica_v01.sh loop saida.mp4`.

### MM-11 · Luz do Mundo
```
bash _isaac/scripts/mm11_musica_v02.sh main _isaac/out/MM11_v02.mp4
bash _isaac/scripts/mm11_musica_v01.sh main _isaac/out/MM11_v01.mp4
```
- Um processo só, cerca de 50 minutos. Trecho: acrescente `t0 t1` ao final.
- A v02 tem a letra completa no refrão, que **contraria o briefing e não está aprovada**. A v01 usa só palavras-chave.
- `python _isaac/scripts/mm11_musica_v02.py estado` mostra quais camadas existem.
- Tempos: `_isaac/edicao/MM11_v02_letra_dinamismo.json` e `MM11_letra_refroes_tempos.json`.

### MM-07 · Nasceu em Belém
Passos extras, **nesta ordem**, na primeira vez:
```
python _isaac/scripts/mm06_mm04_v02.py mm06 lastframe _isaac/work/baby_last.png
mkdir -p _isaac/out/depth
python _isaac/scripts/mm07_depth_v02.py
python _isaac/scripts/mm07_musica_v02.py --prep
```
(O `--prep` só adianta o cache das camadas; não rodei esse passo nos testes, os quadros avulsos geraram o cache sozinhos.)

Depois, a prévia padrão (**960×540**, rápida):
```
python _isaac/scripts/mm07_musica_v02.py --out _isaac/out/MM07_v02_540p.mp4 --audio --workers 3
```
- Para **1080p**: acrescente `--q 1.0` (o padrão `--q 0.5` é 540p).
- Sem o WAV, o vídeo sai sem som (tire o `--audio`).
- `baby_last.png` é o último quadro do bebê do MM-06 (a MM-07 abre dele).

### MM-05, MM-09 e MM-10 (peças sob fala, com loop)
```
bash _isaac/scripts/render.sh mm05 "ENSAIO" _isaac/out/MM05.mp4
bash _isaac/scripts/render.sh mm05_loop "ENSAIO" _isaac/out/MM05_loop.mp4
```
Troque `mm05` por `mm09`, `mm09_loop`, `mm10` ou `mm10_loop`. O texto entre aspas é o selo do canto.

### MM-06 e MM-13
```
bash _isaac/scripts/mm06_mm04_v02.sh mm06 main _isaac/out/MM06.mp4
bash _isaac/scripts/mm06_mm04_v02.sh mm06 loop _isaac/out/MM06_loop.mp4
bash _isaac/scripts/mm13_mm04.sh mm13 main _isaac/out/MM13.mp4
```
Esses `.sh` gravam o selo "ENSAIO" fixo no canto.

## 4. O que foi conferido e o que não foi

Teste em 05/12/2026: exportei só os arquivos versionados para uma pasta limpa, copiei o áudio e gerei quadros avulsos.

| Peça | Resultado |
| --- | --- |
| MM-04 v02 | Quadros OK a partir da pasta limpa (só com o MP3). |
| MM-11 v01 e v02 | Quadros OK a partir da pasta limpa (só com o MP3). |
| MM-07 v02 | Quadros OK **depois** de gerar `baby_last.png` e os mapas de profundidade (passos acima). Sem eles, falha em `baby_last.png` e `MM07-P26_depth_raw.png`. O WAV não foi encontrado neste computador, então a MM-07 **com áudio não foi testada**. |
| MM-05, 06, 09, 10, 13 | **Não testadas** na pasta limpa. As imagens que leem estão no Git. |

Não testei um render completo em outro computador, só quadros avulsos na mesma máquina. Isso não valida o PC novo (instalação do Python, ffmpeg, memória).
Ninguém conferiu a sincronia de ouvido: os tempos vêm de transcrição automática (±0,2 a 0,3 s).

## 5. Se der erro

- `FileNotFoundError` com `.mp3` ou `.wav`: falta copiar o áudio (seção 2).
- `FileNotFoundError` com `baby_last.png` ou `depth_raw.png`: faltam os passos extras da MM-07.
- `ArrayMemoryError` (memória): reduza `--workers`.
- `ffmpeg` não encontrado: instale e confira o PATH.
- Acento quebrado no terminal do Windows: use `PYTHONIOENCODING=utf-8` antes do comando.
