# Cena 3 · Há Muito Tempo Atrás · MM-04 · estudos em gravura

**28/11/2026 · Isaac / execução Codex · estudo v01.** Acabamento em gravura autorizado por D-63; estas imagens e a montagem musical ainda não têm aprovação individual da direção nem teste LED. O usuário confirmou nesta conversa: **manter sem pessoas e usar o jardim nos trechos locais Q06/Q07**.

Foram geradas seis imagens com `image_gen` integrado, uma por chamada, começando pelo jardim pleno. Todas são PNGs nativos de **1672 × 941**, aproximadamente 16:9, sem ampliação ou rótulo 4K. Originais de entrada preservados. Os PNGs completos ficam locais em `_isaac/bases/`; este registro e o [manifesto de prompts, referências, dimensões e hashes](prompts-e-resultados.json) não são backup da mídia.

| Nome de trabalho solicitado | ID estável do caderno | Resultado |
| --- | --- | --- |
| `MM04M_Q05_gravura.png` | MM-04-Q01 | Jardim pleno convertido da base realista; referência das demais |
| `MM04M_Q01_gravura.png` | MM-04-Q05 | Trevas em azul-noturno, sem vegetação |
| `MM04M_Q02_gravura.png` | MM-04-Q06 | Luz pela direita, margem esquerda ainda escura |
| `MM04M_Q03_gravura.png` | MM-04-Q07 | Plantas, árvore de copa reduzida, riacho e dunas distantes |
| `MM04M_Q04_gravura.png` | MM-04-Q08 | Animais pequenos ao fundo, paisagem como foco |
| `MM04M_Q08_gravura.png` | MM-04-Q09 | Jardim mais quente e luminoso para o refrão final |

Q06/Q07 locais com figuras humanas **não foram gerados**. Esses índices locais não devem ser confundidos com os novos IDs canônicos Q06/Q07 de paisagens. A numeração existente Q01–Q04 do caderno foi preservada. Os nomes locais são os solicitados pelo roteiro de geração e usados pelo script; eventual incorporação de imagens no acervo canônico usará a correspondência acima e o padrão `MM04-QNN.png`.

**Direção visual:** azul-noturno #142B49 (base), #101B29 (sombras), âmbar/dourado #D3A15B (luz) e marfim #E8DFCF (claros). Hachuras cruzadas, contorno firme, textura de papel, céu azul; sem sépia geral. Rio estreito em S, árvore à esquerda e luz do alto à direita. Nenhuma pessoa, fruto ou serpente nas seis imagens. O estado de plantas tem riacho mais raso/pedregoso e pequena variação de geografia: conferir essa passagem na montagem, sem considerar continuidade exata já aprovada.

**Palco e operação:** responsável Isaac. Recebe a cozinha V03-01 de Victor; Mari/detentas permanecem à mesa e a dança ocupa o palco. Referência de entrada: “Não tinha dor”; música cresce durante “Deus criou tudo perfeito”, e o verde do palco entra em “haja luz”. Ao terminar a música, retornar à cozinha antes da pergunta de Adultério e da MM-05. GO exato depende do ensaio. Não houve mudança de deixa, PDF ou mapa nesta tarefa.

**Movimento e sincronismo:** aproximações/recuos e transições pertencem à edição. Os tempos do plano local são provisórios; nenhuma geração valida alinhamento com o áudio. O script local `mm04_musica_v01.py` recebeu apenas o ajuste necessário de fallback: Q06/Q07 ausentes usam Q05 em gravura, tal como Q08 já fazia. Não foram criadas cópias falsas do jardim com nomes das figuras. O modo `estado` identifica o fallback real. Stills são conferência de enquadramento, não aprovação de movimento/áudio ou MP4 final.

**Fontes:** guia de construção, caderno MM-04 e vizinhos, D-63/D-24, Bíblia §§3/5/6, alinhamento das fontes, briefing MM-04/MM-05, roteiro Cena 3, ficha da Cena 3/PDF p. 4, inventário das 19 peças e página de Isaac. Referências visuais efetivamente usadas estão no manifesto. O arquivo local `PROMPTS-GPT-MM04-MUSICA.md` é a origem do pedido, não uma aprovação da direção.

**Conferência executada:** `estado` reconheceu Q01/Q02/Q03/Q04/Q05/Q08 e informou corretamente Q06/Q07 como ausentes com fallback Q05 em gravura. Gerados oito stills 1920 × 1080 nos instantes provisórios 0, 30, 40, 50, 80, 110, 130 e 200 s em `_isaac/work/stills/mm04m_main_*.jpg`. Inspecionados os quadros de 30 s e 110 s: enquadramento sem pessoas; o parallax apresenta pequenas emendas verticais na textura em 110 s, a revisar antes de aprovar movimento. Nenhum MP4 foi exportado nesta tarefa, portanto não há novos marcadores de vídeo ou entrega final a declarar.
