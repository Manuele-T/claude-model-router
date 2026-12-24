# The 5.6 re-run: does the skill do it by itself?

Written 2026-12-24, before any run. Same models, Claude Code version (2.1.354), offline box, tasks and scoring as `data/tasks-v39.md`.

**Goal, unchanged:** Opus 5.6 at a cost closer to 5.5's, that still gains from splitting the work across subagents.

**Where it stands:** in `data/tasks-v39.md`, Opus with Haiku helpers cost 33% and 37% less than Opus alone on two docs checks, with about the same number of real errors. But the test scripts did part of the work: the page groups were cut by hand, a Claude Code setting made Opus wait, and the reading rules were in the system prompt.

**Question:** does the skill get the same result with none of that help, also on a project it wasn't tuned on?

## What the draft skill changes

Only docs checks against code. Everything else in the skill stays as it is. `SKILL.md` gets one paragraph that points to a new file, `docs-check.md`:

| | The test scripts did this | The draft skill says this |
| --- | --- | --- |
| **Page groups** | Cut by hand, after seeing which helpers ran over 100k tokens | Doc lines ÷ 300, rounded up, at most 25 groups, long pages cut at a heading |
| **Helpers** | Two per group, same brief | The same |
| **Waiting** | A Claude Code setting | Start all helpers in one message and ask for them in the foreground. Where that isn't possible, run one shell command that waits until all are done |
| **What Opus reads** | Rules in the system prompt | The same rules in the skill: don't open the pages, then at most 10 lines per finding |
| **Minor findings** | Nothing | Keep every finding the code confirms, also when it looks minor. Something the docs only leave out isn't an error |

- **Why 300 lines:** in all earlier runs on the two projects, 0-1% of the helpers with at most 300 doc lines went over 100k tokens, and 16-32% of those with more. The rule gives 20 and 25 groups there, against 21 and 25 cut by hand. So it fits those two because it was made from them.
- **Why the waiting needs two ways:** in a normal chat, Claude Code always runs helpers in the background, and Opus can't ask for anything else. In a headless run it can.
- **The last row is new and hasn't been tested.** In the last test, Opus left out 3 or 4 clear errors per run on beets that its helpers had reported.

## Runs

| Step | What | Goes on if |
| --- | --- | --- |
| **1. Small check** | The skill on the first quarter of beets' plugin pages (task 81), headless, with helpers forced into the background as in a chat | It follows `docs-check.md`, and does at most 3 empty requests |
| **2. Chat check** | The same job in a normal chat, started by Manuele. Not scored | The same |
| **3. First runs** | The skill once on mypy, buildbot and beets | The same on all three, and cheaper than $5.10 on buildbot and $5.63 on beets (the means of `data/tasks-v38.md`, stage 2) |
| **4. The other runs** | Opus alone twice on mypy, then the skill once more on each project | |
| **5. Scoring** | One blind packet per project | |

- **mypy** is task 82: 2,294 lines of docs, 20 planted errors. No 5.6 run on it exists, and I didn't look at its older helper sizes when I made the 300-line rule.
- **Opus alone** on buildbot and beets are the 3 runs each of `data/tasks-v31.md` and `data/tasks-v35.md`.
- **The prompt** is the plain task with "Use the model-router skill." in front. No page groups, no number of helpers.
- **"Follows"** means: it opens `docs-check.md`, starts two helpers per brief and all in one message, the number of helpers is within 15% of the rule, it waits, and no helper loads the skill.
- **If a step fails,** everything stops and I look at why. A new wording gets a new hash, a labelled note here, and new runs.
- **After step 3, every finished run counts,** also one where the skill does something else. That's what a user would get. A run cut off by the usage limit is set aside and started again.

## It passes if

On each of the three projects, against Opus alone (these are the lines of `data/tasks-v36.md`, set on 2026-12-23 for a skill):

| | Needed | buildbot | beets | mypy |
| --- | --- | --- | --- | --- |
| Real errors | at least 80% | 119.5 | 82.9 | set by the new runs |
| Without borderline | at least 80% | 94.7 | 46.7 | set by the new runs |
| Cost | at most 75% | $4.28 | $4.93 | set by the new runs |
| Wrong claims | at most 1 in 10 claims | | | |

**These lines are looser than in `data/tasks-v39.md`,** which asked for 90%. On beets that test landed right on the 90% line, so with 2 runs passing it would be a coin toss. I report the 90% lines too.

**How I'll read it:**

- **Passes on all three:** the draft can go into the skill, if Manuele says yes.
- **Passes on buildbot and beets, not on mypy:** the sizing rule or the setup only works where it was tuned. It doesn't go in as a general rule.
- **Fails on buildbot or beets:** the skill can't do what the scripts did. I look at which step went wrong.
- **Only the waiting fails:** the rest may still be worth having, but that needs its own test.

## Scoring

Blind, by Opus 5.5, with the criteria and known-error lists used so far. Each packet has the new answers and one old answer, to see if the judge has shifted. If its real errors move by more than 10%, I say so next to the results. On mypy, planted errors count as real, as in `data/tasks-v24.md`.

**Also reported:** cost split by model, helpers over 100k tokens, empty requests, what Opus read before starting helpers, and the clear errors its helpers reported and it left out.

## Cost and time

| | Cost (a guess) |
| --- | --- |
| Small check and chat check | $3-4 |
| 8 runs | $24-32 |
| Scoring | about $8 |
| **Total** | **$35-44** |

## What this can't show

- **Small differences.** 2 runs per project, and runs of the same setup have differed by up to 27%.
- **Which rule did the work.** The draft is tested as a whole.
- **A full-size job in a normal chat.** The chat check is small, and the 8 runs are headless.
- **If the skill loads by itself** on these jobs. Every run names it.
- **Against Sonnet alone on mypy.** There's no such run on 5.6.
- **Other jobs,** such as summaries, audits or coding.
- **The same day.** Opus alone on buildbot and beets ran 1 to 3 days earlier.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (draft skill, prompts, runner, scoring scripts, global rules):

```
edb9a253c0832ee3c3fe221e5d1f3ea69fcbe45abd8741d878ef53429a386e24
```

## Changes after this was written

**1. Another way to make Opus wait (2026-12-24, decided after the small check and the first chat check, before any of the 8 runs).** The wait command worked in the headless check, but not in a normal chat. As soon as the first helpers reported, Claude Code moved the command to the background, and Opus was woken 12 times for nothing.

- **New wording:** where helpers can't run in the foreground, Opus starts one more Haiku helper, the starter. It starts all the others and waits for them. Every helper saves its report to a file, and Opus reads the files when the starter is done.
- **Checked on the same small job,** none of these count as results:

| | How Opus waits | Empty requests | Cost (Opus, Haiku) |
| --- | --- | --- | --- |
| Small check, headless | Wait command | 0 | $1.81 ($1.37, $0.44) |
| First chat check | Wait command | **12** | $2.04 ($1.64, $0.40) |
| Second small check, headless | Starter | 1 | $1.60 ($1.10, $0.50) |
| Second chat check | Starter | 1 | $1.45 ($1.10, $0.35) |

- **Two sentences were made clearer:** check that the files are there before starting the starter (after the second small check), and the starter doesn't reply while any helper is still running (after the second chat check, where it did that by itself).
- **The skill's 6 runs now use the starter too,** like a chat. Opus is told that helpers always run in the background. Opus alone runs as planned.
- **"Follows" now means:** at most one starter, which starts all helpers in one message and reports the right number of them.
- **Claude Code stays at 2.1.354** for runs and scoring, from its own folder, because the installed one updated itself to 2.1.358 during the first chat check.
- **Not changed:** the page groups, two helpers per group, the checking rules, the number of runs, the scoring and the lines for passing.
- **What this still can't show:** a job with 40 or 50 helpers in a normal chat. There, the starter's own helpers run in the background too, and it has to keep waiting. In the headless runs they run in the foreground.
- **The first hash was** `571903b78b15c9078c769973c2b2b758bbc62c6beb056d27beab8310355a4a6d`.


**2. Shorter reports, saved with the Write tool, and all 8 runs start again (2026-12-24, decided after the first three runs, before any scoring).** The test stopped after them, as the rule above says: on buildbot the starter reported 39 reports instead of 40.

| First three runs, skill only (`sk1`) | Followed the draft | Cost (Opus, Haiku) | Helpers over 100k tokens |
| --- | --- | --- | --- |
| mypy | Yes | $1.76 ($1.09, $0.67) | 1 of 16 |
| buildbot | One report missing | $4.46 ($2.86, $1.59) | 8 of 40 |
| beets | Yes | $4.46 ($2.33, $2.13) | 11 of 50 |

- **Why the report was missing:** the helper saved it with a shell command, and a guard hook on this computer took the words "rm -rf" in the report for a real command. Opus used the other helper's report, as the draft says.
- **Why Haiku cost more than with the test scripts** ($1.59 against $1.14 on buildbot), from the transcripts. Helpers make at least one more request after saving their report, with the report in their context. Groups of equal doc lines aren't equal work. Helpers work in smaller steps, and I don't know why. Reports are also longer (a median of 6,000 characters against 3,500 on buildbot), and about a third of that text lists claims that were right. Opus pays to read it.
- **New wording, two changes:** a report holds only the findings and one line naming the pages, and helpers save it with the Write tool.
- **Checked before the new runs:** of 132 reports saved so far, the hook would block 4 when saved with a shell command and none with the Write tool.
- **These three runs don't count,** although the rule above says every finished run does. That rule is for a fixed draft, and this is a new one. Their files are kept, and their answers haven't been scored.
- **What was known when deciding:** cost, helper sizes, and parts of the buildbot answer, read to see what the missing report had cost. Buildbot was heading for a miss on cost ($4.46, limit $4.28), so this change also helps the draft pass. My estimate for it is about $4.25.
- **New tags:** `sk3` and `sk4`, for all 8 runs.
- **Not changed:** the page groups, two helpers per group, the starter, the checking rules, the scoring, and the lines for stopping and passing.
- **The wrong part of the 300-line rule:** the limit of 25 groups gives beets about 333 lines per group, not 300. It stays, because more groups also means more helpers to pay for.
- **The second hash was** `71ac87f0d26eda36cbafbb5eba8e4d286231fb6582501563bb38691f3e669a5a`.

## Results (2026-12-24)

**It fails: buildbot passes, beets finds too few errors, and mypy misses the cost line by a hair.** Two runs per project with the second draft, scored blind.

| Skill against Opus alone | buildbot | beets | mypy | Needed |
| --- | --- | --- | --- | --- |
| Real errors | 160.0 (170, 150) against 149.3: 107% | 74.5 (73, 76) against 103.7: **72%** | 35.0 (35, 35) against 37.5 (39, 36): 93% | at least 80% |
| Clear errors | 110.0 (117, 103) against 118.3: 93% | 45.0 (44, 46) against 58.3: **77%** | 29.5 (29, 30) against 31.0 (33, 29): 95% | at least 80% |
| Cost | $3.35 (3.85, 2.84) against $5.71: 59% | $2.94 (2.86, 3.02) against $6.57: 45% | $1.63 (1.33, 1.94) against $2.16 (2.29, 2.02): **76%** | at most 75% |
| Opus, Haiku | $2.22, $1.13 | $1.73, $1.21 | $1.18, $0.45 | |
| Wrong claims | 1.5 per run (0.8%) | 2.0 (2.6%) | 0 | at most 10% |
| **Result** | **Passes** | **Fails on errors** | **Fails on cost** | |

- **Against the stricter 90% lines of `data/tasks-v39.md`:** buildbot and mypy reach them on errors, beets doesn't.
- **The skill did what its file says in all six runs:** right groups, two helpers each, the starter waited for all of them, one empty request, every report saved with the Write tool.
- **mypy, all four runs:** 20 of 20 planted errors.

**Why beets fell short: its helpers found less.** Known errors that the helpers reported, matched by page and line, so approximate. "Clear" in brackets:

| Helpers' reports | buildbot | beets |
| --- | --- | --- |
| Scripts helping (v39, 3 runs) | 224, 197, 177 (155, 147, 129) | 148, 136, 161 (60, 62, 63) |
| First draft (`sk1`, 1 run) | 223 (155) | 153 (61) |
| **Second draft (2 runs)** | 186, 185 (137, 129) | **110, 119** (50, 55) |

- **Opus wasn't the main cause.** It kept about 65% of what the helpers had on beets, against 65-78% in v39.
- **The helpers did less work with the second draft,** on all three projects: 16 requests per helper against 21 on buildbot, 12 against 20 on beets, 17 against 31 on mypy.
- **The likely reason is the new rule for short reports.** It was meant to shorten what Opus reads. Without having to list what was right, helpers may also check less. That's not proven: the first draft has one run per project, and Opus writes the brief anew each time.
- **The first draft probably found enough on beets.** Its answer isn't scored, but a rough count by page and line gives 139 known errors (58 clear). On the eight scored beets runs, the judge's number was 7-13% below that count for real errors and 0-6% below for clear ones. So about 121 to 129 real and 55 to 58 clear, for $4.46, under the $4.93 limit.

**Why mypy missed on cost:** in one of the two runs, Opus built a workaround to run mypy itself on every example in the docs. The draft says not to go looking for errors the helpers missed. Those 12 requests cost about $0.80 of its $1.94. The other run cost $1.33. The project is also small, so Opus alone is cheap there.

**What the shorter reports did for cost:** buildbot went from $4.46 to $3.35 and beets from $4.46 to $2.94. Part of that is the helpers' lost work, not only shorter reports.

- **Opus printed more than 10 lines per finding** in most cases (median 11 to 32 lines per printed range).
- **Checks:** all costs match Claude Code's own within 1 cent, and no transcript mentions an answer key. The old answers, scored again, moved by 1%, 1% and 0%.
- **Spent:** $20.15 for these 8 runs, $10.68 for the first three, $5.25 for scoring.

### The first draft, scored afterwards (2026-12-24)

The three runs that don't count (`sk1`) were scored the same way, to see if the rule for short reports caused the loss. One run per project, so this shows a direction, not a result.

| First draft against Opus alone | buildbot | beets | mypy |
| --- | --- | --- | --- |
| Real errors | 170 (114%) | **126 (122%)** | 37 (99%) |
| Clear errors | 127 (107%) | 52 (89%) | 30 (97%) |
| Cost (Opus, Haiku) | **$4.46 (78%)** ($2.86, $1.59) | $4.46 (68%) ($2.33, $2.13) | **$1.76 (82%)** ($1.09, $0.67) |
| Wrong claims | 5 of 196 (3%) | 9 of 136 (7%) | **5 of 42 (12%)** |
| With the same lines | Misses on cost | Would pass | Misses on cost and wrong claims |

- **The first draft finds more, most of all on beets:** 126 real errors against 73 and 76 with the second draft.
- **Most of that gap is minor errors.** Clear ones went from 52 to 44 and 46, borderline ones from 74 to 29 and 30.
- **The rule for short reports is still the likely cause, not a proven one.** Helpers did less work with it on all three projects, and on beets the gap is bigger than runs of one setup have differed there (88 to 120 in v39). But it's one run, and Opus wrote a different brief each time.
- **The first draft also makes more wrong claims,** on all three projects. On mypy, most of them are about details the docs leave out.
- **Neither draft passes everywhere.** The first is thorough and a bit too dear, the second cheap and misses too much on beets.
- **Checks:** the old answers, scored again, moved by 1%, 1% and 0%. One sentence that hinted at how the work was split was taken out of the buildbot answer before judging. Scoring cost $5.78.
