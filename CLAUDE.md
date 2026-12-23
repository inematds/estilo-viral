# estilo-viral
Kit que aprende o estilo de edição de um vídeo curto e o porquê dele. Comece pela skill em `skill/estilo-viral/SKILL.md`.
- Testes: `python3 -m unittest` (não gastam cota; a IA é simulada).
- Só biblioteca padrão do Python + ffmpeg no `kit/`. Pillow só no `exemplo/montar.py`.
- Codex e Claude Code pela assinatura; o kit tira as chaves de API do ambiente antes de chamar.
- `trabalho/` fica fora do git: vídeo de outra pessoa nunca entra no repositório.
- Não ajustar limiar para fabricar diferença: "não separa" é um resultado.
