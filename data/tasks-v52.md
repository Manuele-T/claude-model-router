# Cheaper coding on 5.6: a cheaper model writes, Opus only reviews

Written 2026-12-29, before any of these runs. Opus 5.6, Claude Code 2.1.354, offline box, medium effort, as in `data/tasks-v46.md`.

**Why.** On coding, delegating no longer pays with Opus 5.6. On three jobs, the skill's mode 3 (Opus writes a brief, Haiku codes, Opus reviews) cost $3.93 (Opus $3.53, Haiku $0.40), against $3.05 for Opus alone. Opus's brief was the biggest part: $2.37. Opus 5.6 reads most of the code before it hands the work over.

**Question:** if Opus writes no brief and reads little in its review, is the work still good, for at least a quarter less than Opus alone?

## The two setups

| | Who writes the code | Then |
| --- | --- | --- |
| **SL** | Sonnet 5.6, straight from the task's prompt | One small Opus 5.6 review |
| **HL** | Haiku 5.5: one session writes a plan in 2 to 8 chunks, then a new session does each chunk | The same review |

- **SL starts from Sonnet runs I already have,** runs 1 to 3 of each job from `data/tasks-v45.md` and `data/tasks-v46.md`. Their cost is counted in full, though it isn't spent again.
- **Haiku is split because it costs five times as much on requests over 100k tokens.** As a safety net, Claude Code is also set to shorten Haiku's conversation at 100k.
- **The review:** Opus gets the task, the other session's final answer and a script. The script prints the changes, and at most 300 to 900 more lines of code. The prompt asks two general things: does the work do everything, and does the change cause a new problem in a situation the task doesn't mention? Opus fixes what it finds. The prompt names no job and no known problem.
- The script is a request, not a lock: Opus can still open files another way. I count how often it does.

## The jobs

All on buildbot at `c5cdcf3`.

| Task | The job | Opus alone, per run | Sonnet alone, runs 1 to 3 | Used for |
| --- | --- | --- | --- | --- |
| 56 | API endpoint that stays fast with millions of builds | $1.26 | $0.50 | cost, tests |
| 83 | Feature across the database, API, cleanup job and docs | $1.57 | $0.69 | cost, tests |
| 86 | The lock bug | $5.14 | $2.08 | cost, tests, side effect |
| 75 | The stale cache | $0.93 | $0.25 | side effect |

**The three main jobs (56, 83, 86) cost $7.97 with Opus alone,** so the 75% line is $5.98. Job 86 is 64% of that total, so it weighs the most. 75 is too small to delegate for the money. It's here because Sonnet left a side effect in it.

**The two side effects** are the ones described in `data/tasks-v46.md`. Each now has a test:

| | Sonnet 5.6 alone | Opus 5.6 alone |
| --- | --- | --- |
| 75: another server changes the project | handled in 0 of 5 | 4 of 5 |
| 86: a build waits for one it started | 0 of 5 | 2 of 3 |

The test for 75 is new. In `data/tasks-v46.md` I'd only read this from the code, and the test gives the same counts. All six saved Sonnet runs used here on 75 and 86 have the problem, so a review has something to find.

## The runs: 24

2 setups, 4 jobs, 3 runs each (`za1` to `za3`), one at a time, in 3 rounds with the order changed.

- **After the first Haiku run (83):** if more than 10% of its requests are over 100k tokens, the split doesn't hold. Everything stops and I look.
- **After round 1 (8 runs):** a setup is dropped if its three main jobs cost more than Opus alone, or if two of the three fail.
- A run cut off by the usage limit is set aside and run again under a new tag (`b`, `c`, `d`). Anything else unexpected stops the test, for example a plan with more than 8 chunks.

## What counts

- **Pass:** buildbot's own suite and the job's hidden tests, all by script, no judge. The suite gets one second try. For 56 it's the corrected test, and for 75 the fair one, as in the earlier rounds.
- **Reported, not part of a pass:** the extra care checks on 83 and 86, and Haiku's work as it was before the review.
- **Code quality:** the size of each change is reported, next to Opus alone and Sonnet alone. How well the code is written (complexity, duplication, fit with the project, with a blind judge) isn't part of this result. Every run's code is kept, and gets scored with the criteria of the separate code quality test once those are fixed.
- **Cost:** split by model, failed runs included, with the cost per solved job.

## What happens with each result, fixed now

For each setup on its own. The first row that fits counts.

| Result | Name | What I do |
| --- | --- | --- |
| Fewer than 8 of the 9 main runs pass, or one job fails twice | **Drop** | The setup isn't good enough |
| It costs more than 75% of Opus alone on the three main jobs | **Too dear** | Coding stays with Opus or Sonnet alone |
| The side effect is handled in at least 2 of 3 runs on both 75 and 86 | **Works** | A second test on jobs it has never seen, before the skill changes |
| Handled in at least 2 of the 6 runs | **Half** | No rule yet. I look at what the review missed |
| Anything else | **No gain** | For SL: Sonnet alone does the same for less. For HL: compared with Sonnet alone on cost |

**The skill doesn't change because of this test alone.**

## Cost and time

| | Estimate |
| --- | --- |
| 24 Opus reviews | about $17 |
| Haiku's work, 12 runs | about $3 |
| **Total** | **about $20** |

About 3 to 5 hours, without usage limits. These are guesses: earlier Opus reviews on 56 and 83 cost $0.49-0.74, and 86 has never been reviewed this way. If a setup is dropped after round 1, it costs less.

## What this can't show

- **Whether it works on new jobs.** I knew both side effects when I wrote the review prompt. It's kept general, but only other jobs can prove it.
- **The cost inside the skill.** Loading a skill and handing the work over aren't included.
- **Which change helps.** Mode 3 had a brief and a free review. Both change here at once.
- **Whether the code is as well written.** Passing tests doesn't show that (see Code quality above).
- **Small differences.** 3 runs per job and setup, one Python project.

## Checked before the runs

- Both setups ran from start to finish with a stand-in in place of the models. The scoring, the result table and the start checks for all 24 runs work.
- The review script works inside the offline box.
- **Not tried yet with a real model:** the plan and chunk prompts, the review prompt, and the safety net at 100k.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (runner, prompts, review script, Sonnet's saved work, tests, scoring, global rules):

```
7b70c6f571e03c73ec4cce8c1da50bfc5cb7d8f5031700194983b8afbc29173e
```
