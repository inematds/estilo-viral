# O que há nesta pasta

`clone/` é a skill **clone (The Design Loop)**, de **Jack Roberts**. O kit do INEMA funciona sem ela.

- **Origem:** o pacote `clone.zip` da página "Resource pack · Jack Roberts" (https://claude.ai/artifact/RVDTRV3Lx99Bad7hzjSLfR), copiado em 23/12/2026.
  O autor oferece o pacote de graça para baixar e instalar. Os cinco arquivos estão aqui sem nenhuma mudança.
- **Licença:** o pacote não traz um arquivo de licença. A licença MIT deste repositório cobre o que o INEMA escreveu e não muda os direitos do autor
  sobre esta pasta. Autor: se quiser outro crédito, uma licença específica ou a retirada, abra uma issue.

## Para usar
- Copie `clone/` para `~/.claude/skills/` (Claude Code) ou `~/.codex/skills/` (Codex) e digite `/clone`. É em inglês.
- Precisa de Python, FFmpeg e dos pacotes `numpy` e `Pillow`.
- **Gerador:** o texto cita um serviço pago como exemplo. Serve qualquer gerador de imagem ou vídeo.
- **Assinatura:** o `critic.py` chama o `codex` ou o `claude` com o ambiente como está. Se você tem chave de API configurada, a chamada pode ser cobrada nela.
  Rode sem as chaves: `env -u OPENAI_API_KEY -u CODEX_API_KEY -u ANTHROPIC_API_KEY python3 clone/scripts/critic.py …`

## Conferir que nada mudou
```
62f93b1b7f87a80f777f4e14dc7907330767167df4f46a972add50814c00f5b7  clone/SKILL.md
814ae353b14c25cc4ef267100a073a62eafebc144e5b2e24f7950e102443777e  clone/references/critics.md
edc19c3e42a5aca7827724fa0c25f19fa17c0d050e720ebe9decc1518b18aeb3  clone/references/lessons.md
5c96b4b46136e82eb24d530d201ba201489ee80a0dd0640e040b34038ddb3638  clone/scripts/board.py
3e3cc00dfd8c271c56bcb4d4703cc5a31938adc904e2918245aa6ae349dafe12  clone/scripts/critic.py
```
