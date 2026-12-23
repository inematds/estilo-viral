# Estilo Viral: Copy the why, not the look

[![Estilo Viral](guia/assets/banner-en.jpg)](https://inematds.github.io/estilo-viral/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

📖 User guide: **https://inematds.github.io/estilo-viral/guia/en/** · 🛠️ [Build from scratch (PLAYBOOK)](PLAYBOOK.en.md)

## What it is

You copied the cuts, lettering, and colors from a video that took off, but yours went nowhere. Estilo Viral is a free kit
for people who make short videos and use Codex or Claude Code, AI tools that work on your computer. It compares videos
that did well with videos that fell flat, asks the AI to write down why each visual is there, captures the style in up to 10 rules,
and builds a plan for your video with one visual per sentence. Before you publish, a reader unfamiliar with the project sees only
the first 3 seconds, and three reviewers watch the whole video. You need Python, FFmpeg, and a subscription to one of the two AI tools.

## Start by asking the AI

```
Read the repository at https://github.com/inematds/estilo-viral, including the README and the skill in skill/estilo-viral/SKILL.md.
Explain in plain language what it does and what it doesn't promise. Wait for my approval before installing or changing anything.
Once I approve, download the kit, run the tests, create the deram-certo and falharam folders, and guide me step by step.
The kit's responses are in Portuguese. Translate them into English for me.
Copy the reasoning and structure. Never copy someone else's scene, brand, or face. Ask me before publishing anything.
```

## What we don't promise

- That your video will go viral. The topic, title, day, and luck all matter.
- Downloads of other people's videos. You supply files you can use, and they stay outside the repository (`trabalho/`).
- Filming or generating scenes. The kit assembles your video from the photos, clips, and voice recordings you provide. The plan tells you what's missing. Paid video generators **have not been tested** with this kit.

---

## Technical installation

**Requirements** include Python 3.10+, FFmpeg (with `ffprobe`), and the `codex` or `claude` CLI, already signed in with your subscription. You need the CLI even if you have the app. The `kit/` uses only the standard library. The example (`exemplo/montar.py`) also uses Pillow. Tested on Linux with Python 3.12 on December 23, 2026.

The kit prints its output in Portuguese.

```bash
git clone https://github.com/inematds/estilo-viral && cd estilo-viral
python3 -m unittest        # tests with synthetic video; the AI is simulated and uses no quota
python3 -m kit pronto      # checks Python, FFmpeg, and whether your AI tools respond (1 short question each)
python3 -m kit --help
```

For Claude Code, copy `skill/estilo-viral/` into the project's `.claude/skills/` directory. For Codex, copy it into `~/.agents/skills/`.
Run the commands from the root of this repository.

## The process, from start to finish

🧠 you · ⚙️ program · 🤖 Codex or Claude Code

| # | step | command | who |
|---|---|---|---|
| 1 | Compare the two groups (5 or more videos in each) | `python3 -m kit comparar <folder with deram-certo/ and falharam/>` | 🧠⚙️ |
| 2 | Create a contact sheet and an analysis sheet, then write and check the reasoning | `python3 -m kit ficha video.mp4 trabalho/ficha` → `python3 -m kit porques <analysis-sheet>.json` | ⚙️🤖 |
| 3 | Write up to 10 rules and approve them | `python3 -m kit regras regras.json` | 🤖🧠 |
| 4 | Turn the script into a plan with one visual per sentence | `python3 -m kit plano roteiro.txt plano.json` → `python3 -m kit conferir-plano plano.json --regras regras.json` | 🤖🧠 |
| 5 | Test the first 3 seconds | `python3 -m kit gancho abertura.mp4 trabalho/gancho --assunto "This dress has a hidden pocket"` | 🤖 |
| 6 | Assemble the video with your photos, clips, and voice, check it against the rules, and send it through all three reviewers | `python3 -m kit montar plano.json video.mp4 --vozes <voice folder>` → `python3 -m kit testar regras.json video.mp4` → `python3 -m kit juri video.mp4 regras.json trabalho/juri` | 🤖⚙️ |
| 7 | Watch and leave feedback, which is used to rewrite the rule | `python3 -m kit nota regras.json R3 "<your comment>" "<new rule>"` | 🧠⚙️ |

`--assunto` is your video's main point in one sentence; replace the example with yours.

Exit codes: `0` approved · `1` rejected · `2` the AI did not respond (does not count as approval) · `3` reached the limit of 4 rounds.

- **Only have one of the AI tools?** The `pronto` command checks which tools respond with your subscription, and the kit uses the available tools in separate conversations. To choose, use `--leitor` with `gancho` and `--motores` with `juri` (in this order: clarity, pacing, style).
- **Assembly.** Each scene in the plan specifies an `arquivo` (photo or video), `texto` to display on screen, and an `inicio` for videos. Voice recordings are named `1.wav`, `2.wav`… (or `.m4a`), one per sentence. If you omit `--vozes`, the kit produces a silent preview.
- **Changing the model.** Set `ESTILO_CODEX_MODELO` and `ESTILO_CLAUDE_MODELO`. If they are unset, the program uses its defaults.
- **Subscription, no API.** The kit removes API keys from the environment before invoking `codex` and `claude`.
- `python3 -m kit medidas` lists the 13 metrics a rule can use.

## The example (measured on December 23, 2026)

- **Sample.** 42 Shorts from the INEMA FTD channel that had been live for 4 days or more. The 10 most viewed (59 to 1,006 views) were compared with the 10 least viewed (0 to 8). **None of the 13 metrics distinguished the groups** ([table](exemplo/comparacao.md)). The most-viewed Shorts had 9.7 visual changes per minute, and the least-viewed had 12.9. It's a small sample from one channel, enough to illustrate the method.
- **Style.** The style of the most-viewed Short in the sample, captured in [11 frames with explanations](exemplo/porques.json) and [8 rules](exemplo/regras.json).
- **New video in that style.** The [script](exemplo/roteiro.txt), [plan](exemplo/plano.json), and [result](guia/assets/exemplo.mp4). The `exemplo/montar.py` script assembled the video using Codex images and locally generated voice audio.
- **First 3 seconds.** In fresh conversations, Codex and Claude understood what the video was about in all four versions ([responses](exemplo/revisao/)).
- **Three reviewers.** Review ran for the full 4 rounds **without unanimous approval**. The pacing reviewer (Claude) said yes every time. The clarity and style reviewers (Codex) said no every time, giving scores between 6 and 7.5. Their feedback improved the video by pointing out blank phone screens, too many numbers on screen, and an abstract example. By the end, the feedback conflicted. Round 2 asked for one number at a time and round 4 asked for both together. The limit leaves the final decision to a person. The published version is from round 4 ([votes](exemplo/revisao/)).
- **To rebuild the video.** `python3 exemplo/montar.py exemplo/imagens exemplo/voz trabalho/exemplo.mp4`

## Kits that work well together

[Estilo em Skill](https://github.com/inematds/estilo-em-skill) (illustrated video in a consistent style) ·
[Teste dos 3 Segundos](https://github.com/inematds/teste-3-segundos) (would a stranger understand your cover, page, or text?) ·
[Editor de Reels](https://github.com/inematds/editor-de-reels) (clean up and finish your recording) ·
[Claude edita seu vídeo](https://github.com/inematds/claude-edita-seu-video) (edit recorded video).

Free at [INEMA.CLUB](https://inema.club). MIT license.
