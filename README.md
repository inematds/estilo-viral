# Estilo Viral: copie o porquê, não a aparência

[![Estilo Viral](guia/assets/banner.jpg)](https://inematds.github.io/estilo-viral/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

📖 Guia de uso: **https://inematds.github.io/estilo-viral/guia/** · 🛠️ [Construir do zero (PLAYBOOK)](PLAYBOOK.md)

🎬 Vídeo: [Copiou a edição e não funcionou? Copie o motivo de cada imagem com o Estilo Viral](https://www.youtube.com/watch?v=RI-WfXVd7yA) (3 min 30 s)

## O que é

Você copiou os cortes, as letras e as cores de um vídeo que bombou, e o seu não andou. O Estilo Viral é um kit gratuito
para quem faz vídeo curto e usa o Codex ou o Claude Code (IAs que trabalham dentro do seu computador). Ele compara vídeos
que deram certo com vídeos que falharam, faz a IA escrever por que cada imagem está ali, guarda o estilo em até 10 regras e
monta o plano do seu vídeo, com uma imagem por frase. Antes de publicar, um leitor que não conhece o projeto vê só os 3
primeiros segundos, e três revisores olham o vídeo inteiro. Precisa de Python, FFmpeg e da assinatura de uma das duas IAs.

## Comece pedindo à IA

```
Leia o repositório https://github.com/inematds/estilo-viral (o README e a skill em skill/estilo-viral/SKILL.md).
Me explique em linguagem simples o que ele faz e o que ele não promete. Não instale nem mude nada antes do meu sim.
Com o meu sim: baixe o kit, rode os testes, crie as pastas deram-certo e falharam e me guie passo a passo.
Copie o motivo e a estrutura, nunca a cena, a marca ou o rosto de outra pessoa. Não publique nada sem me perguntar.
```

## O que não prometemos

- Que o vídeo vai viralizar. Assunto, título, dia e sorte pesam muito.
- Baixar vídeo de outra pessoa. Você entrega arquivos que pode usar, e eles ficam fora do repositório (`trabalho/`).
- Filmar ou gerar cenas sozinho. O kit monta com as fotos, os vídeos e a voz que você entregar. O plano diz o que falta e o `pedidos` escreve o texto para você colar em um gerador. Testamos uma imagem feita no Codex, do pedido à montagem; gerador de vídeo **ainda não foi testado** neste kit.

## Quanto custa

O guia e o kit são gratuitos. Você precisa ter assinatura paga do Codex ou do Claude Code (basta uma; confira o preço no site oficial). O kit não cobra por uso: a IA gasta o limite do seu plano. Só há custo extra se você gerar cenas em um serviço pago.

- **🧠 IA:** Escreve os porquês, as regras e o plano. Também faz o teste dos 3 segundos e o papel dos três revisores. Tudo gasta o limite do seu plano.
- **⚙️ Programa, sem IA:** Mede e compara vídeos, tira quadros, confere regras e plano, escreve os pedidos de cena e monta o vídeo. Roda no seu computador, sem gastar IA.
- **🔌 Serviço externo:** O kit não chama nenhuma API paga. Se faltar uma cena, você leva o pedido ao gerador que quiser. Ele pode cobrar, e a conta é sua.

## O que vem no kit

Este kit serve para descobrir por que a edição de um vídeo curto funciona e usar esse estilo no seu, com regras claras e testes antes de publicar. Para isso, você recebe:

**As peças principais**

- **[Comparador de vídeos](kit/comparar.py)**: mede 13 pontos da edição e mostra o que muda entre os vídeos que deram certo e os que falharam. É pista, não prova.
- **[Ficha dos porquês](kit/quadros.py)**: tira quadros do vídeo, cria a ficha que a IA preenche e separa o que se repete em 2 vídeos ou mais.
- **[Regras do estilo](kit/regras.py)**: confere até 10 regras, mede o seu vídeo contra elas e troca uma regra quando você comenta.
- **[Plano e pedidos de cena](kit/plano.py)**: separa o roteiro em frases, cobra uma imagem para cada uma e escreve o pedido das cenas a gerar.
- **[Teste dos 3 segundos](kit/gancho.py)**: mostra só a abertura a uma IA que não conhece o projeto e diz se ela entendeu o assunto.
- **[Montador de vídeo](kit/montar.py)**: junta suas fotos, vídeos e voz num vídeo em pé, com manchete e legenda. Sem voz, sai uma prévia muda.
- **[Três revisores de IA](kit/juri.py)**: julga clareza, ritmo e estilo por quadros parados, em até 4 rodadas. Som e movimento ficam para você conferir.

**O que vem junto**

- **[Instruções para a sua IA](skill/estilo-viral/SKILL.md)**: guia o Codex ou o Claude Code em cada etapa e manda parar para esperar o seu sim.
- **[Playbook com pedidos prontos](PLAYBOOK.md)**: ensina o caminho da pasta vazia ao vídeo, com textos para colar na IA e consertos para erros comuns.
- **[Exemplo completo](exemplo/)**: mostra um caso real, com comparação, regras, plano, imagens, voz e as notas dos revisores, que não chegaram a um acordo.
- **[Duelo às cegas](kit/duelo.py)**: compara os quadros do seu vídeo com os da referência, sem nomes e em ordem sorteada, e aponta a maior falha.
- **[Conferência do computador](kit/pronto.py)**: confere o Python, o FFmpeg (programa que abre vídeos) e se a sua IA responde, e diz o que falta.

---

## Instalação técnica

**Precisa:** Python 3.10+, FFmpeg (com `ffprobe`) e o `codex` ou o `claude` de terminal, já com login da assinatura (o aplicativo sozinho não basta). O `kit/` usa só a biblioteca
padrão. O exemplo (`exemplo/montar.py`) usa também o Pillow. Testado em Linux, com Python 3.12, em 23/12/2026.

```bash
git clone https://github.com/inematds/estilo-viral && cd estilo-viral
python3 -m unittest        # testes com vídeo sintético; a IA é simulada e não gasta cota
python3 -m kit pronto      # confere Python, FFmpeg e se a sua IA responde (1 pergunta curta a cada uma)
python3 -m kit --help
```

Skill no Claude Code: copie `skill/estilo-viral/` para `.claude/skills/` do projeto. No Codex: para `~/.agents/skills/`.
Rode os comandos a partir da raiz deste repositório.

## O processo, do início ao fim

🧠 você · ⚙️ programa · 🤖 Codex ou Claude Code

| # | passo | comando | quem |
|---|---|---|---|
| 1 | Comparar os dois grupos (5 ou mais vídeos em cada) | `python3 -m kit comparar <pasta com deram-certo/ e falharam/>` | 🧠⚙️ |
| 2 | Folha de quadros e ficha; escrever e conferir os porquês | `python3 -m kit ficha trabalho/refs/deram-certo/referencia.mp4 trabalho/ficha` → `python3 -m kit porques trabalho/ficha/referencia-porques.json`; com 2 fichas ou mais, `python3 -m kit repeticao trabalho/ficha/*-porques.json` | ⚙️🤖 |
| 3 | Escrever até 10 regras e aprovar | `python3 -m kit regras regras.json` | 🤖🧠 |
| 4 | Roteiro vira plano, uma imagem por frase | `python3 -m kit plano roteiro.txt plano.json` → `python3 -m kit conferir-plano plano.json --regras regras.json` → `python3 -m kit pedidos plano.json` | 🤖🧠 |
| 5 | Teste dos 3 primeiros segundos (antes, se quiser, só uma imagem parada: `abertura.png`) | `python3 -m kit gancho abertura.mp4 trabalho/gancho --assunto "o que o vídeo quer dizer"` | 🤖 |
| 6 | Montar com as suas fotos, vídeos e voz; medir contra as regras; passar pelos três revisores | `python3 -m kit montar plano.json video.mp4 --vozes <pasta>` → `python3 -m kit testar regras.json video.mp4` → `python3 -m kit juri video.mp4 regras.json trabalho/juri` | 🤖⚙️ |
| 7 | Assistir e comentar; o comentário reescreve a regra | `python3 -m kit nota regras.json R3 "<comentário>" "<regra nova>" --reprovado video.mp4` | 🧠⚙️ |

Saídas: `0` aprovado · `1` reprovado · `2` a IA não respondeu (não vale como aprovação) · `3` chegou ao teto de 4 rodadas.

- **Só tem uma das IAs?** O `pronto` descobre quais respondem pela sua assinatura, e o kit faz tudo com elas, em conversas separadas. Para escolher: `--leitor` no `gancho` e
  `--motores` no `juri` (ordem: clareza, ritmo, estilo).
- **Montar:** cada cena do plano aponta um `arquivo` (foto ou vídeo), um `texto` para a tela e, em vídeo, o `inicio`. As vozes são
  `1.wav`, `2.wav`… (ou `.m4a`), uma por frase. Sem `--vozes`, sai uma prévia muda.
- **Gerar com a IA que você quiser:** em cada cena com a origem `gerar`, ponha `gerar_como` como `imagem` (o padrão) ou `vídeo`. `python3 -m kit pedidos plano.json` escreve um pedido por cena em `pedidos.md`, na pasta do plano, sem depender de marca nenhuma. Gere onde preferir, guarde em `geradas/`, na mesma pasta, com o nome indicado e rode de novo: o kit põe os arquivos no plano. Ele não chama gerador nem gasta crédito.
- **O que se repete é estilo:** `repeticao` separa os momentos que aparecem em 2 vídeos ou mais dos que são de um vídeo só.
- **Regra que barra de verdade:** com `--reprovado`, o `nota` mede o vídeo que você rejeitou. Se ele passa na regra nova, ela está frouxa e não é
  gravada; aperte com `--min` e `--max`. Em regra de olho, você assiste e confirma com `--barra` e a pergunta nova em `--olho`.
- **Duelo cego (extra):** `python3 -m kit duelo video.mp4 trabalho/refs/deram-certo/referencia.mp4 trabalho/duelo` mostra os dois vídeos sem nome e em ordem
  sorteada. Empate não vale como vitória, e o resultado não entra na conta dos três revisores.
- **O que os revisores não veem:** eles olham quadros parados. Som e movimento saem como "não conferidos": assista com o som ligado.
- **Outra skill para o mesmo trabalho (extra):** em [terceiros/clone](terceiros/clone) está a `clone`, de Jack Roberts, como ele a distribui. Ela faz um quadro branco com os momentos do vídeo e roda críticos separados. É em inglês, precisa de `numpy` e `Pillow`, e o kit funciona sem ela. Crédito e cuidados em [terceiros/AVISO.md](terceiros/AVISO.md).
- **Trocar o modelo:** `ESTILO_CODEX_MODELO` e `ESTILO_CLAUDE_MODELO`. Sem elas, vale o padrão do programa.
- **Assinatura, não API:** o kit tira as chaves de API do ambiente antes de chamar o `codex` e o `claude`.
- `python3 -m kit medidas` lista as 13 medidas que uma regra pode usar.

## O exemplo (medido em 23/12/2026)

- **Amostra:** 42 Shorts do canal INEMA FTD com 4 dias ou mais no ar; os 10 mais vistos (59 a 1.006 visualizações) contra os 10
  menos vistos (0 a 8). **Nenhuma das 13 medidas separou os grupos** ([tabela](exemplo/comparacao.md)). Trocas de imagem por
  minuto: 9,7 nos mais vistos e 12,9 nos menos vistos. É pouca amostra e um canal só: serve para mostrar o método.
- **Estilo:** o do Short mais visto da amostra, em [11 quadros com porquê](exemplo/porques.json) e [8 regras](exemplo/regras.json).
- **Vídeo novo no estilo:** [roteiro](exemplo/roteiro.txt), [plano](exemplo/plano.json) e [resultado](guia/assets/exemplo.mp4),
  montado em código por `exemplo/montar.py`, com imagens do Codex e voz local.
- **3 primeiros segundos:** o Codex e o Claude, em conversas novas, entenderam do que se trata nas quatro versões ([respostas](exemplo/revisao/)).
- **Três revisores:** foram as 4 rodadas do teto, **sem unanimidade**. O de ritmo (Claude) disse sim em todas; o de clareza e o de
  estilo (Codex) disseram não em todas, com notas entre 6 e 7,5. As críticas melhoraram o vídeo (celulares vazios, número demais na
  tela, exemplo abstrato), mas no fim uma contradisse a outra: a rodada 2 pediu um número por vez e a 4 pediu os dois juntos.
  Por isso o teto existe: dali em diante quem decide é uma pessoa. A versão publicada é a da 4ª rodada ([votos](exemplo/revisao/))
- **Para refazer o vídeo:** `python3 exemplo/montar.py exemplo/imagens exemplo/voz trabalho/exemplo.mp4`

## O que mudou

- **1.2.0 (23/12/2026):** `pedidos` escreve o texto de cada cena a gerar, para qualquer gerador de imagem ou vídeo; a skill `clone` vem junto, com crédito ao autor; `juri`, `nota`, `gancho` e `repeticao` recusam resposta incompleta. O `repeticao` pede fichas com `id`: as da 1.0 não têm.
- **1.1.0 (23/12/2026):** ficha com "como se move" e teste de tirar; `repeticao`; `duelo`; `nota --reprovado`; `gancho` aceita imagem parada; o revisor
  de estilo confere regra por regra; pedidos prontos por etapa no [PLAYBOOK](PLAYBOOK.md). As fichas e regras da 1.0 continuam valendo. O exemplo é da 1.0.
- **1.0.0 (23/12/2026):** primeira versão.

## Kits que combinam

[Estilo em Skill](https://github.com/inematds/estilo-em-skill) (vídeo ilustrado em um estilo fixo) ·
[Teste dos 3 Segundos](https://github.com/inematds/teste-3-segundos) (um estranho entende a sua capa, página ou texto?) ·
[Editor de Reels](https://github.com/inematds/editor-de-reels) (limpar e finalizar a sua gravação) ·
[Claude edita seu vídeo](https://github.com/inematds/claude-edita-seu-video) (edição de vídeo gravado).

Grátis no [INEMA.CLUB](https://inema.club). Licença MIT para o que é do INEMA; a pasta `terceiros/` é de outro autor (veja o [aviso](terceiros/AVISO.md)).
