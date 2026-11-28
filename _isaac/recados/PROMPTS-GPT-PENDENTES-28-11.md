# Prompts para o ChatGPT · o que está pela metade (28/11/2026)

Local (`_isaac/`), não versionado. Tudo é prévia: nada aqui foi aprovado pela direção. Os briefings de MM-06 abaixo são **propostas minhas**, porque `storyboards/MM-06/README.md` está vazio e o caderno de quadros não tem MM-06. Se você aprovar, eu registro em `briefings-dos-quadros.md` como MM-06-Q01 a Q04.

## Resumo: o que gerar e o que não gerar

| Peça | Gerar? | O quê | Prioridade |
| --- | --- | --- | --- |
| **MM-06** | Sim, 4 imagens | cruz, milagre, menino no templo, bebê na manjedoura (em gravura) | 1 (destrava a peça) |
| **MM-04** | Sim, 1 base + 2 opcionais | base piloto grande do jardim (o ensaio usa um recorte de 740×290 px) | 2 |
| **MM-10 Q12** | Opcional, 1 imagem | alternativa "estrela" para decidir contra o disco atual | 3 |
| MM-09 | Não | as 4 gravuras já existem; falta só limpar a virada de página (edição) | - |
| MM-08 e MM-11 | Não | dependem de vídeo do Victor (Goel) e do arquivo "mundinho" | - |

## Como usar (vale para tudo)

- Abra **uma conversa nova por peça**. Dentro da peça, gere as imagens em sequência na mesma conversa, para o estilo não derivar.
- Anexe sempre, nesta ordem: (1) a imagem a converter ou a referência da peça, (2) `_isaac/bases/MM05_Q03_gravura.png` como referência de estilo.
- Pasta com as gravuras já geradas do MM-10: `storyboards/_gravura-ensaio/MM-10/`. Elas não estão em `_isaac/bases/`, ao contrário do que diz o `PROMPTS-GPT-MM09-MM10.md`.
- Salve em `_isaac/bases/` com o nome indicado e me avise. Eu registro prompt, versão e resultado no caderno, como o guia exige.

## Prompt-base de estilo (copiar no início de cada prompt de gravura)

> Gravura em metal colorida no estilo de Gustave Doré, no mesmo acabamento da imagem de referência anexada: hachuras finas e cruzadas, contorno firme, textura de papel, luz dourada brilhante, sombras em azul-noturno profundo. Imagem horizontal 16:9, na maior resolução possível. Paleta: azul-noturno #142B49, sombra azul #101B29, âmbar/dourado #D3A15B, marfim #E8DFCF; vermelho só como acento pontual. Sem texto, números, legenda, moldura, borda, marca-d'água, estilo fotográfico, 3D ou desenho animado. Um único instante parado; o movimento será feito na edição.

---

## 1. MM-06 · Retorno temporal → bebê (4 imagens)

**Função (Cena 3).** Entra em "Enviando alguém pra nos salvar". A história volta no tempo, da cruz aos milagres, à infância e ao bebê. O último quadro dura enquanto houver fala. Ele vira o bebê em loop (D-01, ainda proposta), abre a MM-07 ("vira a página") e é reusado pelo Eduardo na Cena 8.

**Regras para as 4.** Reverente. Jesus sempre de lado, de costas ou à distância, sem rosto detalhado. Sem sangue, sem nudez. Mesma túnica clara e mesma identidade visual do Jesus adulto em todas as cenas em que ele aparece. Cada quadro deixa o centro arejado para o movimento de "rebobinar" na edição.

**Anexar além do estilo:** `storyboards/_gravura-ensaio/MM-10/MM10-Q03-gravura.png` (referência de como já gravamos o Jesus, de lado e reverente). Para ajudar a composição, você pode anexar também o quadro correspondente da prévia em pintura (`HERNES/FlashBack/Comp`), se estiver à mão.

### MM06_Q01_gravura.png · A cruz

> [prompt-base de estilo]
>
> **Momento:** a cruz. Colina do Gólgota ao entardecer, vista de longe. Uma cruz de madeira em primeiro plano à direita, recortada contra um céu azul-noturno carregado, com um único raio dourado rompendo as nuvens atrás dela. Uma silhueta humana pequena e distante na cruz, sem rosto, sem sangue, sem detalhe do corpo. Ao pé da colina, duas ou três figuras de costas, de manto, abaixadas, de luto. Reverente e silencioso. Centro e esquerda do quadro arejados.
>
> Não incluir: close, expressão de dor, sangue, soldados, texto.

### MM06_Q02_gravura.png · O milagre

> [prompt-base de estilo]
>
> **Momento:** Jesus cura um cego. Jesus de lado, de túnica clara e manto, inclina-se e toca com a mão os olhos de um homem ajoelhado à sua frente; o rosto de Jesus quase não aparece. O homem tem barba e roupas simples; seu rosto está voltado para cima, com expressão de espanto e esperança, legível. Atrás deles, uma pequena multidão de manto, desfocada, e muros de pedra de uma cidade antiga. Luz dourada de manhã vinda da esquerda, caindo sobre as duas mãos. Centro livre.
>
> Não incluir: texto, halo exagerado, rosto detalhado de Jesus, estilo cartoon.

*(Se preferir outro milagre, troque só a frase de "Momento": multiplicação dos pães ou Jesus caminhando sobre as águas.)*

### MM06_Q03_gravura.png · O menino no templo

> [prompt-base de estilo]
>
> **Momento:** Jesus aos doze anos no templo. Um menino de túnica clara, sentado em um degrau de pedra, de lado, falando com três doutores da lei de barba e manto escuro, sentados à sua frente e ouvindo atentos, com expressão de surpresa. Colunas de pedra e arcos altos do templo, luz dourada entrando por uma abertura no alto e caindo sobre o menino. Rolos de pergaminho no chão. Rostos dos doutores legíveis, olhos abertos; o rosto do menino discreto, de perfil. Centro arejado.
>
> Não incluir: texto, objetos modernos, adulto no lugar do menino.

### MM06_Q04_gravura.png · O bebê na manjedoura (último quadro)

> [prompt-base de estilo]
>
> **Momento:** o nascimento. Interior de um estábulo de pedra e madeira, de noite. No centro, o bebê enrolado em panos claros, deitado na palha de uma manjedoura simples de madeira, em repouso; é a fonte de luz do quadro, com um brilho dourado suave saindo dele. Maria à esquerda e José à direita, ajoelhados e de manto, olhando para o bebê, rostos serenos e discretos, sem competir com ele. Ao fundo, o escuro do estábulo e, por uma abertura no alto à direita, um pedaço de céu estrelado azul-noturno. Composição simétrica e estável, com o bebê grande e legível a distância, e espaço limpo ao redor dele, porque esta imagem vira loop, abre a MM-07 e vai para o Eduardo.
>
> Não incluir: anjos, pastores, magos, animais em primeiro plano, estrela desenhada no céu, texto.

### Conferir quando chegarem

- As quatro parecem da mesma série (traço, dourado, azul-noturno)?
- Jesus reconhecível entre as imagens sem rosto detalhado?
- Q04: o bebê é a luz do quadro, grande e centralizado, com espaço em volta?
- Sem sangue, nudez, texto ou moldura.

---

## 2. MM-04 · Jardim da criação perfeita (base piloto)

**Contrato (briefing v01, 16/10/2026).** Paisagem natural, rio calmo curvando do fundo central para o primeiro plano, árvore de copa ampla à esquerda, margem gramada e arbustos discretos à direita, colinas baixas ao fundo. Horizonte abaixo do meio, centro arejado. Luz branca e dourada do alto à direita, céu azul suave. Sem pessoas, animais protagonistas, construções, fruto, serpente.

**Problema que a v01 deixou.** Os quatro painéis da prancha mudam de árvore, pedras, relevo e o rio ficou mais aberto que o proposto. A revisão do Codex recomenda **uma base única** e derivar os estados por reenquadramento e luz. Por isso:

- Gere só o **Q01** (base piloto).
- **Q04 = Q01 repetido** (o briefing pede que ele repita Q01 para o loop fechar). Não gere.
- **Q02 e Q03** são opcionais. Eu consigo fazê-los no motor por aproximação e variação de luz sobre o Q01, sem risco de a paisagem mudar. Só gere com o GPT se o resultado do motor ficar fraco.

**Anexar:** `storyboards/MM-04/STB MM04.jpg` (só como referência de atmosfera e posições; a imagem nova tem que ser limpa, sem moldura nem divisões).

### MM04_Q01_base.png · Plenitude

> Crie UMA única imagem horizontal 16:9 na maior resolução possível (alvo 3840×2160). Paisagem natural harmoniosa ao amanhecer, grande plano geral ao nível dos olhos. Um rio calmo curva do fundo central até o primeiro plano. Uma árvore de copa ampla à esquerda. Margem gramada com arbustos discretos à direita. Colinas baixas ao fundo. Horizonte abaixo do meio do quadro; centro arejado e limpo. Luz natural branca e dourada vinda do alto à direita, céu azul delicado, textura nos claros, sombras abertas, verde natural de apoio sem dominar a imagem. Realista e cinematográfico, reverente, com profundidade e margem para reenquadramento e movimento. Sem pessoas, animais em destaque, construções, fruto, serpente, grade, colagem, texto, número, legenda, marca-d'água ou elementos modernos. Use a imagem anexada apenas como referência de atmosfera e posição dos elementos; não copie a moldura nem divida em painéis.

### Se a direção aprovar o estilo gravura para esta peça

Converta a base já aprovada com a receita que deu certo no MM-05: anexe a base, anexe `MM05_Q03_gravura.png` e use o prompt de conversão do `PROMPTS-GPT-MM09-MM10.md` ("Converta a imagem 1 em uma gravura…, preservando exatamente a composição"). Salvar como `MM04_Q01_gravura.png`.

### Conferir

- Rio curvo (não aberto como lago), árvore à esquerda, colinas ao fundo?
- Resolução alta. A atual é só um recorte de 740×290 px.
- Sem pessoas, fruto ou serpente.

---

## 3. MM-10 · Q12 (opcional, para decidir)

**Decisão pendente.** O Q12 atual (`storyboards/_gravura-ensaio/MM-10/MM10-Q12-gravura.png`) é um **disco solar grande com quatro raios em cruz** sobre a curva da Terra. A alternativa é uma **estrela de quatro pontas** pequena e isolada, que conversa melhor com a estrela da MM-13 e da MM-07 e com o "ponto luminoso isolado" do briefing. O briefing diz que a forma de cruz é elemento da referência, não exigência.

**Anexar:** `MM10-Q12-gravura.png` (composição e curva da Terra) e `MM05_Q03_gravura.png` (estilo).

### MM10_Q12_estrela_gravura.png

> Converta a imagem 1 mantendo a mesma curvatura da Terra, o mesmo céu estrelado e a mesma gravura em metal colorida da imagem 2 (hachuras finas e cruzadas, dourado, azul-noturno). **Troque o grande disco solar por uma estrela brilhante de quatro pontas, isolada, relativamente pequena, pousada logo acima do horizonte, no centro do quadro**, com brilho dourado-marfim controlado e raios finos. Deixe bastante espaço escuro e limpo ao redor dela. Não termine em branco total. Sem texto, moldura ou marca-d'água. Horizontal 16:9, maior resolução possível.

### Conferir

- Qual das duas versões se liga melhor ao "mundinho" da MM-11 e ao fim da fala? Compare lado a lado antes de decidir.
- Registre a escolha em `docs/decisoes.md` depois que decidir. É decisão sua com a direção.
