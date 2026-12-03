# Estilo e ritmo de edição · peças de música e peças sob fala

**Estado: ensaio, 03/12/2026.** Este guia descreve como Isaac está montando as Cenas 3 a 5. O estilo em gravura está registrado em D-63. Os pontos marcados como **proposta** não têm aprovação da direção. Nada aqui foi testado no LED. Para nomes, códigos e deixas, siga o [CLAUDE.md](../CLAUDE.md), o [playback visual](playback-visual.md), o [guia de timecodes](timecodes-e-operacao.md) e o [Roteiro de montagem](cena-a-cena/pdf/HESED-roteiro-de-montagem.pdf).

## Dois tipos de peça

| | Peça sob fala | Clipe de música |
| --- | --- | --- |
| Duração | Segue o ritmo dos atores. Peça curta mais **loop**. | Igual à faixa. |
| Texto na tela | Nenhum. | Palavras-chave (1 a 4). Letra completa só no refrão da MM-11, como **proposta** (ver abaixo). |
| Movimento | Fusões lentas, puppet e parallax lentos. No máximo 1 impact frame. | Troca de imagem por seção, corte e câmera na batida medida no áudio. |
| Fim | Loop sem emenda. | Sem loop: a operação volta à cozinha V03-01. |

Playback é coreografia com a música, não lyric video. O telão não compete com atores, dança ou falas: nada de texto ou detalhe forte abaixo de **62% da altura**, a faixa reservada ao palco.

## Estilo visual (D-63)

- **Gravura em metal** (referência Gustave Doré), com xerox, retícula de pontos e grão. Entra por cima das bases aprovadas, sem refazer a composição. Peça aprovada não se regera.
- **Dois mundos.** A cozinha, mundo presente, fica realista. A história que a Mari conta vira gravura. Entrar na história é "virar a página".
- **Paleta HESED.** Tinta azul-noturno no lugar do preto, papel creme no lugar do branco, cor só como acento e **um acento por música**. Proposta para a MM-11: marfim luminoso `#F6EBD2` com halo âmbar `#D3A15B`, que conversa com o palco todo branco.
- **MM-04 sem pessoas** (D-64): seis paisagens em gravura. Os trechos sem imagem própria usam o jardim.
- **Tipografia.** Uncial, com sombra azul-noturno atrás da palavra, mais forte quando há luz atrás dela.
- **Camadas (MM-11).** Fundo opaco; meio e frente sobre verde `#00FF00`, recortados por chroma; luz sobre preto, somada por screen. O script alinha cada camada à composição de referência. Cada camada anda numa velocidade, o que dá parallax.

## Ritmo: como se mede

1. **Peça o áudio.** Sem master (P-02), os tempos são hipóteses. Os ensaios usam um corte local da gravação.
2. **Meça o pulso.** MM-04: 160 bpm em 3/4 (compasso de 1,125 s). MM-11: 125 bpm em 4/4 (batida de 0,48 s, compasso de 1,92 s, fase estável em 0,095 s).
3. **Alinhe a letra com transcrição por palavra**, não com grade estimada. Na MM-11, a grade de 7,68 s por linha errou: o primeiro "Jesus" do refrão entra em 119,2 s, não em 117,7 s (que é a entrada da banda), e o par de linhas dura cerca de 15 s. O `faster-whisper` dá tempo por palavra e **erra palavras cantadas**, então o texto se confere de ouvido. A precisão típica é de ±0,2 a 0,3 s.
4. **Ouça e corrija.** Os tempos ficam em JSON e se ajustam ali, sem refazer o código.

## Câmera e energia (v02 da MM-11)

- **Todo o vídeo:** balanço contínuo, respiração de zoom, amplitude de câmera maior e transições entre imagens mais curtas.
- **Refrão como clímax:** cortes de enquadramento a cada 2 compassos, cada um já entrando em movimento; zoom leve na batida; pulso de luz na batida.
- **Impact moderado.** Menos clarão, sem onda de choque, tremida quase imperceptível. O movimento de câmera carrega a energia, não o flash.
- A câmera nunca mostra a borda da imagem.

## Proposta pendente: letra completa no refrão

Na MM-11, as quatro linhas do refrão entram palavra por palavra, na faixa de cima. Isso contraria a regra do briefing de usar só palavras-chave. **Precisa de decisão da direção e de registro em `docs/decisoes.md`.** Se for recusada, voltar às palavras-chave.

## Exportação

1920×1080, 30 fps, H.264, com **áudio dentro do MP4** (AAC): a operação toca o vídeo e o som sai pela mesa. Selo ENSAIO no canto enquanto for prévia. Siga também o [checklist de aceite](checklist-de-aceite.md) e as [regras de nomes](entrega-e-arquivos.md). Vídeos e áudios pesados ficam fora do Git, no Drive.

## O que ainda falta

- Ouvir as faixas e conferir tempos de seção e de palavras.
- Master de áudio (P-02) e teste no LED.
- Aprovação da direção: estilo gravura nas Cenas 3 a 5, palavras e letra na tela, impact frame, acento de cor.
