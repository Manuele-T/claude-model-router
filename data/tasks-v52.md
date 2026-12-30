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

## Results (2026-12-30)

**Both setups land on "Half": all 24 runs passed, both cost less than the 75% line, but the side effect on 86 is handled too rarely.** Neither was dropped after round 1.

| Mean of 3 runs | Haiku in chunks, then Opus review (HL) | Sonnet, then Opus review (SL) | Opus alone (earlier runs) | Sonnet alone (runs 1 to 3) |
| --- | --- | --- | --- | --- |
| 56 | $0.48 (Haiku $0.08, Opus $0.40) | $0.85 (Sonnet $0.50, Opus $0.35) | $1.26 | $0.50 |
| 83 | $0.78 (Haiku $0.12, Opus $0.67) | $1.17 (Sonnet $0.69, Opus $0.48) | $1.57 | $0.69 |
| 86 | $1.76 (Haiku $0.20, Opus $1.56) | $3.34 (Sonnet $2.08, Opus $1.25) | $5.14 | $2.08 |
| **Main jobs added up** | **$3.02** (Haiku $0.39, Opus $2.63) | **$5.36** (Sonnet $3.27, Opus $2.08) | $7.97 | $3.27 |
| **Share of Opus alone** | **38%** | **67%** | | 41% |
| 75 | $0.52 (Haiku $0.06, Opus $0.46) | $0.69 (Sonnet $0.25, Opus $0.44) | $0.93 | $0.25 |
| Runs that pass | 12 of 12 | 12 of 12 | 14 of 14 | 12 of 12 |
| Side effect on 75 handled | 3 of 3 | 3 of 3 | 4 of 5 | 0 of 3 |
| Side effect on 86 handled | **0 of 3** | **1 of 3** | 2 of 3 | 0 of 3 |

Every run passed, so the cost per solved job is the same as the cost per run (3 of 3 on each job).

### What the review did

| | On Haiku's code | On Sonnet's code |
| --- | --- | --- |
| 56 | passed before the review too (3 of 3) | changed nothing in 3 of 3 |
| 83 | passed before the review too (3 of 3) | changed something in 2 of 3 |
| 86 | **0 of 3 passed before** (22 of 35 hidden tests each time), 3 of 3 after | fixed the side effect in 1 of 3 |
| 75 | **0 of 3 passed before,** 3 of 3 after | fixed the side effect in 3 of 3 |

- **Haiku needs the review on the harder jobs.** On 86 it never made waiting builds join the queue. Opus added that each time, which is why its review costs most there.
- **It also found faults the tests don't cover.** In Haiku's code for 83, `?keep=true` compared a number column with a boolean, which PostgreSQL rejects (I checked the SQL it produces, not a real server). In one run a database method lacked its decorator (I checked the code).
- **On Sonnet's code for 56 the review was money for nothing.**

### Why the side effect on 86 was missed

**The review fixes what it's warned about, and rarely finds a side effect by itself.** I looked at this after the runs, in the first session's final answers:

| The 12 runs on 75 and 86 | Side effect handled at the end |
| --- | --- |
| The first session had warned about it | 6 of 6 |
| It hadn't | 1 of 6 |

- **This is a hint, not proof.** Five of the six warned runs are on 75 and only one is on 86, so 75 may simply be easier to fix.
- **With Haiku on 86, the review itself brought it in.** Before the review the side-effect test passes in all three runs, because builds didn't queue at all. After Opus added the queue it fails in all three. In one of them Opus describes the problem in its answer and leaves it.

### Did the split hold?

**Yes: none of Haiku's 879 requests was over 100k tokens,** and the biggest had 67k. Haiku's plans had 4 to 8 chunks.

### Time and tokens

| Minutes per run (work time) | HL | SL | Opus alone |
| --- | --- | --- | --- |
| 56 | 6.5 | 5.2 | 3.8 |
| 83 | 10.9 | 6.5 | 4.0 |
| 86 | 24.7 | 34.8 | 19.6 |
| 75 | 7.5 | 4.1 | 4.0 |

**Both are slower than Opus alone.** Cache reads are 88-92% of the tokens. They're 12-13% of Opus's cost and 29% of Haiku's.

**Size of the change, added lines (mean):**

| | HL | SL | Opus alone | Sonnet alone |
| --- | --- | --- | --- | --- |
| 56 | 522 | 357 | 398 | 357 |
| 83 | 513 | 442 | 454 | 408 |
| 86 | 1,163 | 996 | 1,601 | 793 |
| 75 | 271 | 148 | 207 | 97 |

### Checks

- No run was cut off or repeated, the right models ran and no web tool was used. The fixed files didn't change during the test.
- **Costs:** 21 of 24 match Claude Code's own within 1 cent. The three Haiku runs on 86 are 1.4 to 1.6 cents higher in Claude Code: it counts some Haiku use that isn't in the transcripts, and I don't know what. The tables use Claude Code's figures.
- **Reading outside the script:** 10 commands counted in 24 runs. The counter misses reads inside longer commands, and in one run Opus reported some itself.
- **Spent:** $18.19 (Opus $16.83, Haiku $1.36).

**How to read it.** With tests as the measure, Haiku in chunks plus one Opus review did the work for 38% of Opus alone, and for a bit less than Sonnet alone. For logic where a side effect would hurt, neither setup is safe yet. It's one project, 3 runs per job, and both side effects were known when I wrote the review prompt, so nothing goes into the skill before a test on new jobs. How well the code is written isn't scored yet.
