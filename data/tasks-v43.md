# The 5.6 re-run: a script that limits what Opus reads while checking

Written 2026-12-24 and 25, before any run. Same models, Claude Code version (2.1.354), offline box, tasks, prompts, lines for passing and scoring as `data/tasks-v42.md`.

**Goal, unchanged:** Opus 5.6 at a cost closer to 5.5's, that still gains from splitting the work across subagents.

**Where it stands** (`data/tasks-v42.md`, 3 runs each, against Opus alone):

| | buildbot | beets | Needed |
| --- | --- | --- | --- |
| Real errors | 113% | 115% | at least 80% |
| Clear errors | 103% | 95% | at least 80% |
| Wrong claims | 0.7% | 2.4% | at most 10% |
| Cost | **84%** ($4.78) | 70% ($4.60) | at most 75% |

Only buildbot's cost missed. Opus took in 348-426k characters there while checking its helpers' findings, against 158-216k in `data/tasks-v39.md`, although the skill said at most 10 lines per finding. It kept about the same share of the findings either way.

**Question:** if a script decides how much is printed, does the cost drop enough, and do the errors stay?

## What changes

One thing: how Opus looks at the findings.

- **Before:** "print at most 10 lines per finding", and Opus wrote its own print commands.
- **Now:** the skill has a script, `show-lines.py`. Opus gives it places (`docs/page.rst:12 src/mod.py:340`), and the script prints a fixed number of lines: 5 for a doc line, 8 for a code line or range.
- **For a finding that's still undecided:** a `+` gives 25 lines, for at most 15 places per call. Narrow searches are still allowed.
- **Other ways to print docs or code** (`sed`, `cat`, an own script, the Read tool) are ruled out in the text. Nothing blocks them.

Everything else is the same as in `data/tasks-v42.md`: the waiting setting, page groups, two helpers per group, the fixed instructions, and Opus alone below about 5,000 doc lines.

**What it should do** (tried on the findings of three finished runs, no new runs): 138k and 148k characters on buildbot, 101k on beets, before any extra look. That's a third of what Opus read there on buildbot. If Opus reads about as much as with the test scripts, buildbot would cost about $4.20. That's close to the limit, so it can still miss.

**What can go wrong:** with fewer lines, Opus may drop findings that are right, or ask for more so often that nothing is saved.

## Runs

| Step | What | Goes on if |
| --- | --- | --- |
| **1. First run** | The skill once on buildbot | It follows `docs-check.md`, with at most 3 empty requests, and costs less than $4.78 (the mean of `data/tasks-v42.md`) |
| **2. Second run** | The skill once on beets | The same, and it costs less than $4.93 (the limit for passing) |
| **3. The other runs** | Twice more on each, order mixed | |
| **4. Scoring** | One blind packet per project | |

- **"Follows"** means the same as in `data/tasks-v42.md`, and that Opus uses the script. At most a quarter of the text it takes in while checking may come from other prints. Searches don't count.
- **No small check on mypy this time.** That part of the skill hasn't changed, and it passed.
- **Every finished run counts.** A run cut off by the usage limit is set aside and started again. A new wording means a new draft, a labelled note here, and new runs.
- **Opus alone isn't run again:** it's the 3 runs per project used since `data/tasks-v39.md`.

## It passes if

On both projects, on the mean of 3 runs, against Opus alone:

| | Needed | buildbot | beets |
| --- | --- | --- | --- |
| Real errors | at least 80% | 119.5 | 82.9 |
| Clear errors (without borderline) | at least 80% | 94.7 | 46.7 |
| Cost | at most 75% | $4.28 | $4.93 |
| Wrong claims | at most 1 in 10 claims | | |

I report the 90% lines too, and the share of its helpers' known errors that Opus kept (77% and 73% in `data/tasks-v42.md`).

**How I'll read it, decided now:**

- **Passes on both:** next is one full-size docs check in a normal chat, started with the setting. Only after that, and only if Manuele says yes, it goes into the skill.
- **Fails:** it doesn't go in, and there's no sixth draft of the same idea without a new reason. Manuele then chooses between a smaller claim (cheaper than Opus alone, but by less than 25%), more runs of the first draft, and Sonnet alone.
- **The script worked, separately from passing,** if Opus reads clearly less than in `data/tasks-v42.md` and keeps about the same share of the known errors.

**This is the fifth version tried on the same two projects.** With each try, a pass by luck gets more likely, and the skill may fit these two projects better than others. So a narrow pass is weak evidence, and I'll say so.

## Scoring

Blind, by Opus 5.5, with the criteria and known-error lists used so far. Each packet has the three new answers and one old answer. If its real errors move by more than 10%, I say so next to the results. The known list for beets has grown by 6 borderline errors since Opus alone was scored, which can help the new runs by that much at most.

## Cost and time

| | Cost (a guess) |
| --- | --- |
| 6 runs | $24-28 |
| Scoring | about $5 |
| **Total** | **$29-33** |

About an hour and a quarter, if no usage limit gets in the way.

## What this can't show

- **A normal chat,** and what happens when the user hasn't set the setting. All runs are headless.
- **Other projects or languages.** The script knows doc files by their ending (`.rst`, `.md`, `.txt`, `.adoc`, `.html`), so docs inside code count as code.
- **Computers without Python 3.** The script needs it.
- **Small differences.** 3 runs per project.
- **Other jobs,** such as summaries, audits or coding.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (draft skill, prompts, runner, scoring scripts, global rules):

```
957ad561d1599cc80aa1067f1e21634851981e421318272502b5e56027425d1f
```

## Change on 2026-12-25, after the first run: the check only

- **What happened:** the first run stopped the test. The check said that 92% of the text Opus took in while checking came from other prints. That was wrong. Opus had written a small wrapper that shortens long paths and then calls `show-lines.py`, and the check only looked for the script's name in each command.
- **What changed:** a small script that Opus writes itself now counts as `show-lines.py`, if it calls it and prints nothing in another way. One that also uses `sed`, `cat` or similar still counts as other prints.
- **What it gives:** on that run, 120k of 128k characters came through the script, so it follows the skill and counts. The 6 finished runs of `data/tasks-v42.md` that I tried give the same answer as before.
- **What didn't change:** the draft skill, prompts, runner, tasks, lines for passing and scoring. The run cost $3.56 (Opus $2.36, Haiku $1.21), and it wasn't scored when I made this change.
- **Set aside:** the try before it hit the usage limit, after $3.16.
- **The first hash was** `3795b18f7fec9ba7b7a32c7b869e4aae987657c91ac585159cd2123e988d84d7`.

## Results (2026-12-25)

**It passes on both projects.** The skill, by itself, found about as much as Opus alone for about a third less.

| Mean of 3 runs | buildbot | needed | beets | needed |
| --- | --- | --- | --- | --- |
| Real errors | 166.3 (155, 168, 176) | 119.5 | 114.0 (124, 114, 104) | 82.9 |
| Clear errors | 120.7 (115, 122, 125) | 94.7 | 52.0 (53, 54, 49) | 46.7 |
| Wrong claims | 1.7 (1, 3, 1), 0.9% | at most 10% | 5.0 (8, 4, 3), 4.2% | at most 10% |
| Cost | $3.91 (3.56, 4.14, 4.02) | at most $4.28 | $4.29 (4.54, 4.16, 4.15) | at most $4.93 |
| Opus, Haiku | $2.45, $1.46 | | $2.48, $1.80 | |

Against Opus alone and the earlier setups:

| | buildbot: real, clear, cost | beets: real, clear, cost |
| --- | --- | --- |
| Opus alone (3 runs) | 149.3, 118.3, $5.71 | 103.7, 58.3, $6.57 |
| **This version** (3 runs) | **111%, 102%, 68%** | **110%, 89%, 65%** |
| `data/tasks-v42.md` (3 runs) | 113%, 103%, 84% | 115%, 95%, 70% |
| Test scripts, `data/tasks-v39.md` (3 runs) | 105%, 97%, 67% | 102%, 90%, 63% |

**The stricter 90% lines:** it passes them on buildbot. On beets it misses the one for clear errors, just (89%).

- **Why it's cheaper than the last version: Opus read far less while checking.** 128-136k characters on buildbot instead of 348-426k, and 118-143k on beets instead of 240-284k. Opus's own cost went from $3.38 to $2.45 and from $2.95 to $2.48. Haiku's didn't go down ($1.41 to $1.46, $1.65 to $1.80).
- **Did the script do its job, by the rule above? On buildbot yes, on beets only partly.** Opus kept 74% of the known errors its helpers reported on buildbot, the same as last time. On beets it kept 65%, against 71%. (All counted again in the same way, matched by page and line, so they differ a bit from the 77% and 73% above.)
- **What happened to the errors dropped on beets:** 185 in three runs, 154 of them borderline. For about half of the 185 (92), Opus never printed the doc line, so it left them out without checking. The others it looked at and still left out. I don't know why it did either, or whether it did the same in the last version.
- **It followed the skill in all six runs:** right number of helpers in one message, no empty requests, and at most 9% of the checking text came from other prints.
- **Runs differ more than last time:** 155-176 and 104-124 real errors, against 163-173 and 118-121.
- **All 20 planted errors** were found in all three buildbot runs.
- **Checks:** all costs match Claude Code's own within 1 cent, and no transcript mentions an answer key. The old answers, scored again, moved by 1% and 2%.
- **Spent:** $27.74 for the runs, with the one the usage limit cut off ($3.16), and $5.64 for scoring.

**How strong this is:**

- It isn't a narrow pass on cost: 68% and 65%, with 75% allowed. But it's the fifth version on the same two projects, so it may fit them better than others.
- The known list for beets has grown by 11 borderline errors since Opus alone was scored. That can help the real errors by that much at most, and the pass doesn't depend on it.
- Small docs checks (mypy) weren't run again. That part of the skill didn't change.

**Next,** as decided above: one full-size docs check in a normal chat. Nothing goes into the live skill before that and before Manuele says yes.

## The big check in a normal chat (2026-12-25)

**It worked the same way in a normal chat.** Manuele started the full beets job himself, with the setting and the same draft skill, on Claude Code 2.1.354. One chat, not judged.

| | The chat | The 3 headless runs |
| --- | --- | --- |
| Helper reports | 50 of 50 | 50 of 50 |
| Empty requests | 0 | 0 |
| Followed the skill | yes | yes |
| Cost | $4.36 (Opus $2.61, Haiku $1.75) | $4.29 ($2.48, $1.80) |
| Time | about 9 minutes | 7 to 8.5 minutes |
| Known errors, rough count by page and line | 144 | 138, 125, 117 |

- **The rough count is too high in itself:** the judge gave the three headless runs 124, 114 and 104. So the chat probably found at least as much, but that isn't a score.
- **The lines set before the chat:** no empty reports, at most 3 empty requests, the skill followed, at most $4.93.
- **Not in the cost:** Claude Code compacted the idle chat an hour later, and the transcript has no cost for that.
- **What this still can't show:** other projects, other Claude Code versions, and a chat where the user hasn't set the setting.
