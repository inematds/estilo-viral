# PLAYBOOK: da pasta vazia ao seu vídeo no estilo que você admira

🇧🇷 [Português](PLAYBOOK.md) · 🇺🇸 [English](PLAYBOOK.en.md) · 🇪🇸 [Español](PLAYBOOK.es.md)

## 1. O que você vai construir

Um processo que aprende o **porquê** da edição de vídeos curtos e confere o seu vídeo antes de publicar. No fim você tem um
arquivo de regras que vale para qualquer assunto e um vídeo que passou por um leitor de fora e por três revisores.

```
deram-certo/ + falharam/ ──► comparar ──► ficha dos porquês ──► regras (até 10)
                                                                    │
roteiro.txt ──────────────► plano (1 imagem por frase) ◄────────────┘
                                   │
                    abertura ──► teste dos 3 segundos ──► montar ──► medir + 3 revisores ──► você
                                   ▲                                      │ "não" (até 4 rodadas)
                                   └──────────────────────────────────────┘
```

## 2. Antes de começar

| o quê | conferir |
|---|---|
| Python 3.10+ | `python3 --version` |
| FFmpeg | `ffmpeg -version` e `ffprobe -version` |
| `codex` e/ou `claude` com login da assinatura | `codex login status` · abrir o `claude` |
| Pillow, só para o exemplo | `python3 -c "import PIL"` |

Custo: o kit é grátis e não usa API. O teste dos 3 segundos faz 2 chamadas de IA e cada rodada de revisores faz 3, dentro do limite da
sua assinatura. Testado em Linux em 23/12/2026.

## 3. As pastas

```
kit/pronto.py      confere a máquina e quais IAs respondem
kit/medir.py       vídeo → 13 números (trocas, movimento, brilho, silêncio, volume…)
kit/comparar.py    deram certo × falharam, com "não separa" quando não separa
kit/quadros.py     folha de quadros e ficha dos porquês
kit/regras.py      até 10 regras, cada uma com porquê e conferência
kit/plano.py       roteiro → uma imagem por frase
kit/montar.py      plano + fotos, vídeos e voz → vídeo vertical
kit/gancho.py      teste dos 3 segundos
kit/juri.py        três revisores, teto de 4 rodadas
kit/comum.py       ffmpeg, JSON e a chamada da IA pela assinatura
skill/estilo-viral/SKILL.md   o passo a passo para o Codex ou o Claude Code
exemplo/           o caso completo: comparação, porquês, regras, plano, votos e o montador em código
tests/             testes sem gastar cota
trabalho/          os seus vídeos (fora do git)
```

## 4. Passos

### Passo 1: baixar e testar ⚙️
```bash
git clone https://github.com/inematds/estilo-viral && cd estilo-viral
python3 -m unittest
```
Conferência: a última linha é `OK`.
```bash
python3 -m kit pronto
```
Conferência: `PRONTO: o kit vai usar …`. Ele faz uma pergunta curta a cada IA instalada e guarda quais respondem. Se faltar algo, ele diz o quê.

### Passo 2: comparar 🧠⚙️
Coloque 5 ou mais vídeos do mesmo tipo em cada pasta. "Deu certo" é acima da média do próprio canal.
```bash
mkdir -p trabalho/refs/deram-certo trabalho/refs/falharam
python3 -m kit comparar trabalho/refs
```
Conferência: aparece a tabela e o arquivo `trabalho/refs/comparacao.md`. "Não separa" em tudo é um resultado válido: foi o nosso.

### Passo 3: o porquê 🤖
```bash
python3 -m kit ficha trabalho/refs/deram-certo/<video>.mp4 trabalho/ficha
```
Prompt para a IA:
```
Abra a folha trabalho/ficha/<video>-folha.jpg e preencha trabalho/ficha/<video>-porques.json. Em cada quadro diga o que você
vê, por que aquilo está ali (o que a pessoa entende ou sente) e o que se perde sem ele. Não use "chama atenção", "bonito" ou
"moderno". Rode python3 -m kit porques no arquivo até dar APROVADO.
```
Conferência: `python3 -m kit porques trabalho/ficha/<video>-porques.json` → `APROVADO`.

### Passo 4: as regras 🤖🧠
Prompt:
```
Com a comparação e as fichas, escreva trabalho/regras.json no formato de exemplo/regras.json. No máximo 10 regras. Cada uma com
o porquê, de onde veio e como conferir. Pelo menos 3 com medida (python3 -m kit medidas). Teste: só com estas regras, outra
pessoa refaria o estilo com outro assunto? Rode python3 -m kit regras até APROVADO e espere o meu sim.
```
Formato de uma regra:
```json
{"id": "R3", "regra": "Uma ideia, uma imagem", "por_que": "imagem que não muda quando a ideia muda faz parar de olhar",
 "origem": "ficha 6 a 14,5 s", "conferir": {"medida": "plano_medio_s", "min": 1.5, "max": 3.5}}
```
Conferência: `python3 -m kit regras trabalho/regras.json` → `APROVADO`. E o vídeo de referência tem de passar nas próprias regras:
`python3 -m kit testar trabalho/regras.json trabalho/refs/deram-certo/<video>.mp4`.

### Passo 5: o plano 🤖🧠
Escreva a fala em `trabalho/roteiro.txt`, com frases curtas.
```bash
python3 -m kit plano trabalho/roteiro.txt trabalho/plano.json
```
Prompt:
```
Preencha trabalho/plano.json seguindo trabalho/regras.json: uma imagem diferente por frase, a origem (gravar, gerar, código ou pronto),
como fazer, o porquê, a regra que ela cumpre e a transição. Para "gravar", diga onde ficar, para onde olhar e quantos segundos.
Diga o que gastaria crédito de algum serviço. Não gere nada antes do meu sim.
```
Conferência: `python3 -m kit conferir-plano trabalho/plano.json --regras trabalho/regras.json` → `APROVADO`.

### Passo 6: a abertura 🤖
Crie `trabalho/abertura.json` só com a primeira cena do plano. Nela, `arquivo` é a sua foto ou o seu vídeo (caminho a partir de `trabalho/`)
e `texto` é a manchete.
```bash
python3 -m kit montar trabalho/abertura.json trabalho/abertura.mp4
python3 -m kit gancho trabalho/abertura.mp4 trabalho/gancho --assunto "o que o vídeo quer dizer, em uma frase"
```
Conferência: `APROVADO: entendeu do que se trata`. O leitor não recebe o assunto; só o juiz recebe, depois. Sem IA à mão, o mesmo comando
sem `--assunto` prepara a imagem e a pergunta para você colar em uma conversa nova.

### Passo 7: montar e revisar 🧠🤖⚙️
Preencha `arquivo` e `texto` em todas as cenas. Grave uma fala por frase em `trabalho/voz/` (`1.wav`, `2.wav`…, ou `.m4a` do celular).
```bash
python3 -m kit montar trabalho/plano.json trabalho/video.mp4 --vozes trabalho/voz
python3 -m kit testar trabalho/regras.json trabalho/video.mp4
python3 -m kit juri trabalho/video.mp4 trabalho/regras.json trabalho/juri
```
Conferência: `APROVADO pelos três`. Reprovou, a IA conserta e roda de novo; cada rodada fica em `trabalho/juri/rodada-N.json`. Para um
vídeo novo, use uma pasta nova.

### Passo 8: o seu comentário 🧠⚙️
```bash
python3 -m kit nota trabalho/regras.json R3 "a tela do gráfico passou rápido" "Uma ideia, uma imagem; tela com número fica 2 s ou mais"
```
Conferência: a resposta diz que o número de regras continua o mesmo. O antes e o depois ficam em `historico`, no mesmo arquivo.

## 5. Agendamento e monitoramento

Não há nada agendado: o processo depende do seu sim em três pontos. O histórico fica nos arquivos de `trabalho/`.

## 6. Quando der errado

| o que aconteceu com a gente | o que fazer |
|---|---|
| Um vídeo com umas 10 trocas de imagem deu 0: a primeira régua só via corte seco | corrigido: a dissolvência também conta. Desconfie de número que não bate com o que você vê |
| O conserto de um defeito quebrou outra regra (a abertura passou a trocar demais) | rode `testar` depois de cada conserto, antes de chamar os revisores |
| Um revisor pediu uma tela que já estava no vídeo: a folha de quadros tinha pulado essa tela | corrigido: a folha não deixa mais buraco. Abra `rodada-N.jpg` e veja o que eles viram |
| Os revisores se contradisseram (um número por vez × os dois juntos) | é sinal de que acabou o que era defeito e começou o gosto: decida você |
| A manchete saiu sem a última letra ("NÃO PARA N"): o `drawtext` do ffmpeg 6.1 perde uma letra por acento | corrigido: o texto agora é desenhado pelo motor de legendas do ffmpeg. Sempre olhe o vídeo, não só a mensagem de sucesso |
| `NÃO TESTADO` ou `INCOMPLETO` | a IA não respondeu (login, limite de uso). Isso não é aprovação: rode de novo ou troque o motor |
| `PARE: já foram 4 rodadas` | mude o plano ou as regras e comece em uma pasta nova |

## 7. Próximos passos

- Gráficos animados: veja como `exemplo/montar.py` desenha números, barras e cartões.
- Guarde um arquivo de regras por estilo e misture duas referências, para o resultado ser seu.
- Use as mesmas perguntas para capa e título: por que a pessoa clicou?
- Troque o montador: o plano serve para qualquer editor.
