# Cena 5 · MM-11 · Luz do Mundo · estudo v01

Isaac · 28/11/2026 · executado por Codex a partir do pedido local. ImageGen integrado; 33 PNGs (oito referências completas e 25 camadas), sem substituir imagens aprovadas. Os nomes `MM11M_Qxx_*.png` foram explicitamente pedidos para o motor local; não alteram o padrão dos storyboards oficiais.

As imagens completas ficam em `_isaac/bases/`, fora desta publicação. Não são backups remotos. [Prompts efetivos e resultados](prompts-e-resultados.json) registram fontes, referências, tamanho real, SHA-256, revisões e restrições. O caderno foi preenchido antes de gerar.

| ID | Estado | Composição e camadas locais |
| --- | --- | --- |
| MM-11-Q01 | O Verbo | `MM11M_Q01_ref/fundo/meio/frente.png` |
| MM-11-Q02 | Criação | `MM11M_Q02_ref/fundo/meio/frente.png` |
| MM-11-Q03 | Trevas e feixe | `MM11M_Q03_ref/fundo/meio/frente/luz.png` |
| MM-11-Q04 | Luz nas aldeias | `MM11M_Q04_ref/fundo/luz.png`; meio/frente de Q03 |
| MM-11-Q05 | Caminho para a luz | `MM11M_Q05_ref/fundo/meio/frente.png` |
| MM-11-Q06 | Terra iluminada | `MM11M_Q06_ref/fundo/meio/frente.png` |
| MM-11-Q07 | Candeia | `MM11M_Q07_ref/fundo/meio/frente/luz.png` |
| MM-11-Q08 | Vale de manhã | `MM11M_Q08_ref/fundo/meio/luz.png`; frente de Q03 |

Entrada: fala de Mari “nos trouxe pra Luz”, recebendo MM-10-Q12; luz branca no palco. Saída: cozinha noturna à direita/preto à esquerda antes dos focos Maria/anjo e José/anjo. Sem alteração da deixa ou do PDF/mapa nesta rodada.

Acabamento D-63, gravura colorida azul-noturno/dourado/marfim. Acento #F6EBD2 e conteúdo figurativo são propostas de estudo, sem aprovação implícita por execução. D-65 não define substituto para o mundinho. Tempos do JSON local são provisórios; master, montagem, revisão artística e LED pendentes. Nenhum MP4 final nesta entrega.


## Conferência executada

Os 33 arquivos existem e tiveram SHA-256 conferido. Dimensões nativas: 1670–1672 × 941 (variação de 1–2 px na largura); sem ampliação para simular 4K. O `estado` final reconhece os oito conjuntos como composição em camadas. Foram inspecionadas oito folhas de recorte, repetindo Q02/Q05/Q07 após correção das hachuras, e nove stills da montagem em 20/40/60/75/100/130/160/190/217 s, tempos provisórios.

A detecção automática por borda tratava algumas camadas verdes como opacas. Foram definidos os modos `opaca/chroma/screen` no JSON local, com backup e comparação que confirmou alteração somente desses campos. Script, tempos, áudio e cartelas preservados. Estrela/sol indevidos nas camadas da Terra e silhuetas sem hachura foram corrigidos com ImageGen; tentativas anteriores preservadas localmente e no histórico do manifesto.

As luzes e as pessoas pequenas podem não ter pontos suficientes para SIFT; dimensões diferentes também fazem o motor pular o alinhamento automático. As folhas foram conferidas visualmente, sem prometer registro pixel a pixel. Conferir em movimento as passagens, os planos compartilhados e o feixe de Q03 atrás das palavras antes de fechar a peça. O sol de Q08 é lateral, conforme a proposta. Os stills incluem cartelas e efeitos do código existente; as 33 bases não têm texto. Logs e imagens de QA em `_isaac/work/`; sem novo MP4 ou sincronismo aprovado.
