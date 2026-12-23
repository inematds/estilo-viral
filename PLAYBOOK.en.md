# PLAYBOOK: from an empty folder to a video in the style you admire

🇧🇷 [Português](PLAYBOOK.md) · 🇺🇸 [English](PLAYBOOK.en.md) · 🇪🇸 [Español](PLAYBOOK.es.md)

## 1. What you’ll build

A process that learns **why** short videos are edited the way they are and checks your video before you publish it. By the end, you’ll have a rules file you can use for any topic and a video that has passed a check by a fresh viewer and three reviewers.

```
deram-certo/ + falharam/ ──► compare ──► rationale sheet ──► rules (up to 10)
                                                                 │
roteiro.txt ──────────────► plan (1 image per sentence) ◄─────────┘
                                   │
                    opening ──► 3-second test ──► assemble ──► measure + 3 reviewers ──► you
                                   ▲                                │ "no" (up to 4 rounds)
                                   └────────────────────────────────┘
```

## 2. Before you start

| what you need | how to check |
|---|---|
| Python 3.10+ | `python3 --version` |
| FFmpeg | `ffmpeg -version` and `ffprobe -version` |
| `codex` and/or `claude` signed in through your subscription | `codex login status` · open `claude` |
| Pillow, for the example only | `python3 -c "import PIL"` |

The kit is free and uses no API. The 3-second test makes 2 AI calls, and each review round makes 3, within your subscription limits. Tested on Linux on December 23, 2026.

The kit’s output is in Portuguese.

## 3. The folders

```
kit/pronto.py      checks your machine and which AI tools respond
kit/medir.py       video → 13 measurements (image changes, motion, brightness, silence, volume…)
kit/comparar.py    compares deram-certo and falharam, with "não separa" (does not distinguish) when a metric cannot tell the groups apart
kit/quadros.py     contact sheet, rationale sheet, and patterns shared across videos
kit/regras.py      up to 10 rules, each with a rationale and a way to check it
kit/plano.py       script → one image per sentence, plus a prompt for each scene you need to generate
kit/montar.py      plan + photos, videos, and voice → vertical video
kit/gancho.py      3-second test
kit/juri.py        three reviewers, up to 4 rounds
kit/duelo.py       extra blind comparison between your video and the reference
kit/comum.py       ffmpeg, JSON, and AI calls through your subscription
skill/estilo-viral/SKILL.md   step-by-step instructions for Codex or Claude Code
terceiros/clone/   optional skill by another author, with attribution in terceiros/AVISO.md
exemplo/           the full example with comparison, rationales, rules, plan, votes, and assembly code
tests/             tests that consume no quota
trabalho/          your videos (outside git)
```

## 4. Steps

### Step 0: download and test ⚙️
```bash
git clone https://github.com/inematds/estilo-viral && cd estilo-viral
python3 -m unittest
```
The last line should be `OK`.
```bash
python3 -m kit pronto
```
Look for `PRONTO: o kit vai usar …` (READY: the kit will use …). The kit asks each installed AI tool a short question, records which ones respond, and tells you if anything is missing.

### Step 1: compare 🧠⚙️
Put 5 or more videos of the same type in each folder. A video that worked performed above its own channel’s average.
`deram-certo` = videos that did well. `falharam` = videos that did poorly.
```bash
mkdir -p trabalho/refs/deram-certo trabalho/refs/falharam
python3 -m kit comparar trabalho/refs
```
The kit displays a table and creates `trabalho/refs/comparacao.md`. Getting `não separa` (does not distinguish) for every metric is a valid result. That’s what we got.

### Step 2: find out why 🤖
```bash
python3 -m kit ficha trabalho/refs/deram-certo/<video>.mp4 trabalho/ficha
```
Prompt for the AI:
```
Open the contact sheet trabalho/ficha/<video>-folha.jpg and fill in trabalho/ficha/<video>-porques.json. For each frame, describe what
you see, how it moves (what enters, where it enters from, and how long it takes. If you only saw still frames, say so), why it’s there
(what the viewer wants to know and whether the moment raises the question, keeps it open, or answers it), and what would be lost
without it. If nothing would be lost, write exactly "nada" (nothing). In parte, use one of these exact values: gancho (hook), legenda (caption), imagem de apoio (supporting image), gráfico (graphic), transição (transition), som (sound), or fecho (ending). In momento, use the same name for the same type of moment across all videos.
Avoid phrases like "grabs attention", "beautiful", or "modern". Run python3 -m kit porques on the file until it returns APROVADO (APPROVED).
```
Run `python3 -m kit porques trabalho/ficha/<video>-porques.json` and look for `APROVADO` (APPROVED). The kit flags entries marked `nada` (nothing) as decorative and leaves them out of the plan.

Use sheets from 2 or more videos to identify what they share and what appears in just one video.
```bash
python3 -m kit repeticao trabalho/ficha/<video1>-porques.json trabalho/ficha/<video2>-porques.json
```
Look for `APROVADO: N momento(s) se repetem` (APPROVED: N moment(s) recur).

### Step 3: write the rules 🤖🧠
Prompt:
```
Use the comparison and the rationale sheets to write trabalho/regras.json in the format of exemplo/regras.json. Write at most 10 rules.
For each rule, explain why it matters, where it came from, and how to check it. Phrase each rule as an action someone can take. Make
at least 3 rules measurable (python3 -m kit medidas). Could someone use these rules alone to recreate the style on a different topic?
Run python3 -m kit regras until you get APROVADO (APPROVED), then wait for my go-ahead.
```
Rule format:
```json
{"id": "R3", "regra": "One idea, one image", "por_que": "viewers stop watching when the idea changes and the image stays the same",
 "origem": "rationale sheet, 6 to 14.5 s", "conferir": {"medida": "plano_medio_s", "min": 1.5, "max": 3.5}}
```
Run `python3 -m kit regras trabalho/regras.json` and look for `APROVADO` (APPROVED). Check that the reference video passes its own rules by running
`python3 -m kit testar trabalho/regras.json trabalho/refs/deram-certo/<video>.mp4`.

### Step 4: make the plan 🤖🧠
Write the narration in `trabalho/roteiro.txt` using short sentences.
```bash
python3 -m kit plano trabalho/roteiro.txt trabalho/plano.json
```
Prompt:
```
Fill in trabalho/plano.json using trabalho/regras.json. Use a different image for each sentence and set origem to one of these exact values: gravar (record),
gerar (generate), código (create with code), or pronto (use an existing file). Add how to make it, why it belongs there, which rule it follows, and the transition. For "gravar" (record), say where to stand,
where to look, and how many seconds to record. Flag anything that would use service credits. Wait for my go-ahead before generating anything.
```
Run `python3 -m kit conferir-plano trabalho/plano.json --regras trabalho/regras.json` and look for `APROVADO` (APPROVED).
For any scene with `origem` set to `gerar` (generate), set `gerar_como` to `imagem` (image, the cheaper default) or `vídeo` (video). Then run this command:
```bash
python3 -m kit pedidos trabalho/plano.json
```
The kit writes one prompt per scene in `trabalho/pedidos.md`. Paste each prompt into your usual generator. If the AI you already use can make images, you can ask it to make them. Check the price first.
Save each file in `trabalho/geradas/` under the name listed, then run the command again.
When every file is in place, you’ll see `APROVADO: todas as cenas geradas têm arquivo no plano` (APPROVED — every generated scene has a file in the plan). If any files are missing, the kit tells you how many. That’s normal the first time you run it, not an error.

### Step 5: test the opening 🤖
Start with a still image, either a photo or a sketch of the first screen. If the viewer can’t understand it, change the idea before assembling the video.
```bash
python3 -m kit gancho trabalho/abertura.png trabalho/gancho-imagem --assunto "This dress has a hidden pocket"
```
`--assunto` is your video's main point in one sentence; replace the example with yours.

Then test the 3-second opening.
Create `trabalho/abertura.json` with the first scenes from the plan, enough to fill 3 seconds. In each one, set `arquivo` to your photo or video path relative to `trabalho/`
and `texto` to the headline.
```bash
python3 -m kit montar trabalho/abertura.json trabalho/abertura.mp4
python3 -m kit gancho trabalho/abertura.mp4 trabalho/gancho --assunto "This dress has a hidden pocket"
```
Look for `APROVADO: entendeu do que se trata` (APPROVED: understood what it’s about). The viewer sees the opening without being told the topic. Only the judge gets the topic afterward. If you have no AI tool handy, run the same command without `--assunto` to prepare the image and the question for a new conversation.

### Step 6: assemble and review 🧠🤖⚙️
Fill in `arquivo` and `texto` for every scene. Record a separate voice clip for each sentence in `trabalho/voz/` (`1.wav`, `2.wav`…, or `.m4a` from your phone).
```bash
python3 -m kit montar trabalho/plano.json trabalho/video.mp4 --vozes trabalho/voz
python3 -m kit testar trabalho/regras.json trabalho/video.mp4
python3 -m kit juri trabalho/video.mp4 trabalho/regras.json trabalho/juri
```
Look for `APROVADO pelos três` (APPROVED by all three). If the video fails, the AI fixes it and runs the check again. Each round is saved in `trabalho/juri/rodada-N.json`. Use a new folder for each new video. The reviewers only see still frames, so watch the video with the sound on.

For an extra check, compare your video with the reference. The kit hides their names and randomizes the order. This is separate from the three reviews.
```bash
python3 -m kit duelo trabalho/video.mp4 trabalho/refs/deram-certo/<video>.mp4 trabalho/duelo
```
Look for `GANHOU` (WON), `PERDEU` (LOST), or `EMPATE` (TIE, which does not count as a win), along with the biggest flaw and how to fix it.

### Step 7: add your feedback 🧠⚙️
For a measurable rule, adjust the range and prove that the new rule rejects the video you turned down.
```bash
python3 -m kit nota trabalho/regras.json R3 "went by too fast" "Calmer images: 2 s or more on average" --min 2 --reprovado trabalho/video.mp4
```
If that video passes the new rule, the rule is too loose and the kit saves nothing. For a rule you check by eye, watch the rejected video yourself. If the new rule rejects it, confirm with `--barra` and write the new question in `--olho`:
```bash
python3 -m kit nota trabalho/regras.json R1 "it never showed the price" "The price appears next to the item" --olho "is the price on screen, next to the item?" --barra --reprovado trabalho/video.mp4
```

The output confirms that the rule count stays the same. The before and after versions are stored in `historico` in the same file.

## 5. Scheduling and monitoring

Nothing runs on a schedule. The process needs your go-ahead at three points. The history is stored in the files in `trabalho/`.

## 6. When things go wrong

| what happened to us | what to do |
|---|---|
| A video with about 10 image changes scored 0 because the first measurement only detected hard cuts | Dissolves now count too. Question any number that conflicts with what you see. |
| Fixing one flaw broke another rule when the opening started changing images too often | Run `testar` after each fix, before calling the reviewers. |
| A reviewer asked for a screen that was already in the video because the contact sheet had skipped it | The contact sheet now covers those gaps. Open `rodada-N.jpg` to see what the reviewers saw. |
| The reviewers disagreed over whether to show one number at a time or both together | This is a matter of taste. Make the call yourself. |
| The headline lost its last letter ("NÃO PARA N") because ffmpeg 6.1 `drawtext` drops one letter per accent | The ffmpeg subtitle engine now renders the text. Always watch the video even when the command reports success. |
| `NÃO TESTADO` (NOT TESTED) or `INCOMPLETO` (INCOMPLETE) | The AI failed to respond, possibly because of sign-in or usage limits. Rerun the check or switch AI tools to get a verdict. |
| `PARE: já foram 4 rodadas` (STOP: 4 rounds have already run) | Change the plan or the rules and start in a new folder. |

### Lessons for the process (precautions we didn’t need in our test)

| what to watch for | what to do |
|---|---|
| The video looks good but is about the wrong topic | Test the first image with someone unfamiliar with the video before assembling it. |
| The text tells the whole story and the images tell you nothing | Cover the text. Can the images tell the story on their own? |
| The same flaw comes back in the next round | Change how you make the piece itself. |
| The same gesture appears twice | Write down what each moment does. If two moments do the same job, they’re repetitive. |
| A large number appears without a unit | Put the unit next to the number, as in "9.7 changes per minute". |
| The question gives away the answer ("Does the glass look real?") | Ask "What is this?" and use a neutral filename. |

## 7. Ready-to-use prompts, one per step

Replace the text in brackets and paste the prompt into your AI with the kit folder open.

**Study the style**
```
Follow the skill in skill/estilo-viral/SKILL.md. I want to learn an editing style. The videos that worked are in [folder], and the ones
that failed are in [folder]. The kit responds in Portuguese. Translate its responses into English for me. Wait before assembling anything.
Compare the two groups, fill in the rationale sheets for [2 or more videos] with what you see, how it moves, and why it works, and show
me what the videos have in common. Remove purely decorative elements. Give me up to 10 rules, each with a way to spot a failure by
watching the video, then wait for my go-ahead.
```
**Just the opening**
```
For now, work only on the opening. My video is about [topic in one sentence]. Using the rules in [regras.json], start with a still image
of the opening that a 10-year-old could understand, and run the test in a new conversation. If the viewer doesn’t understand it, change
the idea. Once it passes, make just the first 3 seconds and test again. Tell me the price before doing anything that costs money.
```
**Assemble the video**
```
Use this script: [script]. Use a different image for each sentence and follow [regras.json]. Use my footage and generate only what
can’t be filmed. Tell me the price first and wait for my go-ahead. Start with the hardest part and leave transitions until the end.
Check the rules and run all three reviewers for up to 4 rounds. Show me what each reviewer said and which checks are still outstanding.
```
**Save the style**
```
I liked this video. Save the shortest list of rules that can recreate this style in [regras.json], ideally 7 rules or fewer, each with
a way to check it. Read that file first when you start the next video.
```
**Give feedback after each video**
```
One change: [what bothered me]. Rewrite just one rule in [regras.json] and prove that the new rule rejects the version I didn’t like: [video.mp4].
```

## 8. Next steps

- For animated graphics, see how `exemplo/montar.py` draws numbers, bars, and cards.
- Keep a rules file for each style and combine two references to make the result your own.
- Use the same questions for the thumbnail and title. What made the viewer click?
- Try a different assembly tool. The plan works with any editor.
