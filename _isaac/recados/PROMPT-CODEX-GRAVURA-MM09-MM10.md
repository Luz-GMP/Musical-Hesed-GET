# Prompt para o Codex · gravura MM-09 e MM-10 (15 imagens, uma rodada)

Local (`_isaac/`), não versionado. Colar tudo abaixo da linha no Codex. Se o Codex aceitar anexos, anexe também (opcional, melhora o estilo) `_isaac/bases/MM05_Q03_gravura.png` e `_isaac/bases/MM05_Q06_gravura.png`.

---

Você vai gerar 15 imagens do HESED de uma vez, com a ferramenta de imagem, convertendo imagens já aprovadas em **gravura em metal colorida**. É uma rodada de ensaio visual: nada aqui é aprovado pela direção.

## Antes de começar (obrigatório pelo CLAUDE.md)

1. Leia `CLAUDE.md`, `storyboards/guia-de-construcao.md` e o briefing de MM-09 e MM-10 em `storyboards/briefings-dos-quadros.md`.
2. Confira `git status` e preserve o trabalho dos outros.
3. Responda em português do Brasil.

## Regras desta rodada (exceções explícitas ao padrão de nomes)

- **Não altere nenhum arquivo existente.** Não sobrescreva `STB MM09.jpg`, `STB MM10.png` nem `MM10-Q*.png/JPG`.
- **Não commite, não faça push, não edite STATUS, decisões, briefings, fichas nem README.** O Isaac decide depois.
- Salve tudo em uma pasta nova: `storyboards/_gravura-ensaio/`, com as subpastas `MM-09/` e `MM-10/`. Nomes dos arquivos na tabela abaixo (esta rodada não segue o padrão `MMxx-Qnn`, de propósito, para não colidir com as bases aprovadas).
- Gere **uma imagem por vez**, na ordem da tabela. Inspecione cada resultado antes de seguir. Se falhar na conferência, regenere (até 3 tentativas por imagem) e registre o motivo.

## Estilo (igual em todas)

Gravura em metal colorida no estilo de Gustave Doré: hachuras finas e cruzadas, contorno firme, textura de papel, luz dourada brilhante, sombras em azul-noturno profundo. Paleta: azul-noturno #142B49, sombra azul #101B29, âmbar/dourado #D3A15B, marfim #E8DFCF; vermelho só como acento pontual. Referência de estilo já aceita pelo usuário: a prancha `storyboards/MM-05/STB MM05.jpg` (painéis Q03, Q05 e Q06). Olhe-a antes e mantenha o mesmo acabamento.

## Prompt-base (use em todas, junto com a nota da imagem)

> Converta a imagem de origem em uma gravura em metal colorida no estilo de Gustave Doré, no mesmo acabamento da referência de estilo: hachuras finas e cruzadas, contorno firme, textura de papel, luz dourada brilhante, sombras em azul-noturno profundo. Preserve exatamente a composição, o enquadramento, as poses, os personagens e a posição de cada elemento da imagem de origem. Não adicione nem remova personagens, objetos ou texto. Imagem horizontal 16:9, na maior resolução possível. Sem texto, números, legenda, moldura, borda, marca-d'água, estilo fotográfico, 3D ou desenho animado, e sem nudez. Um único instante parado; o movimento será feito na edição.

## MM-09 · Profetas · pasta `storyboards/_gravura-ensaio/MM-09/`

A origem é a prancha `storyboards/MM-09/STB MM09.jpg` (1672×941). **Recorte cada painel** (aproximado, em pixels x0,y0 → x1,y1), salve o recorte só como entrada temporária fora do repo e use-o como imagem de origem. Os painéis são panorâmicos (~2,5:1); gere em 16:9 com um pouco mais de céu e chão, mantendo as figuras.

| Arquivo | Painel da prancha | Nota |
| --- | --- | --- |
| `MM09-Q01-gravura.png` | Q01, 10,57 → 830,383 | Anúncio na praça: profeta de pé nos degraus do portão de pedra, povo de costas em primeiro plano, tendas à esquerda. Luz suave de manhã. |
| `MM09-Q02-gravura.png` | Q02, 840,57 → 1660,383 | Anúncio no caminho: profeta à esquerda de braço aberto, casal de viajantes com cajado, mochila e jumento à direita, colinas secas. Luz difusa de tarde. |
| `MM09-Q03-gravura.png` | Q03, 10,451 → 830,777 | Gerações que esperam: senhora idosa, jovem de trança e homem de barba olhando para cima e para a direita, janela com cidade ao fundo. **Rostos e olhos nítidos, abertos e legíveis** (vão piscar na animação). |
| `MM09-Q04-gravura.png` | Q04, 840,451 → 1660,777 | Crença e dúvida: homem de barba grisalha em primeiro plano à esquerda, mulher de manto azul à direita, profeta e ouvintes desfocados no meio. **Olhos nítidos e abertos.** Sombra contida. |

## MM-10 · Cristo eterno · pasta `storyboards/_gravura-ensaio/MM-10/`

A origem é o arquivo indicado em `storyboards/MM-10/`. Para Jesus: de lado ou de costas, como na origem, sem detalhar o rosto além do que a origem mostra, com reverência.

| Arquivo | Origem | Nota |
| --- | --- | --- |
| `MM10-Q01-gravura.png` | `MM10-Q01.png` | Antes de tudo: escuridão e nébula distante, estrelas pequenas. Quase só azul-noturno, poucos pontos de luz. |
| `MM10-Q02-gravura.png` | `MM10-Q02.png` | O Verbo: uma luz dourada começa a se revelar entre nuvens escuras, raios abrindo para baixo. |
| `MM10-Q03-gravura.png` | `MM10-Q03.png` | Ele já existia: Jesus de lado, braço estendido, vestes brancas, nuvens e luz atrás. |
| `MM10-Q04-gravura.png` | `MM10-Q04.png` | Tudo foi feito por meio dEle: explosão de luz e galáxias se formando. |
| `MM10-Q05-gravura.png` | `MM10-Q05.png` | O universo: galáxia espiral grande ao centro, planetas e estrelas. |
| `MM10-Q06-gravura.png` | `MM10-Q06.png` | A Terra: curvatura do planeta com o sol nascendo no horizonte. |
| `MM10-Q07-gravura.png` | `MM10-Q07.png` | A beleza da criação: montanhas, rio e cachoeira, vegetação. |
| `MM10-Q08-gravura.png` | `MM10-Q08.png` | A vida em abundância: elefante, leão, girafa, zebra, cachoeira ao fundo. |
| `MM10-Q10-gravura.png` | `MM10-Q10.JPG` | Jesus de costas, de manto, olhando o horizonte com sol nascendo. Rosto não aparece. |
| `MM10-Q11-gravura.png` | `MM10-Q11.JPG` | A luz que veio ao mundo: nuvens se abrindo, raios dourados fortes. |
| `MM10-Q12-gravura.png` | `MM10-Q12.JPG` | Transição: estrela brilhante de quatro pontas sobre a curvatura da Terra, noite. |

A Q09 (casal no jardim) fica **de fora**: a queda já pertence à MM-05.

## Conferência de cada imagem (antes de seguir para a próxima)

- Mesma composição da origem (posições, poses, número de personagens)?
- Estilo bate com a gravura do MM-05 (traço Doré, dourado, azul-noturno)?
- MM-09 Q03 e Q04: olhos nítidos e abertos, rostos reconhecíveis e iguais entre as tentativas?
- Sem texto, moldura, marca-d'água nem nudez?
- Resolução: registre; idealmente ≥1920×1080. Não amplie artificialmente.

## Entrega final

1. As 15 imagens nas pastas indicadas.
2. Um arquivo `storyboards/_gravura-ensaio/MANIFESTO.md` com uma tabela: arquivo, origem, tamanho em pixels, tentativas, prompt efetivamente usado, problemas encontrados e se passou na conferência.
3. No chat, um resumo curto: o que foi gerado, o que falhou ou ficou duvidoso, e o que precisa de decisão do Isaac. Diga claramente o que **não** foi verificado.
4. **Pare aí.** Sem commit, sem push, sem alterar outros arquivos.
