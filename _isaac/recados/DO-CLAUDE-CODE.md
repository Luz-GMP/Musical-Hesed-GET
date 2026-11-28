# Andamento · escrito pelo Claude Code

## 26/11/2026 · Recados 01 e 02, primeira passada

### Feito
- **Kit instalado** na raiz do repo (`CLAUDE.local.md` e `_isaac/`), ambos em `.git/info/exclude`. `git status` não os lista.
- **Ambiente:** `numpy`, `opencv-python`, `scipy`, `pillow` instalados (faltava o `cv2`). ffmpeg 9.0.2 no PATH. Render de teste `mm10_loop` gerou `_isaac/out/teste.mp4`: H.264, 1920×1080, 30 fps, 20,0 s. Só conferi os metadados, não assisti ao vídeo.
- **Leitura:** `montage.py` e `render.sh` lidos por inteiro. `look.py` e `puppet.py` ainda não.

### ArtCraft nesta máquina (Recado 02, versão B)
Instalado em `C:\Users\Isaac\tools\artcraft\`, versão portátil (`portable.txt`), Rust puro, sem ffmpeg.

| App | Caminho | CLI |
| --- | --- | --- |
| FilmCraft (editor de vídeo, NLE) | `filmcraft\filmcraft.exe` | `filmcraft-cli.exe` |
| EffectCraft (motion graphics/VFX, compositor) | `effectcraft\effectcraft.exe` | `effectcraft-cli.exe` |

**Dá para usar por linha de comando, sem clicar na interface** (headless), e também por MCP (`mcp`) e pelo app aberto (`--bridge PORT`).

- **EffectCraft é o que serve para câmera.** Tem composições com camadas, keyframes (Bezier, hold, Easy Ease, graph editor), câmeras e luzes 3D, expressões JavaScript (`wiggle`, `loopOut` para loop sem emenda), Puppet pins, 306 efeitos, motion blur, e scripts `.jsx` no modelo de objetos do After Effects (`effectcraft-cli script FILE.jsx`). Render: `effectcraft-cli render --comp C --out f.mp4 --format h264 --fps 30`. `render-frame` gera um PNG de um instante, bom para conferir.
- **FilmCraft serve para montar e exportar:** `filmcraft-cli import`, `exec`, `run script.jsonl`, `export --format h264`, `render --seconds S --out f.png`. Tem dissolves, keyframes de escala/posição e grade de cor.
- **Não é gerador de vídeo por IA.** Não achei image-to-video nem geração. Então a versão B não muda rosto, pose nem corpo: é composição determinística. Isso evita o risco de alterar a composição aprovada (D-24) ou expor corpos.
- **Não vi mapa de profundidade automático** nos READMEs que li (li só o começo de cada um, não a documentação inteira). O parallax 2.5D teria de ser montado à mão: figura, fundo e primeiro plano em camadas separadas, com a câmera 3D.

### Ainda não verifiquei
- Se `effectcraft-cli render` exporta H.264 1920×1080 sem erro nesta máquina (não rodei nenhum render).
- Se há camada "image/footage" com recorte por máscara que dê para fazer por script sem a interface.
- Documentação completa dos dois (só li o início dos READMEs e o `--help`).

### Mapa de profundidade (Recado 02, passo 2)
**Não instalado.** `pip list` não mostra `torch`, `onnxruntime`, `transformers` nem `timm`. Depth Anything/MiDaS exigem PyTorch (centenas de MB a alguns GB) mais o download do modelo. Aguardando o Isaac autorizar a instalação.

### Pendente / precisa de decisão do Isaac
1. Autorizar instalar `torch` + modelo de profundidade (versão A com parallax 2.5D)?
2. As 6 imagens `MM05_Qxx_gravura.png` ainda não chegaram. Nenhum render final feito.
3. Versão A e versão B usarão o mesmo plano de câmera do Recado 02. Posso ajustar quando olhar as imagens reais.

## 26/11/2026 · Mapa de profundidade e teste de parallax (versão A)

- Instalado: `torch`/`torchvision` (CPU; a máquina tem RTX 2060 6 GB, não usada), `transformers`. Modelo: `depth-anything/Depth-Anything-V2-Small-hf`.
- Scripts novos em `_isaac/scripts/`: `depth.py` (imagem → mapa de profundidade, branco = perto), `parallax.py` (parallax 2.5D com `remap`, push-in e bordas por espelhamento), `parallax_test.py` (teste 960×540, 4 s).
- Mapas gerados: `_isaac/out/depth/MM05_Q02_depth.png` e `..._Q03_depth.png`. No Q02 o mapa separa bem pedras (perto), árvore, casal, e lago/colinas (longe). Comparativo em `out/depth/cmp_Q02.png`.
- Teste: `_isaac/out/teste_parallax_Q02.mp4` (travelling lateral, 4 s, baixa resolução). Conferi o primeiro e o último quadro: árvore, casal e fundo se deslocam em velocidades diferentes, sem rasgos visíveis nas bordas das figuras com o movimento pequeno usado. Não avaliei o movimento em tempo real, só dois quadros.
- Limite: os recortes atuais têm ~508×310 px. Em 1080p ficam moles. Os `MM05_Qxx_gravura.png` precisam chegar em resolução maior (idealmente ≥1920×1080).
- Provisório: os parâmetros de intensidade do parallax em `render()` (fatores 0.12, 8, 0.4) são empíricos; ajustar olhando as imagens finais.

## 26/11/2026 · MM-05 versão A, primeira montagem (PARCIAL, 5 de 6 quadros)

**Arquivos** (`_isaac/out/`), 1920×1080, 30 fps, H.264, sem áudio, selo ENSAIO:
- `HESED_C03_MM-05_queda_A-codigo_parcial-5q_v01.mp4`: 24,0 s (720 quadros)
- `HESED_C03_MM-05_queda_A-codigo_loop_parcial-5q_v01.mp4`: 20,0 s (600 quadros), loop do Q06

**Imagens usadas** (recebidas em Downloads, copiadas para `_isaac/bases/`): Q01, Q02, Q03, Q06 identificadas pelo conteúdo. `MM05_Q04ou05_gravura.png` ("Silhuetas Desfocadas ao Entardecer") entrou **provisoriamente como Q04**; o Q05 não chegou. Resolução ~1670×941.

**Plano de câmera aplicado** (scripts: `mm05_a.py`, `mm05_a.sh`, `parallax.py`, `depth.py`): cozinha realista (3,5 s) → virada de página da esquerda p/ direita com borda de tinta → Q01 push-in + arco lateral → Q02 travelling lateral → Q03 aproximação no rosto/fruto, micro-tremida e 1 impact frame (2 quadros em negativo, ~12,9 s) → Q04 recuo + tilt para cima → Q06 push-in com deriva leve. Parallax por mapa de profundidade (Depth Anything V2 small). Grão e riscos novos a cada quadro, inclusive no loop.

**Emendas** (diferença média, imagem suavizada, 0 a 255; limite ~1,5): fim da peça → início do loop = 1,20; fim do loop → início do loop = 0,99; referência entre quadros vizinhos = 0,59. Dentro do limite. Medido por números, não revi a emenda a olho em movimento.

**Conferido a olho** (só em prévia 960 px, quadros avulsos): entrada da cozinha, virada de página, Q01, Q02, mordida com negativo, Q04, Q06. Não assisti ao 1080p em movimento.

**Problemas encontrados e corrigidos no caminho:** Q06 saiu como cópia do Q01 por filtro de nome errado (recopiado); virada de página em manchas feias (trocada por varredura); erro de encoding no script. Um render em segundo plano rodou duplicado e brigou pelo mesmo arquivo; o arquivo final foi validado depois (24,0 s, abre normalmente).

**Provisório / decisão do Isaac:**
1. Falta o quadro Q04 ou Q05 (a peça pula da silhueta para o pânico).
2. Q06 mostra peito e ombros nus de ambos (cortados na cintura). Aviso conforme o Recado 02; não alterei no código.
3. Estilo gravura ainda sem aprovação da direção (precisa de registro em `docs/decisoes.md`). Tudo é prévia.
4. Impact frame em negativo sai azul vivo; trocar por clarão creme se preferir.
5. Duração 24 s vs. fala estimada de 35 a 45 s: o loop cobre o resto.
6. Versão B (ArtCraft): investigado, nenhum render feito ainda.

## 26/11/2026 · MM-05: prompt do Q05, versão B (EffectCraft) e movimento de olhos/corpo

**Q05 que faltava**
- Prompt para o ChatGPT: `_isaac/recados/PROMPT-GPT-MM05-Q05.md` (anexa Q06, Q03 e o Q04ou05; plano médio, rostos legíveis, se olham, luz quase apagada, corpo oculto na sombra, sem nudez).
- O Isaac gerou a imagem e ela está em `_isaac/bases/MM05_Q05_gravura.png` (1672×941). Conferido a olho: rostos reconhecíveis em relação ao Q06, se olham com expressão de percepção, mãos cobrindo o peito, corpo na sombra, céu entre o Q04 (laranja) e o Q06 (vinho). **Aprovação artística pendente.** O `MM05_Q04ou05_gravura.png` passa a ser só o Q04.

**Versão B no EffectCraft (6 quadros)**
- Projeto: `_isaac/artcraft_b/MM05_B_6q.ecproj`; gerado por `_isaac/artcraft_b/build_mm05_b.jsx` (`effectcraft-cli script build_mm05_b.jsx`). Composição determinística (sem IA generativa), 1920×1080, 30 fps, H.264, sem áudio, selo ENSAIO.
- Estrutura: fundo + 2 figuras recortadas por quadro (homem/mulher) + pálpebras. Câmera por keyframes amostrados (zoom/deriva), fusões de 2 s, cozinha → gravura com Linear Wipe da esquerda para a direita, impact frame invertido na mordida (Q03, ~12,9 s) com tremida, grão (Fractal Noise overlay, evolução por expressão).
- **Movimento das figuras:** respiração (escala vertical ±0,6 a 1,5%), balanço do corpo (±0,3° a 1°, em torno dos pés), tremor leve no Q06 (desespero), tranco do homem na mordida (Q03).
- **Piscadas:** pálpebras (remendo de pele do próprio quadro, com linha de cílios) animadas em escala vertical, 0,24 s por piscada: Q05 (um olho de perfil em cada rosto) e Q06 (quatro olhos). Piscada conferida em quadro fechado do homem (Q06) e da mulher (Q06). Q01 a Q04 não piscam (rostos pequenos ou desfocados).
- Recortes por limiar/profundidade (Q01 a Q04, Q06) e polígono à mão (Q05); em `_isaac/artcraft_b/a/` (locais).
- Arquivos em `_isaac/out/`: `HESED_C03_MM-05_queda_B-artcraft_6q_v01.mp4` (28 s) e `HESED_C03_MM-05_queda_B-artcraft_loop_6q_v01.mp4` (20 s, loop do Q06 com ciclos que dividem 20 s).

**Provisório / decisão do Isaac**
1. Não assisti aos vídeos em movimento; conferi só quadros avulsos (frames em 2,5 / 3 / 6,5 / 12 / 12,9 / 17,9 a 24 s e piscadas).
2. Nas fusões Q05→Q06 e Q01→Q02 há sobreposição de figuras por ~2 s (efeito normal de fusão).
3. Q06 mostra peito e ombros nus, cortados na cintura (igual à versão A). Q05 mostra ombros/peito superior com mãos cobrindo; confirmar com a direção.
4. Estilo gravura e a linguagem nova ainda sem aprovação da direção (registrar em `docs/decisoes.md`). Tudo é prévia.
5. A versão A (código) ainda está com 5 quadros; não recebeu piscadas nem o Q05.

**Renders conferidos (versão B, 6 quadros):** `_isaac/out/HESED_C03_MM-05_queda_B-artcraft_6q_v01.mp4` = 28,0 s (840 quadros, 1920×1080, 30 fps, 51,6 MB); `..._loop_6q_v01.mp4` = 20,0 s (600 quadros, 37,4 MB). Emenda do loop: medida no vídeo com grão = 2,57 (vizinhos = 0,89); sem o grão (composição `MM05_B_loop_corpo`) fim→início = 1,66 contra 1,56 de um passo normal, então o movimento fecha sem salto e o excesso vem do grão/compressão. Não revi a emenda a olho em movimento. Não assisti aos MP4 inteiros.

## 26/11/2026 · Cozinha viva, MM-05 versão A (6q), MM-09 e MM-10 (ensaio por filtro)

Scripts novos em `_isaac/scripts/`: `fx.py` (piscada, poeira/estrelas, pulso de luz), `gen.py` + `gen.sh` (MM-09, MM-10, cozinha: gravura por `look.engrave` + parallax por profundidade + efeitos + grão), `mm05_a.py` atualizado (Q05 + piscadas). Profundidades em `_isaac/work/depth/`.

Arquivos em `_isaac/out/` (1920×1080, 30 fps, H.264, sem áudio, selo ENSAIO):
- `HESED_C03-05_cozinha-viva_loop_v01.mp4` · 30,0 s · **realista**, metade esquerda preta mantida (D-55); lâmpada oscila, janela brilha, poeira quente. Emenda 0,30 (vizinho 0,04).
- `HESED_C03_MM-05_queda_A-codigo_6q_v02.mp4` · 27,5 s e `..._loop_6q_v02.mp4` · 20,0 s · versão A com Q05 e piscadas (Q05 e Q06). Emenda do loop 0,99 (vizinho 0,71). Piscada conferida em quadro.
- `HESED_C05_MM-10_universo_gravura-codigo_v01.mp4` · 38,5 s e `..._loop_v01.mp4` · 20,0 s (emenda 1,00 / 0,77).
- `HESED_C05_MM-09_profetas_gravura-codigo_v01.mp4` · 54,0 s e `..._loop_v01.mp4` · 20,0 s (emenda 0,97 / 0,62). Piscadas nos Q03 e Q04 (rostos pequenos no Q03).

**Atenção:** MM-09 e MM-10 estão em duotone por filtro sobre as fotos aprovadas (azul-noturno + creme), **não** na gravura colorida do MM-05 (que veio de imagens geradas no GPT). Servem para ensaiar movimento e tempo. Problemas vistos: faixas desfocadas em cima e embaixo nas panorâmicas do MM-09 (recortes 813×319 da prancha); virada de página cozinha→MM-09 com borda de tinta irregular. Para o visual final, as imagens em gravura precisam ser geradas: prompts em `PROMPTS-GPT-MM09-MM10.md` e `PROMPT-CODEX-GRAVURA-MM09-MM10.md`. Quando chegarem, trocar a fonte em `gen.py` (IMG, look=False), refazer olhos em EYES e renderizar de novo.
Não assisti aos MP4; conferi quadros avulsos. MM-10 ficou com 38,5 s (estimativa de fala 35 a 50 s); MM-09 com 54 s (estimativa 55 s a 1min10). Sem áudio, sem tempos medidos.

## 26/11/2026 · MM-09 e MM-10 com as gravuras do Codex (v02)

O Codex gerou as 15 imagens em `storyboards/_gravura-ensaio/` (MM-09 Q01 a Q04; MM-10 Q01 a Q08, Q10 a Q12; 1672×941; `MANIFESTO.md` lá; **não commitadas**, aprovação pendente). Conferi a folha de contato: composição preservada, estilo coerente com o MM-05, rostos do MM-09 com olhos abertos. Ressalva do Codex: MM10-Q12 manteve o disco solar com quatro raios (a nota pedia estrela); fica com o Isaac decidir.
Troquei o filtro por essas imagens em `gen.py` (IMG, look desligado), marquei os olhos do MM-09 Q03/Q04 de novo e incluí o MM10-Q04 na sequência.

Arquivos em `_isaac/out/` (1920×1080, 30 fps, sem áudio, ENSAIO):
- `HESED_C05_MM-10_universo_gravura-ia_v02.mp4` · 42,0 s (1260 q) e `..._loop_v02.mp4` · 20,0 s (emenda 1,19; vizinho 0,87).
- `HESED_C05_MM-09_profetas_gravura-ia_v02.mp4` · 54,0 s (1620 q) e `..._loop_v02.mp4` · 20,0 s (emenda 1,17; vizinho 0,83).
- Piscadas do MM-09 Q04 conferidas em quadro (~42,5 s); Q03 são pequenas. Não assisti aos vídeos inteiros.
Pendências: virada de página cozinha→MM-09 ainda com borda de tinta em manchas (pode trocar por varredura limpa como na versão B); MM-10 fica 42 s (fala estimada 35 a 50 s); MM-09 54 s (estimativa 55 s a 1min10).
Os v01 por filtro (`..._gravura-codigo_v01`) ficam obsoletos.

## 27/11/2026 · MM-07: Recado 03 salvo e áudio analisado (motor ainda não iniciado)

- Recado 03 gravado no topo de `PARA-CLAUDE-CODE.md` (versão resumida; tabela de seções fica na mensagem do chat).
- Áudio extraído do MP4 de Marcus Salles (Downloads\Video, 640×360, 5:36) para `_isaac/audio/MM07_nasceu-em-belem_master.wav` (44,1 kHz estéreo). É o áudio de um vídeo, não o master definitivo (P-02).
- `librosa` instalado. Script `_isaac/scripts/mm07_analise.py` gera `_isaac/edicao/MM07_analise-bruta.json`: 336,2 s, ~95,7 bpm detectado, 524 batidas, 491 ataques. **Detecção automática, não conferida a ouvido.**
- Curva de energia: introdução calma 0:00–0:32; queda em ~0:32 e entrada cheia em ~0:36; queda em ~4:28–4:36 seguida de retomada; final esvaindo a partir de ~5:24. A energia sozinha não separa estrofe de refrão; as seções precisam ser marcadas ouvindo.
- **Não feito:** `mm07.py`, roteiro de edição, renders. Faltam as camadas do Codex (`storyboards/MM-07/camadas-gravura-v01/` não existe) e as seções conferidas.

## 27/11/2026 · MM-07: motor `mm07.py` funcionando; teste de 30 s (1:35–2:05) para o Isaac conferir

- Camadas do Codex completas em `storyboards/MM-07/camadas-gravura-v01/` (10 camadas + REF_composto; não commitadas). **Atenção ao encaixe:** as camadas não se sobrepõem 1:1 à REF. L4b (galhos + capim) é uma faixa só; no motor foi cortada em duas (galho no topo, capim embaixo) e reposicionada como na REF. Posições de L2–L4 e da estrela (2750, 320 no mundo 3840×2160) foram ajustadas a olho.
- `_isaac/scripts/mm07.py`: compositor 2.5D com paralaxe por camada, câmera por spline (Catmull-Rom) + respiração, punch/tremida com mola, motion blur por subquadros adaptativos, estrela procedural (pulso + raios girando), balanço de galhos/capim, 6 entradas de tipografia (slam, escalonada, tracking, tinta, corte, desfoque), aberração cromática no acerto, impact frame em negativo, grão/riscos, selo ENSAIO, virada de página bebê→céu e céu→cozinha.
- Marcadores PROVISÓRIOS em `_isaac/edicao/MM07_marcadores.json`, gerados por `mm07_palavras.py` (faster-whisper, só para tempo das palavras-chave) + onsets do librosa. 26 acertos de NASCEU, 6 BELÉM, 8 títulos da ponte (4 deles estimados pelo passo de 4,3 s), FELIZ NATAL em ~329,4. **Seções e tempos não foram conferidos a ouvido.**
- Bebê de entrada: último quadro de `FlashBack/Comp/previa 01.mp4` (`_isaac/work/baby_last.png`); não verifiquei se é o quadro certo.
- Teste: `_isaac/out/mm07_teste_95-125_q05.mp4` (30 s, 480p, com áudio, ~22 MB). Só quadros avulsos conferidos; não assisti em movimento.
- Desempenho: 0,33–0,45 s/quadro em 960×540. Render em paralelo (8 processos); primeira tentativa só ganhou ~2×, corrigido com `cv2.setNumThreads(1)` (ainda não medido). Peça inteira em 1080p ainda não renderizada.
- Pendências: conferir sincronia e seções; decidir estilo (gravura não aprovada); ausência de roteiro de edição em .md, contact sheet e versões com/sem áudio da peça inteira.

---

## 27/11/2026 · MM-07 · prévia de cena v02 (primeiro refrão) · refeita a partir do feedback do Isaac

**Arquivo:** `_isaac/out/mm07_cena_previa_v02.mp4` (21,5 s, 960×540, 30 fps, H.264 + AAC só para revisão, selo ENSAIO). A v01 foi mantida.
**Recorte:** 94,9 s a 116,4 s da faixa. Começa 1,6 s antes do primeiro "Nasceu!" (para a câmera já estar em movimento) e termina no início do "Nasceu" da repetição (116,45 s), logo depois de "Belém" (sustentada até ~115,3 s).
**Scripts:** `_isaac/scripts/mm07_cena_v02.py` (novo; v01 intacto). Usa os auxiliares de `mm07.py`. Opções: `--prep` (camadas), `--diag` (velocidade, cobertura, subquadros por quadro), `--stills`, render com `--workers 8` (~5 min).
**Dados:** `_isaac/edicao/MM07_cena_v02_palavras.json` (só as palavras-chave e os tempos, sem a letra). Mapas de profundidade em `_isaac/out/depth/MM07-P0x_depth_raw.png`, camadas em cache em `_isaac/out/cache_v02/`.

### Palavras na tela (só as cantadas, uma por vez, no tempo da voz)
| Palavra | início na voz (s) | incerteza |
| --- | --- | --- |
| NASCEU | 96,50 | ±0,10 |
| MENINO | 102,90 | ±0,15 |
| NASCEU | 106,55 | ±0,10 |
| SALVADOR | 111,10 | ±0,15 |
| BELÉM | 114,05 | ±0,20 (**incerto**) |

Método: faster-whisper (small e large-v3) no trecho e no canal central extraído (L/R em fase); depois, janelas recortadas: a palavra deixa de ser reconhecida quando a janela começa depois do início dela. Isso fixou os dois NASCEU entre 96,4–96,6 e 106,5–106,7. O espectrograma do canal central confirma o ataque. Para BELÉM, as janelas curtas não funcionaram, então vale o consenso dos dois modelos (114,00 / 114,12). No vídeo, a primeira letra aparece 0,05 a 0,07 s depois do início medido em todas as cinco palavras (medido no MP4). O "nasceu" de "o menino nasceu" e o de "nasceu em Belém" não ganham palavra própria, para manter uma palavra por vez. "Salvador" no fim da estrofe (~93,7 s) também não aparece, porque é anterior ao refrão.

### Ordem das cenas e transições (cada troca cai num ponto da voz)
P03 caminho (dolly pela estrada, sobe até a estrela) → **zoom pela estrela no 1º NASCEU (96,5)** → P01 estrela em detalhe (o avanço desacelera, depois a câmera inclina para baixo) → **tinta dourada subindo junto com o movimento em "Ninguém" (99,1–99,95)** → P02 galhos/oliveira (continua descendo até os montes e acelera para a direita) → **chicote horizontal (102,55), assentando em MENINO** → P04 Belém de perto (grua subindo com paralaxe dos muros, fecha na estrela com giro) → **zoom pela estrela com giro no 2º NASCEU (106,55)** → P06 roda dourada (avanço desacelera, o giro assenta, depois inclina para baixo) → **chicote vertical (110,6) em "Nosso"** → P05 vista alta (deriva lateral em direção à cidade; SALVADOR e BELÉM).

### O que mudou na fluidez
- **Câmera 2.5D de verdade:** cada placa foi dividida em 3 a 5 camadas pela profundidade (Depth Anything V2 nas paisagens; heurística de nuvens nos céus P01/P06, onde o modelo errava). O fundo atrás do que está perto foi reconstruído e cada camada é reprojetada pixel a pixel numa câmera com rotação, zoom e translação. Dolly, grua e deriva lateral geram paralaxe; a arte não é esticada.
- **Obturador de 180°** por subquadros, de 1 a 40 por quadro conforme o deslocamento em px. Vale para câmera, máscara de tinta e texto.
- **Curvas Hermite** com velocidade definida nas pontas. Nas trocas, a direção e a velocidade continuam de uma cena para a outra: zoom com a mesma taxa, inclinação para baixo com a mesma velocidade em px/s, chicote com a mesma velocidade. No match pela estrela, ela fica na mesma posição da tela (diferença medida de até 5 px).
- **Trocas escondidas:** dissolução curta (~0,15 s) no pico do brilho e do desfoque radial da estrela ou no pico do desfoque do chicote. A tinta é uma máscara orgânica com filete de ouro e sombra de tinta, sem clarão bege. Sem tremida, sem punch, sem aberração cromática. Os acertos (NASCEU) respondem com pulso e brilho da estrela.
- **Texto:** letras entram com curva contínua (ease-out cúbico + opacidade suave, escalonadas em 0,04 s, sem embaralhar). Escala e deriva lentas o tempo todo; a palavra acompanha a câmera a 35% (paralaxe leve). A saída é suave. Tamanho entre 12% e 17% da altura, abaixo da estrela.

### Como conferi
- Folhas de contato com todos os quadros de cada transição e de cada entrada de palavra, inspecionadas visualmente. Achei e corrigi um borrão fantasma de árvore (máscara de reconstrução das camadas), a borda da tinta que estava bege e quadriculada e uma composição de P02 só com céu.
- Fluxo ótico (Farneback) e diferença média entre todos os quadros vizinhos: **nenhum salto** detectado na versão final (na anterior houve 1 falso positivo na tinta). A curva de velocidade não zera nem reinicia nas trocas.
- `--diag`: cobertura da placa 0% fora das janelas de troca. No início do chicote horizontal, por ~2 quadros, a borda esquerda da P04 amostra fora da placa (espelhamento), com peso baixo e dentro do desfoque.
- ffprobe: 21,5 s, 960×540, 30 fps, vídeo + áudio.

### Pendências e incertezas
- **Ouvir a faixa:** não ouvi o áudio. Os tempos vêm de análise automática e conferência por janelas. BELÉM é o mais incerto (±0,2 s).
- MENINO fica um pouco menos legível onde passa sobre a copa clara da oliveira (P04). Se incomodar, dá para mudar a posição.
- Os quadros de pico dos chicotes (~3 quadros) ficam bem borrados. Isso é intencional para esconder a troca, mas é escolha de gosto.
- **A direção ainda não aprovou** o estilo gravura nem a lista de palavras-chave (NASCEU, MENINO, SALVADOR, BELÉM). Tudo segue como ENSAIO. Os tempos valem só para esta prévia, não para os marcadores oficiais.

---

## 27/11/2026 · MM-07 · prévia da MÚSICA INTEIRA v01 (ENSAIO) · Nasceu em Belém

**Arquivos (todos locais, fora do Git):**
- `_isaac/out/HESED_C03_MM-07_nasceu-em-belem_ENSAIO_v01_540p-com-audio.mp4` · 336,13 s, 960×540, 30 fps, H.264 + AAC (só revisão), 390 MB.
- `_isaac/out/HESED_C03_MM-07_nasceu-em-belem_ENSAIO_v01_540p.mp4` · mesma imagem, sem áudio (D-54).
- `_isaac/out/MM07_contact-sheet_v01.png` · um quadro por seção.
- `_isaac/edicao/MM07_marcadores_v02.json` · fonte da verdade: seções, 45 palavras (início, margem, incerto, fonte), cenas, transições. Sem letra.
- `_isaac/edicao/MM07_roteiro-de-edicao.md` · ficha, tabela de marcadores no formato do guia de timecodes, palavras, roteiro por cena (61 cenas), 60 transições, verificação, comandos.
- Scripts novos: `mm07_musica_v01.py` (motor; importa o da v02 sem alterá-lo), `mm07_plano.py` (câmeras), `mm07_marcadores_v02.py`, `mm07_roteiro.py`, `mm07_transcricao.py`, `mm07_medir.py`, `mm07_folha.py`, `mm07_verifica.py`. Profundidade nova de P07/P08 em `_isaac/out/depth/`. v01/v02 da cena intocadas.

**Seções (s):** entrada 0–3,75 (bebê → página → céu) · introdução até 37,17 (entrada cheia da banda) · estrofe 1 37,17–96,45 (voz ~61) · refrão 1 96,45–136,58 (bloco 1 = câmeras da v02) · respiro "Oh, oh" –146,61 · estrofe 2 –186,45 · refrão 2 –226,58 · ponte –266,6 · refrão final: queda 266,6–276,6, retomada/clímax –319,1 · fechamento –333,2 · saída (página → cozinha) –336,155.

**Palavras na tela (início na voz, s; * = incerto):** ESPERANÇA 87,95 (estrofe, proposta) · NASCEU 96,50 · MENINO 102,90 · NASCEU 106,55 · SALVADOR 111,10 · BELÉM 114,05* · NASCEU 116,50 · MENINO 122,95 · NASCEU 126,50 · SALVADOR 131,00 · BELÉM 134,00* · MANJEDOURA 166,75* (estrofe, proposta) · MESSIAS 184,05 (estrofe, proposta) · NASCEU 186,52 · MENINO 192,95 · NASCEU 196,52 · SALVADOR 201,15 · BELÉM 203,90* · NASCEU 206,52 · MENINO 212,92 · NASCEU 216,50 · SALVADOR 221,10 · BELÉM 224,00* · MARAVILHOSO 229,20* · CONSELHEIRO 230,70 · PRÍNCIPE DA PAZ 235,10 · EMANUEL 241,70* · MARAVILHOSO 248,90 · CONSELHEIRO 253,45 · PRÍNCIPE DA PAZ 257,90 · EMANUEL 262,40* · NASCEU 269,05* · MENINO 275,50 · NASCEU 279,05 · MENINO 285,45 · NASCEU 289,00* · SALVADOR 293,60 · BELÉM 296,50* · NASCEU 298,60* (muito incerto) · MENINO 305,35 · NASCEU 308,30* (muito incerto) · SALVADOR 313,70 · BELÉM 316,47* · JESUS 326,60* · FELIZ NATAL 328,90.
Método: faster-whisper large-v3 e small na faixa inteira (mono e canal central), janelas cortadas com large-v3 (confirmaram 96,50/106,55 da v02 e 279,05), grade de batidas (16 tempos = 10,03 s) e espectrograma do canal central. Os NASCEU dos refrões 1 e 2 caem no tempo forte; no refrão final o cantor parece fugir da grade e as janelas não reconheceram 269/298/308.

**Edição:** introdução 3 cenas longas; estrofes 1 cena a cada ~5–10 s nos tempos fortes; refrões trocam a cada acerto por estrela/giro/chicote; ponte = avanço contínuo atravessando a estrela a cada título; refrão final dourado; fechamento no horizonte P08 recuando; FELIZ NATAL sai antes da página. Impact frame no EMANUEL: **omitido**. Placas reusadas sempre com ângulo/movimento diferentes, nunca em seguida.

**Verificado (e como):** ffprobe; quadro 0 = bebê; último = cozinha parada; diferença + fluxo ótico em todos os quadros (só picos nas trocas planejadas); emendas dos 119 trechos (≤1,2/255); fronteiras de seção a 10 fps; cobertura da placa por diagnóstico; 45 palavras conferidas no MP4 em 5 instantes cada. Defeito achado e corrigido: zooms pela estrela que entram no P08 (206,5 · 257,9 · 279,05) trocavam cor e tamanho da estrela em ~3 quadros → fusão alongada, 5 trechos re-renderizados, reconferido. Render: 56 min (8 processos) + 6 min do reparo. Segmentos temporários apagados.

**Não verificado / depende de ouvir:** ninguém assistiu ao vídeo em movimento nem ouviu a faixa nesta sessão; sincronia só por tempos de máquina. Conferir a ouvido principalmente os NASCEU do refrão final, os BELÉM, MANJEDOURA, MARAVILHOSO (1ª vez), EMANUEL e JESUS. Pontos de gosto: o refrão final fica bem sépia/dourado (risco de "bege"); a introdução (13–25 s) mostra muito céu vazio antes de revelar as colinas; a estrela muda de tamanho nos zooms pela estrela (mesma linguagem da v02).

**Depende da direção / do Isaac:** estilo gravura; lista de palavras; quais palavras de estrofe ficam (ESPERANÇA, MANJEDOURA, MESSIAS); se a faixa de palco é a gravação inteira ou um recorte de ~5 min (a ficha fala em recorte; se for, refazer tempos no master); master definitivo (P-02); teste no LED.

**Render 1080p (só depois da aprovação, sem áudio):**
```
python _isaac/scripts/mm07_musica_v01.py --prep --q 1.0
python _isaac/scripts/mm07_musica_v01.py --q 1.0 --workers 4 --out _isaac/out/HESED_C03_MM-07_nasceu-em-belem_ENSAIO_v01_1080p.mp4
```

---

## 27/11/2026 · MM-07 · prévia da MÚSICA INTEIRA v02 (ENSAIO) · Nasceu em Belém

**Arquivos (todos locais, fora do Git; nada foi commitado):**
- `_isaac/out/HESED_C03_MM-07_nasceu-em-belem_ENSAIO_v02_540p-com-audio.mp4` · 336,13 s, 960×540, 30 fps, 10084 quadros, H.264 + AAC (só revisão), ~401 MB.
- `_isaac/out/HESED_C03_MM-07_nasceu-em-belem_ENSAIO_v02_540p.mp4` · mesma imagem, sem áudio (D-54).
- `_isaac/out/MM07_contact-sheet_v02.png` · um quadro no meio de cada plano (61).
- `_isaac/edicao/MM07_letra_refroes_tempos.json` · letra dos refrões palavra por palavra (início, fim estimado, margem, incerto, fonte). **Só local.**
- `_isaac/edicao/MM07_marcadores_v03.json` · seções, palavras-chave, letra dos refrões, acertos, cenas e transições (fonte da verdade da v02).
- `_isaac/edicao/MM07_roteiro-de-edicao_v02.md` · ficha, decisão pendente, seções, roteiro por plano (placa/câmera/entrada/zoom), transições, palavras, tabela de marcadores no formato do guia de timecodes, incertezas, comandos (incl. 1080p, não executado).
- Scripts novos: `mm07_musica_v02.py` (motor; importa a v01 sem alterá-la), `mm07_plano_v02.py`, `mm07_alinha_v02.py` + `mm07_alinha2_v02.py` (alinhamento CTC), `mm07_letra_v02.py`, `mm07_depth_v02.py`, `mm07_roteiro_v02.py`, `mm07_verifica_v02.py`, `mm07_sheet_v02.py`. Profundidade de P09–P26 em `_isaac/out/depth/`, camadas em `_isaac/out/cache_v02/`, zoom mínimo por plano em `_isaac/work/v02m/fit.json`. v01, `mm07_cena_v02.py` e `mm07_musica_v01.py` intocados.

**Fundos por trecho (placas novas na maioria; antigas só nos acertos, com outro ângulo):**
introdução P09 (tilt) → P10 (deriva) → P01 (zoom na entrada da banda) · estrofe 1 P11 (estrada, 2 planos) → P13 → P12 → P14 → P07 → P10 (ESPERANÇA, outro ângulo) · refrão 1 P15 (dolly pelo arco) → P01 → P16 → P06 → P04 | P02 → P15 → P05 → P16 · respiro P17 · estrofe 2 P18 → P19 → P20 (MANJEDOURA) → P21 (tilt até o feixe; P18–P21 continuam vazias) · refrão 2 P22 → P20 → P06 → P15 | P02 → P22 → P01 → P21 · ponte P23 → P06 → P23 (coluna da direita) → P05 → P02 → P23 → P01 (EMANUEL) · refrão final P25 (queda) → P24 (retomada) → P08 → P23 → P06 → P25 | P05 → P24 → P01 → P23 · fechamento P26 → página → cozinha. Nenhuma placa repete em seguida.

**Letra dos refrões (decisão do Isaac, PENDENTE da direção):** todas as palavras dos 3 refrões (inclusive repetições e o "Nasceu" extra do final), cada uma no tempo medido, com animação própria (desliza, tracking, corte, foco, letras, tinta, slam; vizinhas diferentes), composição por linha (NASCEU grande; MENINO/SALVADOR/BELÉM grandes; funcionais menores e inclinadas), saída em cascata no fim da linha. Composição deslocada automaticamente para ficar no quadro e longe do núcleo da estrela. Estrofes/ponte/fechamento: só palavras-chave, como na v01.

**Tempos:** alinhamento forçado CTC (wav2vec2 XLSR-53 português, Viterbi próprio; torchaudio não instala com o torch 2.15) no canal central, janela por linha em volta do NASCEU; 2ª passada com janelas divididas nos blocos fracos. O CTC marca ~0,15–0,28 s depois das janelas do whisper da v01 → usado CTC − 0,15 s. Os 4 blocos dos refrões 1 e 2 dão o mesmo desenho rítmico (ex.: "Ninguém" NASCEU + 4,05 s; "Nosso" + 4,39 s; "Belém" + 7,70 s). NASCEU: 96,50 · 106,55 · 116,50 · 126,50* · 186,52 · 196,52 · 206,52 · 216,50* · 269,10 · 279,05 · 289,02 · 299,05* · 309,05*. Mudança em relação à v01: "Ninguém" cai em ~100,4 (não 99,1), e RF4/RF5 passaram de 298,6/308,3 para 299,05/309,05 (deduzidos de MENINO/SALVADOR medidos). **Incertos** (marcados no JSON): NASCEU 126,50, 216,50, 299,05, 309,05; "Ninguém" de R2B1/R2B2/RF1/RF2/RF4; "Nosso" de RF3/RF5; O/EM curtos; vários BELÉM; "pôde impedir" do RF4 (o cantor parece atrasar; duas passadas concordam).

**Verificado (e como):** ffprobe (336,13 s, 960×540, 30/1, 10084 quadros, áudio AAC; versão sem áudio só vídeo). Diferença + fluxo ótico (Farneback) em TODOS os quadros: 46 picos, todos a < 0,5 s de trocas planejadas, **nenhum fora de troca** (isso cobre as 118 emendas entre trechos e as fronteiras de seção). Cobertura da placa (`--diag`, a cada 0,5 s + ajuste automático de zoom por plano): sobra fora da placa só nos picos de chicote/zoom pela estrela (máx. 10% por ~2 quadros em 46,5 s; 2–4% em 110,5/186,5/206,5), dentro do desfoque. Primeiro quadro = bebê; último = cozinha. Letra: teste de 42 s do refrão 1 inspecionado a 10 fps nas entradas de palavras e trocas; uma foto de cada linha dos 13 trechos de refrão; no arquivo final, quadros a 0,2–0,3 s nas entradas mais incertas (R2B2 "Ninguém/Pôde", RF4 linha inteira, RF5 "Nosso…Belém"): palavras entram nos tempos do JSON, legíveis, dentro do quadro, sem cobrir o núcleo da estrela. Folha de contato com os 61 planos conferida. Render: 61 min (8 processos), teste 7,5 min.

**Não verificado / pontos de gosto:** ninguém assistiu em movimento nem ouviu a faixa; sincronia só por máquina. Em algumas placas (P01, P15, P24) o raio vertical longo da estrela passa atrás de palavras (o núcleo fica livre). Sobre as nuvens claras do P24 (~305 s) o texto perde contraste. Algumas linhas cobrem parte do motivo da placa (estábulo P20, manjedoura P21). A tela fica cheia de texto nos refrões, como pedido. Zoom alto em alguns planos para não sair da placa (P24 no RF4 +0,47 em ln). Ouro reduzido no refrão final (escuros azul-noturno), conferir se ainda parece sépia.

**Depende da direção / do Isaac:** estilo gravura; **letra animada nos refrões** (contraria o briefing "playback não é lyric video"; se a direção recusar, voltar às palavras-chave da v01); palavras de estrofe ESPERANÇA, MANJEDOURA, MESSIAS e títulos da ponte; se a faixa de palco é a gravação inteira ou um recorte (refazer tempos no master, P-02); teste no LED.

**Render 1080p (só depois da aprovação, sem áudio; não executado):**
```
python _isaac/scripts/mm07_musica_v02.py --prep --q 1.0
python _isaac/scripts/mm07_musica_v02.py --q 1.0 --workers 4 --out _isaac/out/HESED_C03_MM-07_nasceu-em-belem_ENSAIO_v02_1080p.mp4
```
Segmentos temporários apagados depois de conferir o arquivo final. O teste `_isaac/out/mm07_v02_teste_refrao1.mp4` (42 s) foi mantido.

---

## 28/11/2026 · Ensaio de hoje: MM-13, MM-04, MM-06 e blocos MM-08/MM-11 (tudo ENSAIO/provisório)

Pasta local com tudo: `_isaac/out/ENSAIO_2026-11-28/` (vídeos fora do Git; vão para o Drive). 1920×1080, 30 fps, H.264, sem áudio, selo ENSAIO ou PROVISÓRIO. Não assisti a nenhum vídeo em movimento; conferi metadados (ffprobe) e quadros avulsos.

| Peça | Arquivos | Duração | O que é |
| --- | --- | --- | --- |
| MM-13 Ó Noite Santa | `HESED_C05_MM-13_noite-dos-pastores_ENSAIO_v01.mp4` + `_loop_` | 78,5 s + 20 s | Q01 campo, Q02 estrela, Q03 pastores, Q04 olhar para a estrela, Q09 a caminho, Q10 céu sobre Belém. Sem anjos (Q05–Q08, Q11, Q12 fora). Termina na estrela (abre a Cena 6 do Eduardo). Duração PROVISÓRIA, sem master. |
| MM-04 Jardim | `HESED_C03_MM-04_jardim_ENSAIO_v01.mp4` + `_loop_` | 68 s + 20 s | Ciclo Q01→Q02→Q03→Q04→Q01 a partir da prancha v01 recortada (740×290 px: fica macia no telão). Sem cozinha na frente; o operador faz a passagem. |
| MM-06 Flashback | `HESED_C03_MM-06_flashback-cruz-bebe_ENSAIO_v01.mp4`, `_bebe_loop_`, `MM-06_ultimo-quadro_para-Eduardo.png` | 71,3 s + 19,8 s | NÃO é a gravura. É a prévia 01 do `HERNES/FlashBack/Comp` (pinturas), sem áudio, 30 fps. Loop do bebê em vai-e-volta. Último quadro com blocos de compressão. |
| MM-08 Maravilhosa Graça | `HESED_C04_MM-08_maravilhosa-graca_BLOCO-PROVISORIO_v01.mp4` | 371,1 s | Só brilho roxo-claro + cartela de deixa nos 11 s iniciais. Sem Goel. |
| MM-11 Luz do Mundo | `HESED_C05_MM-11_luz-do-mundo_BLOCO-PROVISORIO_v01.mp4` | 235,5 s | Só brilho branco quente + cartela de deixa. Sem o "mundinho". |

Motor novo: `_isaac/scripts/mm13_mm04.py` + `.sh` (reusa `gen.py`: parallax por profundidade, poeira/estrelas, pulso de luz; grão leve, sem riscos; imagens realistas, sem gravura). Blocos MM-08/MM-11 feitos direto com ffmpeg (`gradients` + `drawtext`).

### Pendências / decisões
1. **Áudio:** durações do MM-08/MM-11 são as das gravações ao vivo em `Downloads\Video` (371,1 s e 235,5 s); se o palco usa recorte, ajustar. Faltam Ó Noite Santa e Há Muito Tempo Atrás.
2. **MM-06 em gravura:** aguarda as 4 imagens (cruz, milagre, menino no templo, bebê na manjedoura).
3. **MM-08:** clipes de Goel com o Victor (Drive). **MM-11:** identificar o arquivo "mundinho".
4. **MM-04:** pedir imagem maior (a prancha recortada é só para ensaio).
5. Estilo gravura segue sem aprovação da direção; nada aqui foi aprovado nem testado no LED.
6. Para o Eduardo (Cena 8): último quadro do bebê (PNG) e, se preferir mais limpo, o plano do bebê na palha.

### Git
Branch `isaac/ensaios-2026-11-27-28` (fora da `main`): só notas, roteiros, scripts, bases, placas e gravuras de storyboard. Vídeos, áudios, caches e `_isaac/out` ficam locais/Drive. No PC novo: `git checkout isaac/ensaios-2026-11-27-28`, reinstalar Python libs, trazer mídia do Drive.

---

## 28/11/2026 (noite) · MM-06 em gravura (v02) e MM-04 v02 com a base nova · ENSAIO

**Entradas (geradas pelo ChatGPT/Codex, em `_isaac/bases/`, 1672×941, sem aprovação da direção):** `MM06_Q01..Q04_gravura.png` (cruz, milagre, menino no templo, bebê na manjedoura), `MM04_Q01_base.png` (jardim, base única), `MM10_Q12_estrela_gravura.png` (alternativa ao disco; **não usada em vídeo**, decisão pendente). Prompts e registro: `storyboards/estudos-2026-11-28/` e `_isaac/recados/PROMPTS-GPT-PENDENTES-28-11.md`.

**Saídas (locais, fora do Git) em `_isaac/out/ENSAIO_2026-11-28/`:** 1920×1080, 30 fps, H.264, sem áudio (D-54), selo ENSAIO.
| Arquivo | Duração | Notas |
| --- | --- | --- |
| `HESED_C03_MM-06_flashback-gravura_ENSAIO_v02.mp4` | 64,4 s (1932 quadros) | Q01 cruz 0–14,8 · Q02 milagre 14,8–29,6 · Q03 templo 29,6–44,4 · Q04 bebê 44,4–64,4. Três "rebobinares" de 2,2 s em 14,8–17,0, 29,6–31,8 e 44,4–46,6 (fita, riscos verticais, fantasma que recua, dessaturação). Termina no bebê. |
| `HESED_C03_MM-06_bebe_loop_ENSAIO_v02.mp4` | 20 s | Loop do Q04 (câmera periódica, luz pulsante, brasas). |
| `MM-06_ultimo-quadro-bebe-gravura_para-Eduardo.png` | 1920×1080 | Q04 limpo, sem grão nem selo. É o PNG pedido para a Cena 8. |
| `HESED_C03_MM-04_jardim_ENSAIO_v02.mp4` | 55 s (1650 quadros) | Uma base só: Q01 aberto → Q02 reenquadrado na árvore (zoom ~1,3) → Q03 reenquadrado no rio/colinas → Q04 volta ao Q01. Fusões de 3 s. |
| `HESED_C03_MM-04_jardim_loop_ENSAIO_v02.mp4` | 20 s | Loop do Q01. |

**Motor novo:** `_isaac/scripts/mm06_mm04_v02.py` + `.sh` (reusa `gen.py`, `mm13_mm04.py`). `bash _isaac/scripts/mm06_mm04_v02.sh <mm06|mm04v2> <main|loop> <saida.mp4>`; `python _isaac/scripts/mm06_mm04_v02.py mm06 lastframe <png>`. Primeira execução baixa o Depth Anything V2 small (cache em `_isaac/work/depth/`).

**Verificado:** ffprobe (resolução, fps, nº de quadros, duração) nos 5 vídeos. Emenda dos loops medida nos quadros crus, antes do H.264: 1,57 (MM-06) e 1,51 (MM-04), igual ao passo normal entre quadros. Fluxo de diferença em todos os quadros: os saltos grandes caem só dentro dos rebobinares planejados; fora deles o máximo é 4,0 (MM-06) e 2,7 (MM-04), contra mediana ~1,6 e ~1,2, sem cortes secos. Folha de quadros do arquivo final do MM-06 conferida visualmente (4 cenas + 3 rebobinares + último quadro).

**Não verificado:** ninguém assistiu em movimento. Não testado no LED. Sem áudio, então sem sincronia com a fala.

**Pontos de gosto / decisões:**
1. O rebobinar no pico (meio da transição) fica bem "quebrado", com blocos e riscos. Se parecer forte demais, reduzir `amp` e o número de riscos em `rewind()`.
2. O MM-06-Q04 novo (centralizado, Maria e José laterais) é **alternativa** à composição Q04 v01 de 27/11 (sob a lanterna, ligada ao interior MM12-Q06). Mostrar as duas à direção antes de decidir; o PNG para o Eduardo é do novo.
3. Menino e bebê têm halo dourado no desenho do GPT; avaliar se a direção aceita.
4. Cruz: figura pequena e distante, sem sangue, mas com detalhe do corpo. Avaliar com a direção.
5. MM-04: a base tem só 1672 px de largura; no zoom ~1,3 do Q02/Q03 fica macia. Pedir versão maior se a direção aprovar.
6. **Estilo gravura segue sem aprovação.** MM-04 está em realista; MM-06 em gravura. Decidir o estilo de ambos juntos.
7. MM-10 Q12: disco atual × estrela, decisão pendente do Isaac com a direção (não renderizei vídeo com a estrela).
