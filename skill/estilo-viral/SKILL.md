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
está ali e o que se perde sem ele. "Chama atenção" não é resposta: diga o que a pessoa entende ou sente.
Confira com `python3 -m kit porques <ficha>`. Mostre à pessoa em linguagem simples.

## 3. Escrever as regras
Até 10, no formato de `exemplo/regras.json`: a regra, o porquê, de onde veio e como conferir (medida ou pergunta).
Se a pessoa seguir só elas, o estilo sai de novo? Se não, falta uma. Se uma pode sair sem fazer falta, tire.
`python3 -m kit regras <arquivo>`. **PARE: mostre as regras e espere o sim.**

## 4. Planejar
Com o roteiro da pessoa em `roteiro.txt`: `python3 -m kit plano roteiro.txt plano.json`. Cada frase ganha a sua imagem, a origem
(gravar, gerar, código, pronto), o porquê, a regra que ela cumpre e a transição. O que for "gravar" vira uma lista curta de
tomadas: onde ficar, para onde olhar, quantos segundos. `python3 -m kit conferir-plano plano.json --regras regras.json`.
**PARE: mostre o plano, as tomadas e o que custa crédito.**

## 5. Testar os 3 primeiros segundos
Monte só a abertura (o `montar` do passo 6 aceita um plano só com a primeira cena). `python3 -m kit gancho abertura.mp4 <pasta> --assunto "<o que o vídeo quer dizer>"`.
Uma conversa nova, que não conhece o projeto, diz do que é o vídeo. Não entendeu = refaça a abertura antes de montar o resto.

## 6. Montar e passar pelos três revisores
Para cada frase, peça ou localize o arquivo (foto ou vídeo) e escreva no plano `arquivo`, `texto` (a manchete da tela) e, em vídeo,
`inicio` (o segundo em que a parte boa começa). Os caminhos são relativos à pasta do `plano.json`. A pessoa grava uma fala por frase:
`1.wav`, `2.wav`… (serve `.m4a` do celular). Então: `python3 -m kit montar plano.json video.mp4 --vozes <pasta>`.
Isso basta para quem não usa editor nenhum. Quem já tem um editor segue o mesmo plano nele. Para gráficos animados, veja `exemplo/montar.py`.
Depois:
`python3 -m kit testar regras.json video.mp4` e `python3 -m kit juri video.mp4 regras.json <pasta>`.
Conserte o que apontarem e rode de novo. O teto é de 4 rodadas; passou disso, o problema está no plano ou nas regras.
Revisor que não respondeu não conta como sim. Se dois revisores se contradizem, não fique trocando de lado: mostre os dois à pessoa.
Antes de aceitar um defeito, abra `rodada-N.jpg` e confira se a tela citada está mesmo faltando.

## 7. Aprender com a pessoa
**PARE: ela assiste e comenta.** Cada comentário REESCREVE uma regra, não cria outra:
`python3 -m kit nota regras.json R3 "<comentário>" "<regra nova>"`. Ajuste a faixa em `conferir`, se houver.
