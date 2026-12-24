# The 5.6 re-run: the test scripts' setup, as a skill

Written 2026-12-24, before any run. Same models, Claude Code version (2.1.354), offline box, tasks, prompts and scoring as `data/tasks-v40.md`.

**Goal, unchanged:** Opus 5.6 at a cost closer to 5.5's, that still gains from splitting the work across subagents.

**Where it stands** (errors found and cost, against Opus alone):

| | Runs each | buildbot | beets | mypy |
| --- | --- | --- | --- | --- |
| **Test scripts manage the helpers** (`data/tasks-v39.md`) | 3 | 105%, 67% | 102%, 63% | not tested |
| **Skill, first draft** (`data/tasks-v40.md`) | 1 | 114%, **78%** | 122%, 68% | 99%, **82%** |
| **Skill, second draft** (`data/tasks-v40.md`) | 2 | 107%, 59% | **72%**, 45% | 93%, **76%** |
| **Skill, third draft** (`data/tasks-v41.md`) | 1 | not scored, 74% | not scored, 66% | not scored, **125%** |
| Needed | | at least 80%, at most 75% | the same | the same |

The setup with the test scripts has the best evidence. A user can have nearly all of it, so this test puts it into the skill.

**Question:** does it still work when the skill does it by itself, without the scripts?

## How each part gets to the user

| What the test scripts did | In the skill |
| --- | --- |
| Set `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1`, so Opus waits for all helpers | The skill checks it. If it's off, it asks the user to start Claude with `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1 claude`, or to say `go on` |
| Gave page groups cut by hand (21 and 25) | A rule: doc lines ÷ 300, at most 25 groups (20 and 25 here) |
| Asked for two helpers per group, all started in one message | The same |
| Told Opus how to read and how to check | The same rules on checking, in `docs-check.md` |
| Let Opus write the instructions for helpers | A fixed file, `docs-brief.md`. Opus only adds where the code is |

**New against all earlier drafts:**

- **No starter helper and no report files.** Reports come back in the conversation, all at once.
- **The fixed instructions** are put together from what Opus wrote in the `data/tasks-v39.md` runs. They ask for findings only.
- **Small docs checks go to Opus alone.** Below about 5,000 doc lines the skill picks mode 1. On mypy (2,294 lines) no draft got under 75% of Opus alone's cost. Nothing is tested between 2,300 and 6,000 lines, so 5,000 is a guess.
- **Mode 3** (Haiku, then an Opus review) can't wait in the background with that setting on. The draft then asks the user to paste the review line when Haiku is done. Not tested here.

## Runs

| Step | What | Goes on if |
| --- | --- | --- |
| **1. Small check** | The skill once on mypy (task 82). Not scored | Opus picks mode 1 and starts no helpers |
| **2. First runs** | The skill once on buildbot and once on beets | It follows `docs-check.md`, with at most 3 empty requests, and costs less than $5.10 and $5.63 (as in `data/tasks-v40.md`) |
| **3. The other runs** | The skill twice more on each, order mixed | |
| **4. Scoring** | One blind packet per project | |

- **"Follows" means:** it checks the setting, copies the fixed instructions, starts about the right number of helpers (40 and 50) in one message, two with the same prompt, no starter, no helper loads the skill, and at most 1 in 10 reports is empty.
- **The runner sets the variable and nothing else.** `scripts/offline-wait/claude` adds nothing to the prompt.
- **3 runs per project,** not 2, because runs of the same setup have differed by up to 46% in cost.
- **Every finished run on buildbot and beets counts.** A run cut off by the usage limit is set aside and started again. A new wording means a new draft, a labelled note here, and new runs.
- **Opus alone isn't run again:** it's the 3 runs per project of `data/tasks-v31.md` and `data/tasks-v35.md`.

## It passes if

On both projects, on the mean of 3 runs, against Opus alone:

| | Needed | buildbot | beets |
| --- | --- | --- | --- |
| Real errors | at least 80% | 119.5 | 82.9 |
| Clear errors (without borderline) | at least 80% | 94.7 | 46.7 |
| Cost | at most 75% | $4.28 | $4.93 |
| Wrong claims | at most 1 in 10 claims | | |

I report the stricter 90% lines of `data/tasks-v39.md` too.

**How I'll read it, decided now:**

- **Passes on both:** next is one full-size docs check in a normal chat, started with the setting. Only after that, and only if Manuele says yes, it goes into the skill.
- **Fails on one or both:** it doesn't go in. The first draft is the fallback, and it needs more runs before it can be judged.
- **Against the test scripts:** I compare errors, cost, helpers over 100k tokens, and known errors the helpers reported. If it does clearly worse, the hand-cut groups or the instructions Opus wrote itself mattered.

## Scoring

Blind, by Opus 5.5, with the criteria and known-error lists used so far. Each packet has the three new answers and one old answer, to see if the judge has shifted. If its real errors move by more than 10%, I say so next to the results. The known list for beets grew by 3 borderline errors since Opus alone was scored, which can help the new runs by that much at most.

## Cost and time

| | Cost (a guess) |
| --- | --- |
| Small check | $2-3 |
| 6 runs | $23-27 |
| Scoring | about $6 |
| **Total** | **$31-36** |

About an hour and a half, if no usage limit gets in the way.

## What this can't show

- **A normal chat.** All runs are headless. Claude Code's docs say the setting makes Claude wait in every session, but we've only seen it headless.
- **What happens when the user hasn't set it.** The question to the user and `go on` aren't tested.
- **Other projects.** The instructions were put together from runs on these two, so they may fit them better than others.
- **Which part does the work.** The draft is tested as a whole.
- **Small differences.** 3 runs per project.
- **Other jobs,** such as summaries, audits or coding.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (draft skill, prompts, runner, scoring scripts, global rules):

```
f9545d4963a868638c09d04cedce98f2960e4ad101691c56a3f98c501813d3c3
```

## Results (2026-12-24)

**It passes on beets and misses on buildbot, only on cost. So by the rule above, it fails.** It found more real errors than Opus alone on both, and was cheaper on both, but on buildbot it saved 16% and 25% was needed.

| Mean of 3 runs | buildbot | needed | beets | needed |
| --- | --- | --- | --- | --- |
| Real errors | 169.0 (171, 163, 173) | 119.5 | 119.7 (118, 120, 121) | 82.9 |
| Clear errors | 122.3 (124, 121, 122) | 94.7 | 55.7 (53, 58, 56) | 46.7 |
| Wrong claims | 1.3 (1, 0, 3), 0.7% | at most 10% | 3.0 (4, 2, 3), 2.4% | at most 10% |
| Cost | **$4.78** (4.91, 4.70, 4.74) | at most $4.28 | $4.60 (4.74, 4.61, 4.46) | at most $4.93 |
| Opus, Haiku | $3.38, $1.41 | | $2.95, $1.65 | |

Against Opus alone and the earlier setups:

| | buildbot: real, clear, cost | beets: real, clear, cost |
| --- | --- | --- |
| Opus alone (3 runs) | 149.3, 118.3, $5.71 | 103.7, 58.3, $6.57 |
| **This version** (3 runs) | **113%, 103%, 84%** | **115%, 95%, 70%** |
| Test scripts, `data/tasks-v39.md` (3 runs) | 105%, 97%, 67% | 102%, 90%, 63% |
| Skill, first draft (1 run) | 114%, 107%, 78% | 122%, 89%, 68% |

It also passes the stricter 90% lines for errors on both.

- **The skill did it by itself.** All six runs checked the setting, copied the fixed instructions, started the right number of helpers in one message, and made no empty requests. On mypy, Opus worked alone ($2.43).
- **Why it was dearer than with the test scripts: Opus printed too much while checking.** It took in 348-426k characters on buildbot and 240-284k on beets, against 158-216k and 128-196k with the scripts. The skill says at most 10 lines per finding. On buildbot, 70-92% of the ranges it printed were longer, some up to about 180 lines.
- **Why it ignored the limit** isn't tested. The scripts gave the same limit as a session-wide instruction, the skill as one line in a file. That may be the reason.
- **Printing more probably didn't find more.** Opus kept about the same share of the known errors its helpers reported: 77% here and 78% with the scripts on buildbot, 73% and 71% on beets (rough, matched by page and line).
- **Helpers reported more,** most clearly on beets: 163-167 known errors, against 137-162 with the scripts. The fixed instructions may be the reason. Page groups and the order of the runs also differ.
- **Haiku cost more on buildbot:** 6 to 9 of 40 helpers went over 100k tokens, against 1 to 3 of 42 with hand-cut groups. That's $0.23-0.35 per run.
- **A rough sum, not a test:** if Opus had read as little as with the scripts, buildbot would cost about $4.20, just under the limit.
- **Checks:** all costs match Claude Code's own within 1 cent, and no transcript mentions an answer key. The old answers, scored again, moved by 1% and -1%. All 20 planted errors were found in all three buildbot runs.
- **Spent:** $30.59 for the seven runs, $4.68 for scoring.
