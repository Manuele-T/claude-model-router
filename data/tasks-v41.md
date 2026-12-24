# The 5.6 re-run: a third draft of the skill's docs check

Written 2026-12-24, before any run. Same models, Claude Code version (2.1.354), offline box, tasks, prompts and scoring as `data/tasks-v40.md`.

**Goal, unchanged:** Opus 5.6 at a cost closer to 5.5's, that still gains from splitting the work across subagents.

**Where it stands** (`data/tasks-v40.md`, the skill against Opus alone):

| | buildbot | beets | mypy |
| --- | --- | --- | --- |
| **First draft** (1 run each): real errors, cost | 114%, **78%** | 122%, 68% | 99%, **82%** |
| **Second draft** (2 runs each): real errors, cost | 107%, 59% | **72%**, 45% | 93%, **76%** |
| Needed | at least 80%, at most 75% | the same | the same |

- **First draft:** thorough, a bit too dear. Helpers listed what they had checked and found right, and Opus paid to read it.
- **Second draft:** cheap, but it missed too much on beets. Reports held only findings, and the helpers did less work on all three projects. That the wording caused it is likely, not proven.

**Question:** can helpers stay as thorough as in the first draft, without Opus paying to read their lists?

## What changes against the second draft

Only `docs-check.md`:

| | Second draft | Third draft |
| --- | --- | --- |
| **Report** | Only findings | Two parts with a marker line between them. Above it the findings, below it one short line per claim that was checked and is right |
| **What Opus reads** | The whole report | Only the part above the marker. The file gives the command |
| **How Opus checks** | "Don't go looking for errors the helpers missed" | Also: by reading only. Don't run the project or build something to make it run (one run on mypy spent about $0.80 on that) |
| **Where helpers can run in the foreground** | Reports come back in the conversation | Reports go to files there too, so Opus can skip the second part |

**Not changed:** page groups (300 doc lines, at most 25), two helpers per group, the starter, saving with the Write tool, at most 10 lines per finding, keeping minor findings.

## Runs

| Step | What | Goes on if |
| --- | --- | --- |
| **1. Small check** | The skill on the first quarter of beets' plugin pages (task 81), headless. Not scored | It follows `docs-check.md`, with at most 3 empty requests |
| **2. First runs** | The skill once on mypy, buildbot and beets | The same on all three, and cheaper than $5.10 on buildbot, $5.63 on beets (as in `data/tasks-v40.md`) and $2.16 on mypy (Opus alone) |
| **3. The other runs** | The skill once more on each | |
| **4. Scoring** | One blind packet per project | |

- **"Follows"** means the same as in `data/tasks-v40.md`, with two additions: at least 9 in 10 reports have the marker, and Opus doesn't print what's below it (at most 1 in 10 reports).
- **One missing report no longer stops the test,** if it's only one. The draft says to use the other helper's report. It stopped `data/tasks-v40.md` once.
- **Opus alone isn't run again:** buildbot and beets are the 3 runs each of `data/tasks-v31.md` and `data/tasks-v35.md`, mypy the 2 runs of `data/tasks-v40.md`.
- **Every finished run after the small check counts.** A run cut off by the usage limit is set aside and started again. A new wording means a new draft, a labelled note here, and new runs.

## It passes if

The lines are the same as in `data/tasks-v40.md`. On each project, against Opus alone:

| | Needed | buildbot | beets | mypy |
| --- | --- | --- | --- | --- |
| Real errors | at least 80% | 119.5 | 82.9 | 30.0 |
| Clear errors (without borderline) | at least 80% | 94.7 | 46.7 | 24.8 |
| Cost | at most 75% | $4.28 | $4.93 | $1.62 |
| Wrong claims | at most 1 in 10 claims | | | |

I report the stricter 90% lines too.

**How I'll read it, decided now:**

- **Passes on all three:** next is one full-size docs check in a normal chat. Only after that, and only if Manuele says yes, the draft goes into the skill.
- **Passes on buildbot and beets, and mypy misses only on cost:** the same, but the skill then says to use helpers only for docs checks of about 6,000 lines or more (buildbot has 5,987), and to let Opus do smaller ones alone. Between 2,300 and 6,000 lines nothing is tested. This is likely enough to settle beforehand: Opus alone is cheap on mypy ($2.16), and my guess for the skill there is about $1.70.
- **mypy misses on errors or wrong claims, or buildbot or beets fails:** the draft doesn't go in.
- **Did the idea work?** Separately from passing, I compare the helpers with both earlier drafts: requests per helper, known errors they reported, and how much Opus read.

## Scoring

Blind, by Opus 5.5, with the criteria and known-error lists used so far. Each packet has the two new answers and one old answer, to see if the judge has shifted. If its real errors move by more than 10%, I say so next to the results. Sentences that tell how many helpers read the pages are now removed too.

The known lists have grown a little since Opus alone was scored (3 borderline errors on beets), which can help the new runs by that much at most.

## Cost and time

| | Cost (a guess) |
| --- | --- |
| Small check | $1.60 |
| 6 runs | $20-22 |
| Scoring | about $5 |
| **Total** | **$27-29** |

About an hour, if no usage limit gets in the way. The 8 runs and the scoring of `data/tasks-v40.md` took 56 minutes.

## What this can't show

- **Small differences.** 2 runs per project, and runs of the same setup have differed by up to 46% in cost.
- **Which change did the work.** The draft is tested as a whole.
- **A full-size job in a normal chat.** All runs are headless.
- **The path where helpers run in the foreground.** The runs are told that helpers always run in the background, like a chat.
- **Whether helpers really checked** what they list below the marker. I look at how much they read, not at each line.
- **Other jobs,** such as summaries, audits or coding.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (draft skill, prompts, runner, scoring scripts, global rules):

```
3b3125ef2670f9c8d3d1bd346aa666ac640a9e50ddba0f5b45b734a47ab12725
```

## Results (2026-12-24): stopped after the first three runs, not scored

The gate stopped the test: mypy cost more than Opus alone, and 2 of its 16 reports had the marker line wrong. The other three runs and the scoring weren't done, because a better plan came out of looking at why (`data/tasks-v42.md`).

| One run each | mypy | buildbot | beets |
| --- | --- | --- | --- |
| Cost | $2.70 | $4.23 | $4.33 |
| Opus, Haiku | $1.24, $1.46 | $2.20, $2.03 | $1.94, $2.39 |
| Against Opus alone (75% allowed) | **125%** | 74% | 66% |
| Helpers over 100k tokens | 15 of 16 | 16 of 40 | 18 of 50 |

- **The idea half worked.** Opus read only the findings, and on the two big projects it cost less than in the first draft.
- **Haiku got dearer.** The lists below the marker were much longer than asked: a median of 64-72 lines per report, with code lines. That's the likely cause, not proven with one run each.
- **The lists aren't needed.** The helpers of `data/tasks-v39.md` wrote few or none, and still found as much as Opus alone.
- **Spent:** $13.64, with the small check.
