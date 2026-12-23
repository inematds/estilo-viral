# The three critic briefs

Run them with `scripts/critic.py`, or by hand in a brand new chat (`--with hand`). The brief critic is built in (`cold`, then `judge`). For the other two, copy the brief to a file, fill the `<...>` parts, adapt it to this goal, and use `ask`.
A critic gets files only. It never gets the code, the builder's notes, another verdict, or a hint.

Before you send one, check four things:
1. File names are neutral (`sheet1.jpg`, `A.mp4`). No "final", "v3", "ours" or "reference".
2. Your words do not hold the answer. "Is the cup realistic?" tells the critic to look at the cup.
3. Every critic answers one extra question: "Did you know anything about this before you looked?" If yes, the verdict does not count.
4. The critic can see or hear what it must judge. If it only has stills, it says "motion: not checked".

## 1. Brief critic (cold first, goal second)

The order matters. A critic who reads the goal first sees the goal in the work.

> You see this for the first time. Nobody has told you what it is.
> Look at: `<files>`. `<one line on how to read them, for example: frames in time order, left to right>`
>
> **Step 1, cold.** The critic has no goal file in its folder yet.
> 1. What is this about? One sentence.
> 2. What did your eye go to first? What next?
> 3. What did it make you feel or want to know? "Nothing" is a valid answer.
> 4. Where did you have to stop and read, or get lost? Give the frame.
> 5. Now cover every word on screen. Do the pictures alone still tell the story? Yes or no. Say what is left.
> 6. What would you tell a friend about it? If you would not mention it, say so.
>
> **Step 2, goal.** A second critic gets the pictures, the goal and the cold answers.
> Answer PASS or FAIL. It is a FAIL if any of these is true:
> - What the stranger understood does not match the goal.
> - The goal is for something people watch, and the pictures alone do not tell the story.
> - It is about the wrong subject, or the audience in the goal has no reason to care.
>
> Return: the verdict, the worst frame, the one biggest gap, one fix. No praise.

## 2. System critic

> Judge the pictures against these rules only: `<paste rules.md and the brand rules here>`.
> Go rule by rule. For each rule: PASS, FAIL, or NOT CHECKED with the reason.
> Any FAIL makes the verdict FAIL. Give the worst frame, the one biggest gap, one fix.
> Do not judge the idea or your taste.

## 3. Craft critic (blind pair)

Put ours and the reference side by side as A and B. Pick the order at random. Keep the key away from the critic.

> Here are two pieces, A and B, that do the same job. Rules of the craft: `<paste rules.md here>`.
> 1. Compare them at the same moment, not overall: the opening, the biggest change, the payoff, the hold after it.
> 2. For each rule in the list, say which one does it better, with a frame.
> 3. Say which one is better made. A tie is a FAIL for both.
> 4. Name the one biggest gap in the weaker piece and one fix.
> 5. Name one thing in either piece that looks made by a computer by mistake. Give the frame.

## Stranger check on one still (Phase 3)

> Look at `<still>`. Nobody has told you what it is.
> 1. What is happening? 2. What do you think happens next? 3. What would you want to know?
> One sentence each. Do not be kind.

The still passes only when answer 1 matches the idea without help.
