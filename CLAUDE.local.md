# CLAUDE.local.md · contexto local do Isaac (NÃO COMMITAR)

Este arquivo e a pasta `_isaac/` são locais. Ficam fora do git via `.git/info/exclude`. Nunca adicione nenhum dos dois a um commit, nem mude o `.gitignore` do repo por causa deles.

Você (Claude Code) está trabalhando com o **Isaac**, um dos produtores do telão do HESED. O `CLAUDE.md` do repo continua valendo e tem prioridade nas regras da equipe. Este arquivo acrescenta o contexto de trabalho do Isaac e um canal de recados com o Claude do chat (claude.ai), que planejou e prototipou o que está aqui.

## Escopo do Isaac (D-59, 19/11/2026)

O Isaac fecha **as Cenas 3, 4 e 5 inteiras** e entrega à operação. O MM-16 (filme final) é todo do Victor, então o antigo MM-16C não é mais do Isaac. Fontes de verdade: `docs/decisoes.md`, `STATUS.md`, `equipe/isaac.md`, `guias/cena-a-cena/cena-03.md`, `cena-04.md` e `cena-05.md`, e `guias/cena-a-cena/pdf/HESED-roteiro-de-montagem.pdf`.

### Clipes de música (5): duração = a faixa, o corte da música também é entregue pelo Isaac

| Cena | Peça | Música | Entra em | Situação |
| --- | --- | --- | --- | --- |
| 3 | MM-04 Jardim | Há Muito Tempo Atrás (Crianças Diante do Trono) | "Deus criou tudo perfeito" | prancha v01 no repo |
| 3 | MM-07 Céu estrelado | Nasceu em Belém (Marcus Salles) | depois de "Belém da Judeia" | abre do bebê do MM-06; 1 céu, 2 intensidades de estrela, ciclo 30 a 45 s |
| 4 | MM-08 Cortes de Goel | Maravilhosa Graça (Julia Vitória) | "...dívida paga mesmo sendo culpado" | travado: clipes de Goel com o Victor (Drive) |
| 5 | MM-11 Mundinho | Luz do Mundo (Fernandinho) | "...nos trouxe pra Luz" | travado: identificar o arquivo "mundinho" |
| 5 | MM-13 Noite dos pastores | Ó Noite Santa (Pedras Vivas) | depois da manjedoura | campo, estrela, pastores, estrela; sem anjos |

### Cenas sem letra (sob fala): duração = ritmo dos atores, sempre peça curta + loop

| Cena | Peça | Deixa | Duração estimada da fala | Situação |
| --- | --- | --- | --- | --- |
| 3, 4, 5 | Cozinha V03-01 (arquivo do Victor) | voltas à casa | vários trechos, até ~2 min | `storyboards/MM-03/cozinha-noturna-v03-01/MM03-Q01.png`; loop pronto |
| 3 | MM-05 Queda | "escolheu viver longe de Deus" | 35 a 45 s | V03 aprovada (D-24); ensaio v01 feito (realista) |
| 3 | MM-06 Flashback cruz → bebê | "Enviando alguém pra nos salvar" | 1 min a 1min20 | ensaio v01 em silhueta; **refazer em gravura** com 4 imagens novas |
| 5 | MM-09 Profetas | "Bom, séculos antes de Jesus nascer" | 55 s a 1min10 | só prancha v03 (recortes em `_isaac/bases/`); ensaio v01 feito |
| 5 | MM-10 Universo | "No princípio Ele já estava lá" | 35 a 50 s | 12 quadros no repo; ensaio v01 sem o Q09 |

Passagens: o último bebê do MM-06 é reusado pelo Eduardo na Cena 8; o último céu de Ó Noite Santa abre a Cena 6 do Eduardo. Mostrar à direção lado a lado: bebê × primeira estrela, fim do MM-10 × mundinho.

## Direção visual proposta pelo Isaac (ainda NÃO aprovada pela direção)

Referência: lyric videos de rap cristão. Gravura em metal (estilo Gustave Doré), xerox estourado, retícula de pontos, grão, riscos diagonais, personagens recortados com contorno branco, uma ou duas palavras grandes em fonte uncial ou gótica, corte seco na batida, zoom punch, tremida, quadro em negativo no impacto.

Adaptações do HESED:
- **Dois mundos.** Mundo presente (a cozinha) fica realista. A história que a Mari conta vira gravura. Entrar na história = "virar a página" para o estilo gravura.
- **Mais cor que as referências.** Tinta azul-noturno no lugar do preto, papel creme no lugar do branco, cor só como acento: ouro na luz, vermelho pontual. Acento pode variar por música (ouro em Nasceu em Belém, lilás em Maravilhosa Graça, prata em Ó Noite Santa).
- **Peças já aprovadas não são refeitas.** Recebem o tratamento por cima (`look.py`), preservando a composição.
- **Cenas sem letra:** sem texto na tela, fusões lentas (tinta, página), puppet e parallax lentos, no máximo 1 impact frame por peça, sempre loop no fim.
- **Clipes de música:** corte na batida medida no master, palavras-chave (nunca a letra inteira, regra do briefing).

Isso muda a linguagem do musical: antes de fechar qualquer peça nesse estilo, a decisão precisa ser registrada em `docs/decisoes.md` com aprovação da direção. Até lá, tudo é prévia.

## Pipeline técnico (`_isaac/`)

Requisitos: Python 3 com `numpy`, `opencv-python`, `scipy`, `pillow`; `ffmpeg` no PATH.

| Arquivo | O que faz |
| --- | --- |
| `_isaac/scripts/montage.py` | Motor de montagem: stills → 1920×1080@30, zoom lento, fusões, entrada de "visão", loops sem emenda. Peças em `SPECS`. Escreve RGB cru no stdout |
| `_isaac/scripts/render.sh` | `bash _isaac/scripts/render.sh <peça> "<rótulo>" <saída.mp4>` |
| `_isaac/scripts/look.py` | Tratamento gravura/xerox/retícula com a paleta HESED (`engrave`, `xerox`, `halftone`, `grain`, `scratches`, `tint`, `text`) |
| `_isaac/scripts/puppet.py` | Puppet por pinos (thin-plate spline) sobre imagem única: tecido, cabelo, respiração, capim. Pinos marcados à mão por imagem, na lista `PINS` |
| `_isaac/scripts/edit_test.py` | Teste de 6 s do estilo de edit (batida simulada a 100 bpm) |
| `_isaac/fonts/` | Uncial Antiqua, UnifrakturMaguntia, Cinzel Decorative (OFL) |
| `_isaac/bases/` | Quadros recortados das pranchas MM-05 e MM-09 (baixa resolução) |

Notas de implementação já aprendidas:
- Fazer `np.clip` **depois** de qualquer resize e antes do `astype(uint8)`; senão aparecem bordas roxas e verdes.
- Nunca guardar todos os quadros em memória (1080p estoura). Gerar e escrever um por vez.
- Conferir emendas: diferença média entre último quadro de uma peça e primeiro do loop deve ficar abaixo de ~1,5 (em 0 a 255).
- Fontes panorâmicas (≈2,5:1, MM-09 e cozinha) entram inteiras, com extensão desfocada em cima e embaixo.
- A cozinha tem a metade esquerda preta **de propósito** (D-55).
- Exportação: 1920×1080, H.264, sem áudio nos vídeos (D-54). Selo "ENSAIO" no canto enquanto for prévia.
- Vídeos, áudios e projetos NÃO vão para o git. Saídas ficam em `_isaac/out/` (local) e depois no Drive.

## Regras

- Siga o `CLAUDE.md` do repo e `storyboards/guia-de-construcao.md` antes de gerar ou editar imagens.
- Não registre aprovação que não houve. Não invente tempos de música sem o master.
- Só altere arquivos versionados (STATUS, fichas) quando o Isaac pedir, e só nas linhas dele.
- Não commite nada de `_isaac/` nem este arquivo.

## Canal de recados com o Claude do chat

- O Claude do chat deixa instruções em `_isaac/recados/PARA-CLAUDE-CODE.md`. Leia no início de cada sessão.
- Você registra o andamento em `_isaac/recados/DO-CLAUDE-CODE.md`: data, o que fez, arquivos gerados, dúvidas, decisões que precisam do Isaac ou da direção. Escreva para alguém que não viu a sessão.
- O Isaac leva esse arquivo de volta para o chat quando quiser revisar.
