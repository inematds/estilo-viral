#!/usr/bin/env python3
"""Run one critic that knows nothing about the job.

It copies only the files you name into an empty folder, under neutral names, and starts a separate AI there.

  critic.py cold  --files a.jpg b.jpg --out DIR [--how "frames in time order"]
  critic.py judge --files a.jpg b.jpg --out DIR --goal goal.txt      (needs DIR/cold.md)
  critic.py ask   --files a.jpg b.jpg --out DIR --brief brief.md --name craft

  --with codex    ChatGPT / Codex. Needs the codex command.
  --with claude   Claude Code. Needs the claude command.
  --with hand     No command needed. Makes a folder to paste into a brand new chat.
  --with auto     Default. The first of codex or claude that is installed, else hand.
"""
import argparse, shutil, subprocess, sys, tempfile
from pathlib import Path

COLD = """You see this for the first time. Nobody has told you what it is.
Look at every picture: {names}. {how}
If you only have stills, do not judge motion or sound. Say "not checked" for those.

Answer in plain words, one or two sentences each:
1. What is this about?
2. What did your eye go to first? What next?
3. What did it make you feel or want to know? "Nothing" is a valid answer.
4. Where did you have to stop and read, or get lost? Give the picture and its position.
5. Cover every word on screen. Do the pictures alone still tell the story? Start with YES or NO. Say what is left.
6. What would you tell a friend about it? If you would not mention it, say so.
7. Did you know anything about this work before you looked? Start with YES or NO."""

JUDGE = """Look at every picture: {names}. {how}
Then read the goal and the stranger's notes at the end. The stranger saw the same pictures with no goal.
Do not judge motion or sound from stills. Say "not checked".

Answer PASS or FAIL. It is a FAIL if any of these is true:
- What the stranger understood does not match the goal.
- The goal is for something people watch, and the pictures alone do not tell the story.
- It is about the wrong subject, or the audience in the goal has no reason to care.
If a voice will be added later, a name that only the voice can give is a note, not a FAIL.

Line 1: PASS or FAIL. Then the worst frame, the one biggest gap, one fix. No praise. 120 words at most."""

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("mode", choices=("cold", "judge", "ask"))
ap.add_argument("--files", nargs="+", required=True, help="pictures only: jpg or png")
ap.add_argument("--out", required=True)
ap.add_argument("--goal")
ap.add_argument("--brief")
ap.add_argument("--name", default="critic")
ap.add_argument("--how", default="They are in time order, left to right, top to bottom.")
ap.add_argument("--with", dest="tool", choices=("auto", "codex", "claude", "hand"), default="auto")
ap.add_argument("--model", help="optional model name for codex or claude")
ap.add_argument("--seconds", type=int, default=420, help="stop the critic after this long")
a = ap.parse_args()

read = lambda p: Path(p).read_text(encoding="utf-8").strip()
out = Path(a.out).resolve()
out.mkdir(parents=True, exist_ok=True)
pics = [Path(f).resolve(strict=True) for f in a.files]
if any(p.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp") for p in pics):
    sys.exit("Pictures only. Turn a video into frames first.")
names = [f"{i}{p.suffix.lower()}" for i, p in enumerate(pics, 1)]
if a.mode == "cold":
    text, save = COLD, out / "cold.md"
elif a.mode == "judge":
    if not a.goal or not (out / "cold.md").exists():
        sys.exit("judge needs --goal, and the cold read must run first")
    text, save = JUDGE, out / "verdict.md"
else:
    if not a.brief:
        sys.exit("ask needs --brief")
    text, save = "Look at every picture: {names}. {how}\n\n" + read(a.brief), out / f"{a.name}.md"
text = text.replace("{names}", ", ".join(names)).replace("{how}", a.how)
if a.mode == "judge":
    text += f"\n\nTHE GOAL:\n{read(a.goal)}\n\nTHE STRANGER'S NOTES:\n{read(out / 'cold.md')}"


def by_hand(reason):
    """Leave a folder that a person can use in a brand new chat."""
    d = out / f"new-chat-{save.stem}"
    d.mkdir(exist_ok=True)
    for p, n in zip(pics, names):
        shutil.copy(p, d / n)
    (d / "PROMPT.txt").write_text(text + "\n", encoding="utf-8")
    print(f"NOT CHECKED YET. {reason}\n1. Open a brand new chat.\n2. Add the pictures from {d}\n"
          f"3. Paste PROMPT.txt from the same folder.\n4. Save the answer as {save}")
    sys.exit(3)


tool = a.tool
if tool == "auto":
    tool = next((t for t in ("codex", "claude") if shutil.which(t)), "hand")
if tool == "hand":
    by_hand("This critic runs in a new chat.")
if not shutil.which(tool):
    by_hand(f"The {tool} command is not installed.")

model = ["--model", a.model] if a.model else []
with tempfile.TemporaryDirectory(prefix="look-") as t:
    for p, n in zip(pics, names):
        shutil.copy(p, Path(t) / n)
    if tool == "codex":
        answer = Path(t) / "answer.txt"
        cmd = ["codex", "exec", "--skip-git-repo-check", "--ephemeral", "--ignore-user-config", "--sandbox", "read-only",
               "-c", "project_doc_max_bytes=0", *model, "--output-last-message", str(answer),
               *[x for n in names for x in ("--image", n)], "--", "The pictures are attached in this order. Use only them.\n" + text]
    else:
        cmd = ["claude", "-p", "--safe-mode", "--no-session-persistence", *model, "--tools", "Read", "--",
               "The pictures are in this folder. Open them with the Read tool.\n" + text]
    try:
        p = subprocess.run(cmd, cwd=t, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=a.seconds)
        said = answer.read_text(encoding="utf-8") if tool == "codex" and answer.exists() else p.stdout if tool == "claude" else ""
        fault = (p.stderr or p.stdout)[-300:].strip() if p.returncode or not said.strip() else ""
        failed = bool(p.returncode or not said.strip())
    except (subprocess.TimeoutExpired, OSError) as e:
        said, fault, failed = "", str(e)[:300], True
if failed:
    by_hand(f"The {tool} critic did not run. {fault}")
save.write_text(said.strip() + "\n", encoding="utf-8")
print(said.strip())
