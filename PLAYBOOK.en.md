# PLAYBOOK: from an empty folder to a video in a style you admire

🇧🇷 [Português](PLAYBOOK.md) · 🇺🇸 [English](PLAYBOOK.en.md) · 🇪🇸 [Español](PLAYBOOK.es.md)

## 1. What you’ll build

A process that learns **why** short videos are edited the way they are and checks your video before you publish. By the end, you’ll have a
rules file you can use for any subject and a video checked by a fresh viewer and three reviewers.

```
deram-certo/ + falharam/ ──► compare ──► worksheet on why edits work ──► rules (up to 10)
                                                                             │
roteiro.txt ───────────────► plan (1 visual per sentence) ◄───────────────────┘
                                     │
                       opening ──► 3-second test ──► assemble ──► measure + 3 reviewers ──► you
                                     ▲                                    │ "no" (up to 4 rounds)
                                     └────────────────────────────────────┘
```

## 2. Before you start

| what you need | how to check |
|---|---|
| Python 3.10+ | `python3 --version` |
| FFmpeg | `ffmpeg -version` and `ffprobe -version` |
| `codex` and/or `claude` signed in with your subscription | `codex login status` · open `claude` |
| Pillow, just for the example | `python3 -c "import PIL"` |

The kit is free and uses no API. The 3-second test makes 2 AI calls, and each review round makes 3, all within your
subscription limits. Tested on Linux on December 23, 2026.

The kit’s outputs are in Portuguese. Ask your AI assistant to translate them for you.

## 3. The folders

```
kit/pronto.py      checks your machine and which AI tools respond
kit/medir.py       video → 13 measurements (shot changes, motion, brightness, silence, volume…)
kit/comparar.py    compares deram-certo and falharam, reporting "não separa" (no distinction) when a metric doesn’t distinguish the groups
kit/quadros.py     contact sheet and worksheet on why edits work
kit/regras.py      up to 10 rules, each with a rationale and a way to check it
kit/plano.py       script → one visual per sentence
kit/montar.py      plan + photos, video clips, and voice recordings → vertical video
kit/gancho.py      3-second test
kit/juri.py        three reviewers, up to 4 rounds
kit/comum.py       ffmpeg, JSON, and AI calls through your subscription
skill/estilo-viral/SKILL.md   step-by-step instructions for Codex or Claude Code
exemplo/           the complete example, with the comparison, rationales, rules, plan, votes, and assembly script
tests/             tests that don’t use your quota
trabalho/          your videos (outside git)
```

## 4. Steps

### Step 1: download and test ⚙️
```bash
git clone https://github.com/inematds/estilo-viral && cd estilo-viral
python3 -m unittest
```
Check that the last line is `OK`.
```bash
python3 -m kit pronto
```
Look for `PRONTO: o kit vai usar …` (READY: the kit will use …). The kit asks each installed AI a short question and records which ones respond. It reports anything missing.

### Step 2: compare 🧠⚙️
Put 5 or more videos of the same type in each folder. A video counts as successful if it performed above its own channel’s average.
```bash
mkdir -p trabalho/refs/deram-certo trabalho/refs/falharam
python3 -m kit comparar trabalho/refs
```
Check that the table appears and `trabalho/refs/comparacao.md` is created. Getting “Não separa” (no distinction) for every metric is a valid result. That’s what we got.

### Step 3: figure out why 🤖
```bash
python3 -m kit ficha trabalho/refs/deram-certo/<video>.mp4 trabalho/ficha
```
Prompt for the AI
```
Open the contact sheet at trabalho/ficha/<video>-folha.jpg and fill in trabalho/ficha/<video>-porques.json. For each frame, say
what you see, why it’s there (what the viewer understands or feels), and what would be lost without it. Avoid phrases like
“grabs attention,” “looks nice,” or “feels modern.” Run python3 -m kit porques on the file until it returns APROVADO (APPROVED).
```
`python3 -m kit porques trabalho/ficha/<video>-porques.json` should return `APROVADO` (APPROVED).

### Step 4: write the rules 🤖🧠
Prompt
```
Use the comparison and the worksheets to write trabalho/regras.json in the format used in exemplo/regras.json. Write at most
10 rules. For each one, explain why it matters, where it came from, and how to check it. Include at least 3 rules tied to a
measurement (python3 -m kit medidas). Could someone else recreate the style for a different subject using these rules alone?
Run python3 -m kit regras until it returns APROVADO (APPROVED), then wait for my approval.
```
Each rule follows this format.
```json
{"id": "R3", "regra": "One idea, one visual", "por_que": "viewers stop watching when the idea changes but the visual stays the same",
 "origem": "worksheet, 6 to 14.5 s", "conferir": {"medida": "plano_medio_s", "min": 1.5, "max": 3.5}}
```
`python3 -m kit regras trabalho/regras.json` should return `APROVADO` (APPROVED). The reference video must also pass its own rules.
`python3 -m kit testar trabalho/regras.json trabalho/refs/deram-certo/<video>.mp4`.

### Step 5: make the plan 🤖🧠
Write the narration in `trabalho/roteiro.txt` using short sentences.
```bash
python3 -m kit plano trabalho/roteiro.txt trabalho/plano.json
```
Prompt
```
Fill in trabalho/plano.json following trabalho/regras.json. Use a different visual for each sentence. Set origem to one of these exact values:
gravar (record), gerar (generate), código (create with code), or pronto (use an existing file). Add how to make it, why it’s there, which rule it follows, and the transition.
If the source is “gravar” (record), say where to stand, where to look, and how many seconds to record.
Flag anything that would use service credits. Wait for my approval before generating anything.
```
`python3 -m kit conferir-plano trabalho/plano.json --regras trabalho/regras.json` should return `APROVADO` (APPROVED).

### Step 6: make the opening 🤖
Create `trabalho/abertura.json` with just the first scene from the plan. Set `arquivo` to your photo or video (use a path relative to `trabalho/`)
and `texto` to the headline.
```bash
python3 -m kit montar trabalho/abertura.json trabalho/abertura.mp4
python3 -m kit gancho trabalho/abertura.mp4 trabalho/gancho --assunto "This dress has a hidden pocket"
```
`--assunto` is your video's main point in one sentence; replace the example with yours.
Look for `APROVADO: entendeu do que se trata` (APPROVED: the viewer understood what the video is about). The viewer sees the opening without being told the subject. The judge gets the subject afterward. If you don’t have an AI available, run the same command without `--assunto` to prepare the image and question for a new chat.

### Step 7: assemble and review 🧠🤖⚙️
Fill in `arquivo` and `texto` for every scene. Save one recording per sentence in `trabalho/voz/` (`1.wav`, `2.wav`…, or `.m4a` files from your phone).
```bash
python3 -m kit montar trabalho/plano.json trabalho/video.mp4 --vozes trabalho/voz
python3 -m kit testar trabalho/regras.json trabalho/video.mp4
python3 -m kit juri trabalho/video.mp4 trabalho/regras.json trabalho/juri
```
Look for `APROVADO pelos três` (APPROVED by all three). If the video fails, the AI makes corrections and runs the review again. Each round is saved to `trabalho/juri/rodada-N.json`. Use a new folder for each new video.

### Step 8: add your feedback 🧠⚙️
```bash
python3 -m kit nota trabalho/regras.json R3 "the chart screen went by too fast" "One idea, one visual; a screen with a number stays 2 s or more"
```
Check that the response reports the same number of rules. The previous and updated versions are saved in `historico` in the same file.

## 5. Scheduling and monitoring

The process runs on demand and needs your approval at three points. The files in `trabalho/` keep the history.

## 6. If something goes wrong

| what happened to us | what to do |
|---|---|
| A video with about 10 shot changes registered 0 because the first measurement only detected hard cuts | Fixed. Dissolves now count too. Investigate any number that doesn’t match what you see |
| Fixing one problem broke another rule (the opening started cutting too often) | Run `testar` after each fix before calling the reviewers |
| A reviewer asked for a screen that was already in the video because the contact sheet had skipped it | Fixed. The contact sheet now covers the entire video. Open `rodada-N.jpg` to see what the reviewers saw |
| The reviewers disagreed (show one number at a time or show both together) | The remaining choice is a matter of taste. Make the call yourself |
| The headline lost its last letter ("NÃO PARA N") because ffmpeg 6.1’s `drawtext` dropped a letter when it encountered an accent | Fixed. The ffmpeg subtitle renderer now draws the text. Watch the video even when the command reports success |
| `NÃO TESTADO` (NOT TESTED) or `INCOMPLETO` (INCOMPLETE) | The AI didn’t respond, possibly because of sign-in or usage limits. Run it again or switch to a different AI before treating the check as passed |
| `PARE: já foram 4 rodadas` (STOP: 4 rounds have already run) | Change the plan or the rules and start in a new folder |

## 7. Next steps

- See how `exemplo/montar.py` draws numbers, bars, and cards for animated graphics.
- Keep one rules file per style and combine two references to make the result your own.
- Ask the same question about the thumbnail and title. Why did the viewer click?
- Try a different editing tool. The plan works with any editor.
