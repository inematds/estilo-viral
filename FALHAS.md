# Falhas

| data | o que quebrou | menor correção | tipo |
|---|---|---|---|
| 2026-12-23 | A medida de trocas deu 0 em um vídeo com umas 10 trocas: só via corte seco | `trocas_suaves` conta também dissolvência; teste próprio | infra |
| 2026-12-23 | Revisor pediu uma tela que já existia: a folha de quadros pulava telas de 1 s | folha sem buraco maior que ~0,9 s; teste próprio | infra |
| 2026-12-23 | `drawtext` do ffmpeg 6.1 perde uma letra por acento | texto pelo filtro `ass`; teste mede a largura | infra |
| 2026-12-23 | Pedido em EN/ES traduziu o nome das pastas do kit | nomes e valores literais, com a tradução ao lado | prompt |
