---
name: clone
description: "The Design Loop. Reverse engineers an editing style from real videos, then builds your own version until it holds up. Puts the videos on a whiteboard in three levels (how it looks, how it moves, why it works), tests the first three seconds on a stranger, then runs a builder and three critics until all three agree. Ends with a short rule list you can use again. Triggers on /clone, $clone, \"clone this style\", \"design loop\", \"reverse engineer this video\", \"whiteboard this reference\", \"break down why this works\"."
---

# Clone: the Design Loop

Five phases: interview, preflight, whiteboard, loop, rules. Do not skip ahead. Do not build during phases 1 to 3.

The aim is not to copy how something looks. The aim is to find out why it works, then do that job with the user's own content. Never reuse the footage, the words, the logo or the face of another creator.

`SKILL` below means the folder that holds this file. Usually `~/.codex/skills/clone` in ChatGPT and Codex, and `~/.claude/skills/clone` in Claude Code. Find it once, then use the full path.

## Phase 1: Interview

Ask these three, together, then stop and wait.

1. What are you making, and how long is it?
2. Which videos have the style you want? About 20 in one style is best. Three is the minimum for a style. Put them in one folder. If you can, add a few from the same style that did badly, so we can see the difference.
3. What should I work from? A script, a brand file, your own footage, an existing draft.

If they name something vague ("Apple videos", "good edits"), push once for the exact videos. A vague target is the most common reason this fails.

If they have fewer videos, go on, and say that one video is a copy and many videos are a style.

Use only videos the user has the right to study. If you cannot open a link, ask for the file or a screen recording. Do not get around a login or a block.

If the user already answered a question, do not ask it again.

## Phase 2: Preflight

A check, not a question. Run it before any work and report in one block.

- Open every reference now. If one is blocked or missing, say so.
- Check `python3`, `ffmpeg` and `ffprobe`, and the Python packages `numpy` and `Pillow`. If one is missing, tell the user in plain words what it is, then install it after their yes.
- Check the image and video tool the job needs, for example the Higgsfield connector. If it is not connected, say what cannot be made.
- Check that you can turn our own output into pictures: a strip of frames for a video, a screenshot for a page.
- Check how the critics will run. See "The critics" below.

Then print what works, what is missing, and which critic cannot see or hear because of it. If nobody can hear the sound, the sound is "not checked" to the end.

## Phase 3: Whiteboard

**1. Pin up the moments.** The script finds the biggest changes, takes a screenshot of each one and makes the board.

```bash
python3 "SKILL/scripts/board.py" make <videos> --out <project>/whiteboard
```

With many videos, add `--moments 5` to keep the board short.

**2. Sort the moments into piles.** Give each moment a `pile` name that says what kind of moment it is: hook, big text, screen demo, close-up, ending. Use the same name in every video. A pile in two or more videos is part of the style. A pile in one video is only that video. Then fill the levels one time for each pile.

**3. Fill in three levels** in `board.json`. Finish one level before the next.

- **Look (design).** Layout, text, colour, texture, shape. Count and measure. "Two lines, top third, white on dark."
- **Move (animation).** What comes in, how, for how many frames, what stays still, how it leaves, which sound lands on it.
- **Why (psychology).** What the viewer wants to know at this moment, and what this does about it. Does it open a question, hold it, or pay it off?

Then do the **take it out test** (`remove`): delete this moment in your head. What does the viewer lose? If the answer is "nothing", it is decoration. Do not copy it.

If the user gave you videos that did badly, say what the good ones do that the bad ones do not.

**4. Write 5 to 9 rules** in the board and in `rules.md`, at least one from each level. Say what to do, not how it feels. "Feels premium" is useless. These are useful:
- headline is 5x body size, three type sizes in total
- the payoff holds longer than any cut before it
- every question the picture opens is answered within two seconds

Each rule has a test that a critic can fail by looking.

**5. Swap.** For each moment write `ours`: the same job, our content.

**6. Crack the first three seconds.** Make one picture of the opening first. Then make a rough three second version of it. Take a screenshot. Give it to a critic that knows nothing, with the stranger check in `references/critics.md`, or tell the user to open a brand new chat, add the screenshot and ask "What is this about?". A ten year old should get it. If the stranger cannot say what it is about, change the idea, not the polish.

Save the picture in the whiteboard folder and put its file name in `ours.still`. Then:

```bash
python3 "SKILL/scripts/board.py" check <project>/whiteboard
```

When it says PASS, show the user `board.html` and the picture, and wait for their yes.

## Phase 4: Loop

**Start with the script.** Split it into sentences. Each sentence gets its own graphic. Never use the same one two times. Make all the graphics first. Add the transitions between them last.

**If the user has footage of themselves, use it.** Make with AI only what they cannot film. Before any paid image or video, show the price and wait for a yes.

**Build the hardest part first.** If it cannot work, you find out on round one.

Then run the loop on the joined edit: one builder, three critics, again and again until all three pass.

- **Brief critic** looks cold first. It says what it saw and understood, with no goal. Only then does it open the goal and judge.
- **System critic** checks `rules.md` and the brand file, rule by rule.
- **Craft critic** gets ours and the reference as A and B, with no names. It says which one is better made and names the biggest gap.

Rules:
- Critics judge the finished pictures, never the code.
- PASS or FAIL, not scores. Scores drift up every round.
- All three must pass. Any fail goes back to the builder with the one biggest gap.
- The same gap two times means the method is wrong. Do not polish a third time. Change how it is made.
- A critic that did not run did not pass. Write "not checked".
- Never put the answer in a critic's question or in a file name.
- After each round, tell the user the round number, the three verdicts and the biggest gap.

Three passes means ready to show. The user has the last word.

### The critics

Run critics with the script. A helper inside this chat can know things from this chat, and then it is not a fair judge. The script starts a separate AI in an empty folder that holds only the files you name.

```bash
python3 "SKILL/scripts/critic.py" cold  --files <frames> --out <round>/brief
python3 "SKILL/scripts/critic.py" judge --files <frames> --out <round>/brief --goal goal.txt
python3 "SKILL/scripts/critic.py" ask   --files <frames> --out <round> --brief craft.md --name craft
```

- In ChatGPT or Codex, add `--with codex`. It needs the `codex` command.
- In Claude Code, add `--with claude`. It needs the `claude` command.
- With neither, or if the command fails, use `--with hand`. The script makes a folder with the pictures and one `PROMPT.txt`. The user opens a brand new chat, adds the pictures, pastes the prompt, and gives you the answer. Save the answer where the script says. Until then that critic is "not checked".

## Phase 5: The rule list

Do this when the user likes the result.

1. Write `style-rules.md`: the fewest rules that make the style again every time. Seven or fewer is a good size. Each rule is one line with one test.
2. For the next video, read `style-rules.md` first and start at Phase 4.
3. When the user gives feedback, change one rule or add one rule. Then test the new rule on the version they did not like. It must fail. If it passes, the rule is too soft, so write it again.
4. If the list grows past nine, join two rules or drop one. A long list is not a style.

When the user says no, their words beat every critic. Find the level that failed: look, move or why. A fault in the why is never fixed by more polish.

## What breaks this

- A vague target.
- Copying the surface and missing the job.
- The builder judging its own work.
- Critics that give scores.
- One video used as if it were a style.
