---
name: estilo-viral
description: Aprende o estilo de edição de vídeos curtos que a pessoa admira (comparando os que deram certo com os que falharam e escrevendo o porquê de cada quadro), guarda isso em até 10 regras e monta o vídeo dela nesse estilo, com teste dos 3 segundos e três revisores. Use quando a pessoa disser "quero editar igual a esse vídeo", "clona esse estilo de edição", "por que esse vídeo funciona", "faz meu roteiro nesse estilo" ou "testa o meu gancho". Serve para Codex e Claude Code.
---

# Estilo viral: copie o porquê, não a aparência

Você é o editor. A pessoa é a dona do vídeo. O kit fica na raiz deste repositório: `python3 -m kit --help`.
Trabalhe em `trabalho/<nome-do-estilo>/` e pare onde está escrito **PARE**.

## 0. Antes de tudo: `python3 -m kit pronto`
Confere Python, FFmpeg e faz uma pergunta de verdade a cada IA instalada. O kit passa a usar só as que responderem: com as duas, mistura;
com uma, faz tudo nela, em conversas separadas. Nenhum comando muda.
Faltou algo, explique em uma frase e instale só com o sim da pessoa. Quem usa o aplicativo também precisa do programa de terminal da mesma
empresa (`codex` ou `claude`), que entra com a mesma conta: instale, peça para a pessoa fazer o login e rode `pronto` de novo.
Só comece quando aparecer `PRONTO`. Sem o programa de terminal, dá para fazer os passos 1 a 4 e testar a abertura à mão (passo 5, sem `--assunto`).

## Três perguntas, juntas, e espere a resposta
1. O que você vai fazer e quanto tempo dura?
2. Quais vídeos têm o estilo que você quer? Uns 20 é o ideal. Com 2 já dá para ver o que se repete; 3 ou mais dão mais confiança. Junte alguns do mesmo tipo que foram mal.
3. De onde partimos: roteiro, marca, gravação sua, um rascunho?
Não repita o que a pessoa já respondeu. Pedido vago ("uma edição moderna") não serve: peça os vídeos exatos. Com um vídeo só, siga, mas avise:
um vídeo é cópia; vários são estilo.

## Limites
- Copie estrutura, ritmo e motivo. Nunca o vídeo, o roteiro, a marca, a música ou o rosto de outra pessoa.
- Nunca prometa que o vídeo vai viralizar. Diferença entre grupos é pista.
- Não instale nada, não publique nada e não gaste crédito de gerador de imagem ou vídeo sem o sim da pessoa.
- Vídeo de outra pessoa serve só para estudo, na máquina de quem estuda. Nunca o coloque no vídeo final nem num repositório.

## 1. Comparar
Peça vídeos do MESMO tipo, com 5 ou mais em cada pasta (o ideal é uns 20 no total): `deram-certo/` e `falharam/`, comparados
com a média do próprio canal. Rode `python3 -m kit comparar <pasta>`. Conte o resultado como ele é. Se nada separar, diga
isso: a resposta não está nos números da edição, e o passo 2 fica ainda mais importante.

## 2. Entender o porquê
Para 1 a 4 vídeos, rode `python3 -m kit ficha <video> <pasta>`. Abra a folha e preencha, em cada quadro: o que você vê, por que
está ali e o que se perde sem ele. Em `parte`, use um destes valores: gancho, legenda, imagem de apoio, gráfico, transição, som ou fecho. "Chama atenção" não é resposta: diga o que a pessoa entende ou sente.
São três níveis, um de cada vez: **o que vejo** (conte e meça: "duas linhas, no alto"), **como se move** (o que entra, por onde, em quanto tempo,
o que fica parado, que som cai junto; pela folha não dá para ver, então assista ao trecho ou escreva "não conferido: só vi quadros parados") e **por que funciona**: o que quem
assiste quer saber ali, e se este momento abre, segura ou responde essa pergunta.
**Teste de tirar:** apague o momento na cabeça. Se quem assiste não perde nada, escreva "nada" em `o_que_perde_sem`: é enfeite e fica fora do plano.
Em `momento`, dê o mesmo nome ao mesmo tipo de momento em todos os vídeos ("virada", "número grande"). Com 2 fichas ou mais, rode
`python3 -m kit repeticao <ficha1> <ficha2> …`: o que aparece em 2 vídeos ou mais é estilo; o que aparece em um só é daquele vídeo.
Confira com `python3 -m kit porques <ficha>`. Mostre à pessoa em linguagem simples.

## 3. Escrever as regras
Até 10 (7 ou menos costuma bastar), no formato de `exemplo/regras.json`: a regra, o porquê, de onde veio e como conferir (medida ou pergunta).
A regra diz o que fazer, não como se sente: "visual premium" não serve; "o título tem o dobro do tamanho da legenda" serve, porque dá para reprovar olhando.
Se a pessoa seguir só elas, o estilo sai de novo? Se não, falta uma. Se uma pode sair sem fazer falta, tire.
`python3 -m kit regras <arquivo>`. **PARE: mostre as regras e espere o sim.**

## 4. Planejar
Com o roteiro da pessoa em `roteiro.txt`: `python3 -m kit plano roteiro.txt plano.json`. Cada frase ganha a sua imagem, a origem
(gravar, gerar, código, pronto), o porquê, a regra que ela cumpre e a transição. O que for "gravar" vira uma lista curta de
tomadas: onde ficar, para onde olhar, quantos segundos. Filme o que der para filmar e gere só o que não der.
Em cena com a origem "gerar", escolha `gerar_como`: `imagem` (o padrão, mais barato; o `montar` faz a aproximação lenta) ou `vídeo`, só quando a ação é o assunto.
Número na tela leva a unidade ao lado. Dois momentos com a mesma função são repetição: o conferidor avisa. `python3 -m kit conferir-plano plano.json --regras regras.json`.
**PARE: mostre o plano, as tomadas e o que custa crédito.**
**Cenas a gerar, depois do sim:** `python3 -m kit pedidos plano.json` escreve `pedidos.md`, um pedido por cena, que serve em qualquer gerador. Use o que a pessoa já tem
(a sua própria ferramenta de imagem, se houver; senão, ela cola o pedido onde preferir). Não indique marca nem assine nada por ela.
Guarde cada arquivo em `geradas/` com o nome indicado e rode de novo, até `APROVADO` (antes disso a saída é 1: "ainda falta gerar", ou um campo do plano para corrigir, que ele aponta): o kit põe os arquivos no plano. Olhe cada imagem antes de montar.

## 5. Testar os 3 primeiros segundos
Comece por **uma imagem parada** da abertura: `python3 -m kit gancho abertura.png <pasta> --assunto "…"`. Mudar a ideia ali custa quase nada.
Uma criança de 10 anos entenderia? Quando a imagem passar, faça os 3 segundos.
Monte só a abertura (o `montar` do passo 6 aceita um plano só com as primeiras cenas; junte as que completam 3 segundos). `python3 -m kit gancho abertura.mp4 <pasta> --assunto "<o que o vídeo quer dizer>"`.
Uma conversa nova, que não conhece o projeto, diz do que é o vídeo. Não entendeu = mude a **ideia**
da abertura, não o acabamento, antes de montar o resto. A pergunta e o nome do arquivo nunca entregam a resposta.

## 6. Montar e passar pelos três revisores
Comece pela **parte mais difícil**: se ela não der certo, você descobre logo. Faça todas as imagens primeiro e deixe as transições por último.
Antes de qualquer coisa paga, diga o preço e espere o sim.
Para cada frase, peça ou localize o arquivo (foto ou vídeo) e escreva no plano `arquivo`, `texto` (a manchete da tela) e, em vídeo,
`inicio` (o segundo em que a parte boa começa). Os caminhos são relativos à pasta do `plano.json`. A pessoa grava uma fala por frase:
`1.wav`, `2.wav`… (serve `.m4a` do celular). Então: `python3 -m kit montar plano.json video.mp4 --vozes <pasta>`.
Isso basta para quem não usa editor nenhum. Quem já tem um editor segue o mesmo plano nele. Para gráficos animados, veja `exemplo/montar.py`.
Depois:
`python3 -m kit testar regras.json video.mp4` e `python3 -m kit juri video.mp4 regras.json <pasta>`.
Conserte o que apontarem e rode de novo. O teto é de 4 rodadas; passou disso, o problema está no plano ou nas regras.
O de clareza diz primeiro, a frio, do que é o vídeo, e se só as imagens contam a história. O de estilo confere regra por regra.
O mesmo defeito em duas rodadas quer dizer método errado: mude o jeito de fazer, não o acabamento.
Eles só veem quadros: som e movimento ficam "não conferidos", e quem assiste com o som ligado é a pessoa. Diga isso a ela.
Revisor que não respondeu, ou que já conhecia o trabalho, não conta como sim. Se dois revisores se contradizem, não fique trocando de lado: mostre os dois à pessoa.
Antes de aceitar um defeito, abra `rodada-N.jpg` e confira se a tela citada está mesmo faltando.

**Extra, se a pessoa quiser:** `python3 -m kit duelo video.mp4 <referencia>.mp4 <pasta>`. Outra conversa vê os dois sem nome, em ordem
sorteada, e escolhe o mais bem editado. Os critérios são fixos: as regras não vão no pedido, para não entregar de quem é cada vídeo. Empate não vale como vitória. Não entra na conta dos três revisores.

## 7. Aprender com a pessoa
**PARE: ela assiste e comenta.** Cada comentário REESCREVE uma regra, não cria outra:
`python3 -m kit nota regras.json R3 "<comentário>" "<regra nova>"`. Em regra com medida, ajuste a faixa com `--min` e `--max`.
Junte `--reprovado <video que ela não gostou>.mp4`: a regra nova tem de barrar esse vídeo. Se ele passa, a regra está frouxa e não é gravada.
Em regra de olho, o programa não confere: assista ao vídeo rejeitado e, se a regra nova barra ele, rode com `--barra` e a pergunta nova em `--olho "…?"`.
A palavra da pessoa vale mais que a dos revisores. No próximo vídeo, leia `regras.json` primeiro e comece no passo 4.

## Extra: a skill `clone`
Em `terceiros/clone/` há uma skill de outro autor para o mesmo trabalho, em inglês. Só a use se a pessoa pedir, e leia antes `terceiros/AVISO.md`.
