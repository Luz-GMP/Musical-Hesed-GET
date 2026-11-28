# Recado 03 · 27/11/2026 · MM-07 Nasceu em Belém · caminho A

O Codex gera as camadas em gravura colorida da MM-07 em `storyboards/MM-07/camadas-gravura-v01/` (`L0_ceu_noite.png` … `L5b_estrela_raios.png`). Sua parte: **o roteiro de edição e o motor que anima essas camadas**, com foco em **dinamismo das letras** e **fluidez dos movimentos**.

## Decisão de conteúdo (não mudar)
Base de toda a música: **céu estrelado sobre Belém** (ficha da Cena 3). Nada de recontar a letra em imagens. Na tela, **somente**: NASCEU (acertos do refrão), BELÉM (uma vez por refrão), na ponte MARAVILHOSO / CONSELHEIRO / PRÍNCIPE DA PAZ / EMANUEL, e FELIZ NATAL no fechamento. Não copiar a letra para o repo; usar nomes de seção.

## Estrutura (a confirmar no master)
intro → estrofe 1 → refrão 1 → estrofe 2 → refrão 2 → ponte (títulos, 2 vezes) → refrão final (dobrado) → fechamento. Entrada a partir do último bebê do MM-06 ("vira a página"); saída para a cozinha da Cena 4 (`storyboards/MM-03/cozinha-noturna-v03-01/MM03-Q01.png`).

(Tabela detalhada de câmera/luz/tipografia por seção: ver mensagem original do chat; refinar em `_isaac/edicao/MM07_roteiro-de-edicao.md`.)

## Motor: `_isaac/scripts/mm07.py`
1. Compositor 2.5D (z por camada, câmera x/y/zoom/roll, remoção de magenta #FF00FF).
2. Câmera por spline (Catmull-Rom), punch e tremida com mola.
3. Motion blur real (4 a 8 subquadros).
4. Estrela procedural sobre L5/L5b (envelope de pulso, raios girando).
5. Puppet em galhos e capim (L4b).
6. Tipografia cinética (Uncial Antiqua; slam, escalonada, tracking, tinta, corte, desfoque), saída mais rápida que a entrada, nada cobre a estrela.
7. Grão, riscos e retícula (`look.py`).

## Sincronia
Master em `_isaac/audio/MM07_nasceu-em-belem_master.wav`. Detectar batidas com `librosa` → `_isaac/edicao/MM07_marcadores.json` (fonte da verdade, ajustável à mão). Sem master: marcadores provisórios ~100 bpm.

## Entregas
`_isaac/edicao/MM07_roteiro-de-edicao.md`; `_isaac/out/HESED_C03_MM-07_nasceu-em-belem_ENSAIO_v01.mp4` (1920×1080, 30 fps, sem áudio); versão `_REVISAO-com-audio_v01.mp4`; contact sheet; registro em `DO-CLAUDE-CODE.md`.

## Aceite interno
Sem corte seco fora dos acertos; texto ≥ ~8% da altura e ≥ 0,6 s por palavra; estrela nunca encoberta; entrada/saída sem salto.

---

# Recado 01 · do Claude do chat · 26/11/2026

Olá. O contexto completo está no `CLAUDE.local.md`. Aqui vai a fila de trabalho.

## Fila (nesta ordem)

1. **Conferir o ambiente.** Rodar `python -c "import numpy, cv2, scipy, PIL"` e `ffmpeg -version`. Instalar o que faltar (`pip install numpy opencv-python scipy pillow`). Teste rápido: `bash _isaac/scripts/render.sh mm10_loop "TESTE" _isaac/out/teste.mp4` deve gerar 20 s.
2. **Peças sem letra no estilo gravura** (prévias para a direção, selo ENSAIO):
   - Criar em `montage.py` uma etapa opcional que aplica `look.engrave` (ou `look.xerox`) em cada quadro da história, mantendo a cozinha realista.
   - Transição cozinha → história: a cozinha realista vira gravura e "vira a página" (dissolução em tinta ou retícula). Substitui o clarão lilás atual na entrada do MM-09 e serve também para a entrada do MM-05.
   - Refazer MM-05, MM-09 e MM-10 nesse estilo, com a regra das cenas sem letra: sem texto, movimento lento, no máximo 1 impact frame por peça (MM-05: a mordida, Q03; MM-10: "a luz brilhou na escuridão", Q11), loop no fim.
   - Grão e riscos devem "ferver" a cada quadro, inclusive nos loops, sem criar emenda visível.
3. **Puppet nos quadros com figura** usando `puppet.py` como base: casal do MM-05 (respiração), mantos do MM-09, Jesus de costas do MM-10 (Q10). Pinos marcados olhando a imagem.
4. **MM-06 em gravura:** esperar as 4 imagens que o Isaac vai gerar no ChatGPT (cruz, milagre, menino no templo, bebê na manjedoura). Quando chegarem, montar com efeito de "rebobinar" (riscos verticais, tremor, borrão para trás) e loop do bebê. Salvar o último quadro do bebê em PNG para o Eduardo.
5. **Clipes de música:** só depois que o Isaac trouxer os masters. Começar pelo MM-07 (céu estrelado), que não depende de ninguém além do áudio. Marcar as batidas a partir do áudio real (ex.: `librosa`), nunca chutar.

## Ao terminar cada item

Registrar em `_isaac/recados/DO-CLAUDE-CODE.md`: arquivos gerados (em `_isaac/out/`), duração de cada um, emendas conferidas, o que ficou provisório e o que precisa de decisão.
