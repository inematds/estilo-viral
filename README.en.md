# Estilo Viral: copy the why, not the look

[![Estilo Viral](guia/assets/banner-en.jpg)](https://inematds.github.io/estilo-viral/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

📖 User guide: **https://inematds.github.io/estilo-viral/guia/en/** · 🛠️ [Build from scratch (PLAYBOOK)](PLAYBOOK.en.md)

🎬 Video: [Copied the editing and it didn't work? Copy the reason behind each image with Estilo Viral](https://www.youtube.com/watch?v=RI-WfXVd7yA) (3 min 30 s, in Portuguese)

## What it is

You copied the cuts, lettering, and colors of a video that took off, but yours went nowhere. Estilo Viral is a free kit
for short-form video creators who use Codex or Claude Code (AI tools that work on your computer). It compares videos
that did well with videos that fell flat, asks the AI to explain why each visual is there, captures the style in up to 10 rules, and
builds a plan for your video, with one visual per sentence. Before you publish, a fresh reader unfamiliar with the project sees only the
first 3 seconds, and three reviewers assess the full video. You need Python, FFmpeg, and a subscription to one of the two AI tools.

## Start by asking the AI

```
Read the repository at https://github.com/inematds/estilo-viral (the README and the skill at skill/estilo-viral/SKILL.md).
Explain in plain language what it does and what it doesn't promise. Don't install or change anything until I say yes.
Once I say yes, download the kit, run the tests, create the deram-certo and falharam folders, and guide me step by step.
The kit's responses are in Portuguese. Translate them into English for me.
Copy the reasoning and structure, never someone else's scene, brand, or face. Don't publish anything without asking me first.
```

## What we don't promise

- That your video will go viral. The topic, title, day, and luck all matter.
- That the kit will download someone else's video. You provide files you can use, and they stay outside the repository (`trabalho/`).
- Film or generate scenes on its own. The kit puts your video together using the photos, clips, and voice recording you provide. The plan shows what’s missing, and `pedidos` writes prompts you can paste into a generator. We tested the full process with a Codex-generated image, from prompt to final edit. **Video generation hasn’t been tested yet** with this kit.

## How much it costs

The guide and the kit are free. You need a paid subscription to Codex or Claude Code (one is enough; check the price on the official site). The kit doesn't charge per use: the AI uses your plan's limit. There's only an extra cost if you generate scenes on a paid service.

- **🧠 AI:** Writes the whys, the rules, and the plan. It also runs the 3-second test and plays the three reviewers. All of it uses your plan's limit.
- **⚙️ Software, no AI:** Measures and compares videos, pulls frames, checks the rules and the plan, writes the scene prompts, and edits the video together. It runs on your computer without using any AI.
- **🔌 External service:** The kit doesn't call any paid API. If a scene is missing, you take the prompt to the generator you prefer. It may charge you, and that bill is yours.

## What’s in the kit

This kit helps you figure out why the editing in a short video works and apply that style to your own video, with clear rules and tests before you publish. Here’s what you get:

**The main parts**

- **[Video comparison](kit/comparar.py)**: measures 13 aspects of the editing and shows what differs between videos that worked and videos that fell flat. Treat the differences as clues.
- **[Frame analysis worksheet](kit/quadros.py)**: pulls frames from the video, creates a worksheet for the AI to fill out, and highlights details that show up in at least two videos.
- **[Style rules](kit/regras.py)**: checks up to 10 rules, measures your video against them, and revises a rule based on your feedback.
- **[Editing plan and scene prompts](kit/plano.py)**: breaks the script into sentences, makes sure each one has its own image, and writes prompts for the scenes you need to generate.
- **[Three-second test](kit/gancho.py)**: shows only the opening to an AI with no project context and tells you whether it understood what the video was about.
- **[Video assembly](kit/montar.py)**: puts your photos, video clips, and voice recording together into a vertical video with a headline and captions. If you skip the voice recording, you get a silent preview.
- **[Three AI reviewers](kit/juri.py)**: assesses clarity, pacing, and style from still frames in up to four rounds. You check the sound and motion yourself.

**What’s included**

- **[Instructions for your AI (in Portuguese)](skill/estilo-viral/SKILL.md)**: guides Codex or Claude Code through each step and tells it when to pause for your approval.
- **[Playbook with ready-to-use prompts](PLAYBOOK.en.md)**: takes you from an empty folder to a finished video, with prompts you can paste into your AI and fixes for common errors.
- **[Complete example](exemplo/)**: walks through a real example with the comparison, rules, plan, images, voice recording, and notes from reviewers who disagreed.
- **[Blind comparison](kit/duelo.py)**: compares frames from your video with frames from the reference video, hides their labels, shuffles their order, and points out the biggest weakness.
- **[Setup check](kit/pronto.py)**: checks Python and FFmpeg (the program that opens video files), tests whether your AI responds, and tells you what’s missing.

---

## Technical setup

**Requirements:** Python 3.10+, FFmpeg (with `ffprobe`), and either `codex` or `claude` in your terminal, already signed in with your subscription (the app alone isn't enough). The `kit/` uses only the Python standard
library. The example (`exemplo/montar.py`) also uses Pillow. Tested on Linux with Python 3.12 on December 23, 2026.

The kit's outputs are in Portuguese.

```bash
git clone https://github.com/inematds/estilo-viral && cd estilo-viral
python3 -m unittest        # tests with synthetic video and simulated AI, so they don't use your quota
python3 -m kit pronto      # checks Python, FFmpeg, and whether your AI responds (1 short question per tool)
python3 -m kit --help
```

For Claude Code, copy `skill/estilo-viral/` to the project's `.claude/skills/`. For Codex, copy it to `~/.agents/skills/`.
Run the commands from the root of this repository.

## The process, from start to finish

🧠 you · ⚙️ software · 🤖 Codex or Claude Code

| # | step | command | who |
|---|---|---|---|
| 1 | Compare the two groups (5 or more videos in each) | `python3 -m kit comparar trabalho/refs` | 🧠⚙️ |
| 2 | Generate a contact sheet and an analysis sheet, then write and check the reasoning | `python3 -m kit ficha trabalho/refs/deram-certo/referencia.mp4 trabalho/ficha` → `python3 -m kit porques trabalho/ficha/referencia-porques.json`; with 2 or more analysis sheets, `python3 -m kit repeticao trabalho/ficha/*-porques.json` | ⚙️🤖 |
| 3 | Write and approve up to 10 rules | `python3 -m kit regras regras.json` | 🤖🧠 |
| 4 | Turn the script into a plan, with one visual per sentence | `python3 -m kit plano roteiro.txt plano.json` → `python3 -m kit conferir-plano plano.json --regras regras.json` → `python3 -m kit pedidos plano.json` | 🤖🧠 |
| 5 | Test the first 3 seconds (optionally start with a still image, `abertura.png`) | `python3 -m kit gancho abertura.mp4 trabalho/gancho --assunto "This dress has a hidden pocket"` | 🤖 |
| 6 | Assemble your photos, videos, and voice recordings, measure the result against the rules, and send it to all three reviewers | `python3 -m kit montar plano.json video.mp4 --vozes trabalho/voz` → `python3 -m kit testar regras.json video.mp4` → `python3 -m kit juri video.mp4 regras.json trabalho/juri` | 🤖⚙️ |
| 7 | Watch and comment. Your feedback rewrites the rule | `python3 -m kit nota regras.json R3 "<your comment>" "<new rule>" --reprovado video.mp4` | 🧠⚙️ |

Put the videos that did well in `trabalho/refs/deram-certo/` and the ones that did poorly in `trabalho/refs/falharam/`. Save your voice recordings in `trabalho/voz/`. The text after `--assunto` is an example: replace it with what your own video is about.

Exit codes: `0` approved · `1` rejected · `2` the AI didn't respond (doesn't count as approval) · `3` reached the limit of 4 rounds.

- **Only have one of the AI tools?** `pronto` finds which tools respond through your subscription, and the kit uses whichever are available in separate conversations. Choose with `--leitor` in `gancho` and
  `--motores` in `juri` (in order: clarity, pacing, style).
- **Assembly:** each scene in the plan specifies an `arquivo` (photo or video), on-screen `texto`, and, for video, `inicio`. Voice recordings are
  `1.wav`, `2.wav`… (or `.m4a`), one per sentence. If you omit `--vozes`, you get a silent preview.
- **Use any AI generator you like.** For each scene with `origem` set to `gerar` (generate), set `gerar_como` to `imagem` (image, the default) or `vídeo` (video). `python3 -m kit pedidos plano.json` writes one prompt per scene in `pedidos.md`, next to your plan file, for you to use with any generator. Save the files in `geradas/`, in the same folder, under the names listed, then run the command again. The kit adds the files to the plan without calling a generator or using generation credits.
- **Recurring choices make up the style:** `repeticao` identifies which moments appear in 2 or more videos and which appear in just one.
- **A rule that actually catches failures:** with `--reprovado`, `nota` measures the video you rejected. If the video passes the new rule, the rule is too lenient and the kit skips
  saving it. Tighten it with `--min` and `--max`. For a rule you check by eye, watch the video, then confirm with `--barra` and the new question in `--olho`.
- **Blind comparison (extra):** `python3 -m kit duelo video.mp4 trabalho/refs/deram-certo/referencia.mp4 trabalho/duelo` shows both videos without names and in random
  order. A tie doesn't count as a win, and the result is separate from the three reviewers' votes.
- **What the reviewers can't assess:** they look at still frames. Sound and motion come back as “não conferidos” (not checked). Watch the video with sound on.
- **Optional skill for the same job.** You’ll find Jack Roberts’s `clone` in [terceiros/clone](terceiros/clone), as he distributes it. It lays out the key moments of the video on a whiteboard and runs separate reviews. It’s in English and requires `numpy` and `Pillow`. The kit works without it. See [terceiros/AVISO.md](terceiros/AVISO.md) for attribution and usage notes.
- **Changing the model:** set `ESTILO_CODEX_MODELO` and `ESTILO_CLAUDE_MODELO`. If unset, the kit uses the program's defaults.
- **Runs through your subscription:** the kit removes API keys from the environment before calling `codex` and `claude`.
- `python3 -m kit medidas` lists the 13 metrics a rule can use.

## The example (measured on December 23, 2026)

- **Sample:** 42 Shorts from the INEMA FTD channel that had been live for 4 days or more. The 10 most viewed (59 to 1,006 views) were compared with the 10
  least viewed (0 to 8). **None of the 13 metrics distinguished the groups** ([table](exemplo/comparacao.md)). Visual changes per
  minute (median): 9.7 for the most viewed and 12.9 for the least viewed. This small sample from a single channel illustrates the method.
- **Style:** taken from the most-viewed Short in the sample, with [11 frames and explanations](exemplo/porques.json) and [8 rules](exemplo/regras.json).
- **New video in that style:** [script](exemplo/roteiro.txt), [plan](exemplo/plano.json), and [result](guia/assets/exemplo.mp4),
  assembled by `exemplo/montar.py` using Codex images and locally generated narration.
- **First 3 seconds:** in fresh conversations, Codex and Claude understood what the video was about in all four versions ([responses](exemplo/revisao/)).
- **Three reviewers:** the process reached the limit of 4 rounds **without a unanimous verdict**. The pacing reviewer (Claude) voted yes every time. The clarity and
  style reviewers (Codex) voted no every time, with scores between 6 and 7.5. The feedback improved the video by flagging blank phone screens, too many numbers on
  screen, and an abstract example. By the end, though, the requests conflicted. Round 2 asked for one number at a time, and round 4 asked for both together.
  The limit leaves the final decision to a person. The published version is from the 4th round ([votes](exemplo/revisao/)).
- **To recreate the video:** `python3 exemplo/montar.py exemplo/imagens exemplo/voz trabalho/exemplo.mp4`

## What's changed

- **1.2.0 (December 23, 2026).** `pedidos` writes a prompt for each scene you need to generate, ready to paste into any image or video generator. The kit now includes the `clone` skill with attribution to its author. `juri`, `nota`, `gancho`, and `repeticao` reject incomplete responses. `repeticao` requires an `id` on each record, so records from 1.0 need one added.
- **1.1.0 (December 23, 2026):** analysis sheets now include “how it moves” and a test for what happens if you remove a shot. Added `repeticao`, `duelo`, and `nota --reprovado`. `gancho` accepts still images, the style reviewer
  checks each rule individually, and the [PLAYBOOK](PLAYBOOK.en.md) has ready-to-use prompts for each step. Analysis sheets and rules from 1.0 still work. The example is from 1.0.
- **1.0.0 (December 23, 2026):** first release.

## Companion kits

[Estilo em Skill](https://github.com/inematds/estilo-em-skill/blob/main/README.en.md) (illustrated video in a consistent style) ·
[Teste dos 3 Segundos](https://github.com/inematds/teste-3-segundos/blob/main/README.en.md) (can a stranger understand your cover, page, or text?) ·
[Editor de Reels](https://github.com/inematds/editor-de-reels/blob/main/README.en.md) (clean up and finish your recording) ·
[Claude edita seu vídeo](https://github.com/inematds/claude-edita-seu-video/blob/main/README.en.md) (edit prerecorded video).

Free on [INEMA.CLUB](https://inema.club). INEMA’s work is under the MIT license. The contents of `terceiros/` are by another author. See the [notice](terceiros/AVISO.md).
