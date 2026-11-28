# Prompts para o ChatGPT · MM-09 (4 imagens) e MM-10 (10 imagens) em gravura

Local (`_isaac/`), não versionado. Prévia de trabalho; nada disso foi aprovado pela direção. Mesma receita que deu certo no Q05 da MM-05: o GPT recebe a foto aprovada e a converte em gravura, sem mudar a composição.

## Como usar (para cada imagem)

Anexar, nesta ordem:
1. **A imagem a converter** (caminho na tabela). É a composição aprovada; não pode mudar.
2. **`_isaac/bases/MM05_Q03_gravura.png`**: referência do estilo de gravura (traço, hachura, cor, brilho dourado).
3. Só para MM-09: **`_isaac/bases/MM05_Q06_gravura.png`**, como referência de rostos gravados com expressão legível.

Colar o **prompt-base** abaixo e, no fim, a **nota da imagem**. Salvar com o nome da tabela em `_isaac/bases/`.

## Prompt-base

> Converta a imagem 1 em uma gravura em metal colorida no estilo de Gustave Doré, no mesmo acabamento da imagem 2: hachuras finas e cruzadas, contorno firme, textura de papel, luz dourada brilhante, sombras em azul-noturno profundo. **Preserve exatamente a composição, o enquadramento, as poses, os personagens e a posição de cada elemento da imagem 1.** Não adicione nem remova personagens, objetos ou texto. Imagem horizontal 16:9, na maior resolução possível. Paleta: azul-noturno #142B49, sombra azul #101B29, âmbar/dourado #D3A15B, marfim #E8DFCF; vermelho só como acento pontual. Sem texto, números, legenda, moldura, borda, marca-d'água, estilo fotográfico, 3D ou desenho animado. Um único instante parado; o movimento será feito na edição.

## MM-09 · Profetas (Cena 5)

Origem: recortes da prancha em `_isaac/bases/` (baixa resolução, 813×319). Se tiver a prancha completa (`storyboards/MM-09/STB MM09.jpg`), anexe-a e peça o quadro pelo número. As imagens são panorâmicas 2,5:1; peça 16:9 com um pouco mais de céu/chão, mantendo as figuras.

| Salvar como | Imagem 1 | Nota da imagem |
| --- | --- | --- |
| `MM09_Q01_gravura.png` | `MM09_Q01_crop.png` | Anúncio na praça: profeta de pé nos degraus do portão de pedra, povo de costas em primeiro plano, tendas à esquerda. Luz suave de manhã. |
| `MM09_Q02_gravura.png` | `MM09_Q02_crop.png` | Anúncio no caminho: profeta à esquerda de braço aberto, casal de viajantes com cajado, mochila e jumento à direita, colinas secas. Luz difusa de tarde. |
| `MM09_Q03_gravura.png` | `MM09_Q03_crop.png` | Gerações que esperam: senhora idosa, jovem de trança e homem de barba olhando para cima e para a direita, janela com cidade ao fundo. **Rostos e olhos nítidos, abertos e legíveis** (vão piscar na animação). |
| `MM09_Q04_gravura.png` | `MM09_Q04_crop.png` | Crença e dúvida: homem de barba grisalha em primeiro plano à esquerda, mulher de manto azul à direita, profeta e ouvintes desfocados no meio. **Olhos nítidos e abertos.** Sombra contida. |

## MM-10 · Cristo eterno (Cena 5)

Origem: `storyboards/MM-10/`. Para as de Jesus, manter o rosto sem detalhe excessivo (de lado ou de costas, como na origem), com reverência.

| Salvar como | Imagem 1 | Nota da imagem |
| --- | --- | --- |
| `MM10_Q01_gravura.png` | `MM10-Q01.png` | Antes de tudo: escuridão e nébula distante, estrelas pequenas. Quase só azul-noturno, poucos pontos de luz. |
| `MM10_Q02_gravura.png` | `MM10-Q02.png` | O Verbo: uma luz dourada começa a se revelar entre nuvens escuras, raios abrindo para baixo. |
| `MM10_Q03_gravura.png` | `MM10-Q03.png` | Ele já existia: figura de Jesus de lado, braço estendido, vestes brancas, nuvens e luz atrás. Reverente. |
| `MM10_Q04_gravura.png` (opcional) | `MM10-Q04.png` | Tudo foi feito por meio dEle: explosão de luz e galáxias se formando. |
| `MM10_Q05_gravura.png` | `MM10-Q05.png` | O universo: galáxia espiral grande ao centro, planetas e estrelas. |
| `MM10_Q06_gravura.png` | `MM10-Q06.png` | A Terra: curvatura do planeta com o sol nascendo no horizonte. |
| `MM10_Q07_gravura.png` | `MM10-Q07.png` | A beleza da criação: montanhas, rio e cachoeira, vegetação. |
| `MM10_Q08_gravura.png` | `MM10-Q08.png` | A vida em abundância: elefante, leão, girafa, zebra, cachoeira ao fundo. |
| `MM10_Q10_gravura.png` | `MM10-Q10.JPG` | Jesus de costas, de manto, olhando o horizonte com sol nascendo. Rosto não aparece. |
| `MM10_Q11_gravura.png` | `MM10-Q11.JPG` | A luz que veio ao mundo: nuvens se abrindo, raios dourados fortes. |
| `MM10_Q12_gravura.png` | `MM10-Q12.JPG` | Transição: uma estrela brilhante de quatro pontas sobre a curvatura da Terra, noite. |

A Q09 (casal no jardim) fica de fora: a queda já é da MM-05.

## Conferir quando chegarem

- A composição é a mesma da origem (posições, poses, número de personagens)?
- O estilo bate com a gravura do MM-05 (traço Doré, dourado, azul-noturno)?
- MM-09 Q03 e Q04: olhos nítidos e abertos, rostos reconhecíveis?
- Sem texto, moldura nem nudez.
- Resolução alta (idealmente ≥1920×1080).

Quando salvar, me avise: troco as imagens no gerador (`gen.py`), sem o filtro, refaço o movimento e as piscadas e renderizo de novo.
