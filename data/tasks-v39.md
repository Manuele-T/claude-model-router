# The 5.6 re-run: cutting the two avoidable costs

Written 2026-12-24, before any run. Same models, Claude Code version (2.1.354), offline box, tasks and scoring as `data/tasks-v38.md`.

**Goal, unchanged:** Opus 5.6 at a cost closer to 5.5's, that still gains from splitting the work across subagents.

**Starting point:** stage 2 of `data/tasks-v38.md`. Two Haiku helpers per page group, and an Opus that reads less and checks each finding on at most 10 lines. It found about as much as Opus alone, with few false claims, but cost too much:

| Means of 3 runs | buildbot | limit | beets | limit |
| --- | --- | --- | --- | --- |
| Cost of one run | $5.10 | $4.28 | $5.63 | $4.93 |
| Extra paid because helpers went over 100k tokens | $0.72 | | $1.34 | |
| Opus re-reading its conversation when woken by a helper | $0.46 | | $0.61 | |
| Cost without those two (a sum, not a test) | $3.92 | | $3.68 | |

**Question:** if both costs are removed, does it stay under the limit and still find as much?

## The two changes

**1. Smaller page groups where helpers ran over.** Haiku costs five times as much for a request over 100k tokens. It was mostly the same groups each time.

- **Rule:** a group is cut in two if more than half of its earlier medium-effort helpers went over 100k (11 helpers per group on buildbot, 7 on beets).
- **buildbot:** groups 4, 6, 9, 13 and 14, so 16 groups become 21, with **42 helpers**.
- **beets:** groups 2, 4, 5, 6, 10, 12, 13, 14 and 15, so 16 become 25, with **50 helpers**.
- **Where they're cut:** between two pages, where the bigger half is smallest. The other groups stay as they are. All groups are in `data/splits-v39.txt`.

**2. Opus waits for all helpers.** Until now helpers ran in the background, and Opus was woken by nearly every one that finished (up to 29 times in a run). With Claude Code's setting `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1`, Opus waits and gets the reports together.

- **It worked before:** in an older run (`t81-C16v2`), 16 helpers ran this way. All 16 reports reached Opus in one request.
- **Not known yet:** whether it works with 50 helpers on this version. That's checked first, see below.
- **One sentence is added to the prompt,** "Start them all in one message", because helpers started in two messages would now run one batch after the other.

`scripts/offline-group/claude` makes these changes. The rest is as in stage 2.

**Why both at once:** each has its own measure in the transcripts (helpers over 100k, and Opus requests that do nothing but note a finished helper), so their effect on cost can be told apart. Their effect on the errors found can't.

## Runs

| Step | What | Goes on if |
| --- | --- | --- |
| **Small check** | Opus starts 50 Haiku helpers, each sending back a long list of numbers | Opus waits for all of them, does at most 2 empty requests, and at least 45 reports arrive whole |
| **First runs** | 1 on buildbot, 1 on beets (tag `tw1`) | On both: at most 3 empty requests, at most a quarter of the helpers over 100k, and cheaper than stage 2's mean ($5.10 and $5.63) |
| **The other runs** | 2 more on each (`tw2`, `tw3`), order mixed | |
| **Scoring** | One blind packet per codebase | |

If a step fails, everything stops and I look at why before anything else runs. The first runs count as part of the 3.

**A run counts** only with the right number of helpers, all Haiku at medium effort, and none in the background. A run cut off by the usage limit is set aside and started again.

## The goal is met if

The same lines as `data/tasks-v38.md`, on the mean of 3 runs, on each codebase:

| | buildbot | beets |
| --- | --- | --- |
| Real errors, at least (90% of Opus alone) | 134.4 | 93.3 |
| Without borderline, at least (90%) | 106.5 | 52.5 |
| False, at most | 9 | 9 |
| Cost, at most (75% of Opus alone) | $4.28 | $4.93 |
| More real errors than Sonnet alone | 121.0 | 66.0 |

**What can go wrong:** the stage 2 runs with the most helpers over 100k also found the most errors (173 on buildbot, 114 on beets). So smaller groups may find less. On beets there's no room for that: stage 2 had 52.3 without borderline, and 52.5 are needed.

**How I'll read it:**

- **Goal met on both:** this is the setup to turn into skill wording, then test through the skill.
- **Cheap enough, but too few errors:** the long contexts were buying errors, and I say so.
- **Still too expensive:** the two costs weren't the whole story, and tuning this setup further isn't worth it.
- **Met on one codebase only:** the goal isn't met.

## Scoring

Blind, by Opus 5.5, with the criteria and known-error lists used so far. Each packet has the 3 new answers and an old one (`C16q1`), which keeps its first score. If its real errors move by more than 10%, I say so next to the results.

**Also reported:** cost split by model, what the over-100k requests cost, empty requests, how many known errors the helpers reported, how many Opus dropped, and time.

## Cost and time

| | Cost (a guess) |
| --- | --- |
| Small check | $1-2 |
| 6 runs | $23-29 |
| Scoring | about $6 |
| **Total** | **$30-37** |

Stage 2 took about 3 hours, with a wait for the 5-hour limit in it. This should be similar.

## What this can't show

- **Whether the page groups work elsewhere.** They were cut after seeing which helpers ran over on these two codebases. A skill would need a rule that works beforehand, for example a size limit per group.
- **Which of the two changes affects the errors found.**
- **Small differences.** Runs of the same setup differed by up to 26% in stage 2.
- **Whether the waiting works in every place Claude Code runs.** It's tested in headless runs only.
- **Other kinds of tasks,** such as summaries, audits or coding.
- The runs it's compared with are from the days before, not mixed in with these.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run:

```
bc7678dacf8b516e3dadf41b8f6db106d1bfcd675070c313f56d3c1389954859
```

## Changes after this was written

**1. The limit on helpers over 100k no longer stops the test (2026-12-24, decided after the first two runs, before any scoring).** The test stopped after them, as the rule above says: on beets, 15 of 50 helpers went over 100k tokens, and at most 12 were allowed.

| First run | buildbot | beets |
| --- | --- | --- |
| Empty Opus requests | 0 | 0 |
| Helpers over 100k | 3 of 42 | **15 of 50** |
| Extra paid for that (stage 2 mean) | $0.07 ($0.72) | $0.50 ($1.34) |
| Cost | $4.19 | $4.48 |
| Opus, Haiku | $2.98, $1.21 | $2.57, $1.92 |

- **Why go on:** the limit counted helpers, but the test is about cost, and most of the 15 only just went over. Both runs are under the cost limit of the goal.
- **What was known when deciding:** cost and helper sizes, not the errors found. Neither answer had been scored or read.
- **Changed:** only this rule, in the runner. The hash above is the new one. The first one was `b01ba8f5b569d1cb66182d8f0a43862ddad1cfaf1143d6b61fce20c8df24805f`.
- **Not changed:** the setup, page groups, prompts, number of runs, scoring and the lines for meeting the goal. The two finished runs count.

## Results (2026-12-24)

**The goal is met on buildbot and missed on beets, by one clear error over three runs. So by the rule above, it isn't met.** Means of 3 runs:

| | buildbot | needed | beets | needed |
| --- | --- | --- | --- | --- |
| Real errors | 156.3 (166, 151, 152) | 134.4 | 106.0 (120, 88, 110) | 93.3 |
| Without borderline | 114.7 (121, 117, 106) | 106.5 | **52.3** (56, 52, 49) | 52.5 |
| False | 2.3 (3, 0, 4) | at most 9 | 7.3 (6, 1, 15) | at most 9 |
| Cost | $3.81 (4.19, 3.65, 3.60) | at most $4.28 | $4.12 (4.48, 3.74, 4.13) | at most $4.93 |
| Opus, Haiku | $2.67, $1.14 | | $2.48, $1.64 | |
| More real errors than Sonnet alone | yes (121.0) | | yes (66.0) | |

- **Cost:** 33% and 37% lower than Opus alone ($5.71 and $6.57), and 25% and 27% lower than stage 2 of `data/tasks-v38.md`.
- **Errors:** about the same as stage 2 (155.3 and 102.0, without borderline 115.3 and 52.3). Smaller groups didn't cost errors that can be seen with 3 runs. Against Opus alone, real errors are about equal (149.3 and 103.7), but without borderline they're 3% and 10% lower.
- **Both fixes worked.** Opus made no empty requests in any run (9 to 29 before). Requests over 100k tokens cost $0.05 and $0.28 extra per run, down from $0.72 and $1.34.
- **Part of why beets is short:** Opus left out clear errors that its helpers had reported, 3, 4 and 4 in the three runs (matched by page and line, then read by hand). It dropped some because it thought the docs were right, and one run says it left out "a few low-impact claims". One more kept error in total would have been enough. A gap this small can also be chance.
- **Checks:** all six runs had the right helpers, all costs match Claude Code's own within 1 cent, and no transcript mentions an answer key. The old answers, scored again, moved by 1% and 0%.
- **Spent:** $23.79 for the runs, $1.64 for the small check, $5.39 for scoring.
