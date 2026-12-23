# Falhas

| data | o que quebrou | menor correção | tipo |
|---|---|---|---|
| 2026-12-23 | `pedidos` dizia APROVADO com arquivo apagado, ou com foto em cena de vídeo | confere existência e tipo de todo arquivo do plano; teste próprio | infra |
| 2026-12-23 | Duas chaves iguais no JSON do revisor: a segunda apagava o "falha" da primeira | `object_pairs_hook` recusa chave repetida; teste próprio | infra |
| 2026-12-23 | Abertura de 2,96 s passava como 3 s, e a folha podia sair com 3 de 4 quadros | duração pela faixa de imagem, sem arredondar; os 4 quadros são obrigatórios | infra |
| 2026-12-23 | Voto sem resposta sobre "já conhecia", sem conferir regra nenhuma, ou juiz com JSON vazio, valia como decisão | falta de resposta = voto inválido (saída 2); testes próprios | prompt |
| 2026-12-23 | `nota` gravava regra que o próprio conferidor reprova, e regra de olho sem conferência | valida antes de gravar; regra de olho exige `--barra` | infra |
| 2026-12-23 | A retradução inteira do README e do PLAYBOOK perdeu consertos já revisados | regras no pedido do tradutor e conferência dos valores exatos | prompt |
| 2026-12-23 | Revisor respondeu que "já conhecia" o vídeo e perdeu o voto: contou as regras e medidas do próprio pedido | a pergunta diz que o que está no pedido não conta | prompt |
| 2026-12-23 | A medida de trocas deu 0 em um vídeo com umas 10 trocas: só via corte seco | `trocas_suaves` conta também dissolvência; teste próprio | infra |
| 2026-12-23 | Revisor pediu uma tela que já existia: a folha de quadros pulava telas de 1 s | folha sem buraco maior que ~0,9 s; teste próprio | infra |
| 2026-12-23 | `drawtext` do ffmpeg 6.1 perde uma letra por acento | texto pelo filtro `ass`; teste mede a largura | infra |
| 2026-12-23 | Pedido em EN/ES traduziu o nome das pastas do kit | nomes e valores literais, com a tradução ao lado | prompt |
