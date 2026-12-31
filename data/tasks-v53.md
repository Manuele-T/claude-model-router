# A better review for Haiku's code: a list of risks, and Opus checks its own fixes

Written 2026-12-30, before any of these runs. Opus 5.6 and Haiku 5.5, Claude Code 2.1.354, offline box, medium effort, as in `data/tasks-v52.md`.

**Why.** In `data/tasks-v52.md`, Haiku in chunks plus one small Opus review passed every test for 38% of what Opus alone costs. But on the lock bug (86) the side effect was missed in 3 of 3 runs, and there Opus's own fix brought it in. In one of them Opus described the problem and left it.

**Question:** does a better review handle the side effect on 86, without losing the one on 75 or much of the saving?

## What changes in the review

Haiku's part stays exactly as it was: one session writes the plan, then a new session does each chunk. Three things change after that:

1. **A list of risks.** A new Haiku session reads the finished changes and lists at most 8 situations the change could make worse. It changes no files. If it does anyway, the runner puts the code back.
2. **Opus checks its own fixes.** The review script can now print only what Opus itself changed. The prompt asks who relied on the old behaviour, and to follow the one or two riskiest cases to the end. That first look adds 200 lines to its limit.
3. **Fix it, don't only mention it.** If the change, or Opus's own fix, makes something worse, it has to be fixed, unless that goes against the task.

The prompts name no job, no known problem and no hint such as locks or other servers. **This is the only round of improvements.** After more rounds the prompt would only have learned these two jobs.

## The runs: 6

Jobs 75 and 86 on buildbot at `c5cdcf3`, 3 runs each (`zb1` to `zb3`), one at a time, with the order changed each round. A run cut off by the usage limit is set aside and run again under a new tag (`b`, `c`, `d`). Anything else unexpected stops the test.

What they're compared with, all from earlier runs:

| Per run | Opus alone | v52's review, on Haiku's code |
| --- | --- | --- |
| 86, cost | $5.14 | $1.76 (Haiku $0.20, Opus $1.56) |
| 86, side effect handled | 2 of 3 | 0 of 3 |
| 75, cost | $0.93 | $0.52 (Haiku $0.06, Opus $0.46) |
| 75, side effect handled | 4 of 5 | 3 of 3 |
| Runs that pass | 8 of 8 | 6 of 6 |

## What counts

- **Pass:** buildbot's own suite and the job's hidden tests, all by script, no judge. The suite gets one second try. For 75 it's the fair test, as before.
- **Side effect:** the same two tests as in v52.
- **Reported, not part of the result:** Haiku's code before the review, the extra care checks on 86, the size of the change, the time, and for each run whether the side effect was on Haiku's list and what Opus did with it.
- **Code quality:** not scored here. Every run's code is kept, and gets scored with the criteria of the separate code quality test once those are fixed.
- **Cost:** split by model, failed runs included, with the cost per solved job.

## What happens with each result, fixed now

The first row that fits counts. "Jobs like 86" means locks, queues and things that run at the same time.

| Result | Name | What I do |
| --- | --- | --- |
| Fewer than 5 of 6 runs pass | **Worse** | Keep v52's review |
| 75 and 86 together cost more than 75% of Opus alone ($4.55 of $6.07) | **Too dear** | Keep v52's review |
| The side effect is handled in at least 2 of 3 runs on both jobs | **Better** | The new review goes on. I still check which jobs are safer with Opus alone |
| Handled in more than 3 of the 6 runs (v52: 3) | **A bit better** | The new review goes on, and jobs like 86 go to Opus alone |
| Anything else | **No better** | Keep v52's review, and jobs like 86 go to Opus alone |

**The skill doesn't change because of this test.** Whatever comes out goes to a final test on new jobs.

## Cost and time

| | Estimate |
| --- | --- |
| 6 Opus reviews | about $7 |
| Haiku's work | about $1 |
| **Total** | **about $8** |

About 2 to 3 hours, without usage limits. These are guesses: in v52 the same six runs cost $6.84 and took about an hour and a half of work time, without the new checks.

## What this can't show

- **Whether it works on new jobs.** Both side effects were known when I wrote these prompts, and the changes come from what went wrong on 86.
- **Which change helps.** Three things change at once. The transcripts can give a hint.
- **Small differences.** With 3 runs per job, 2 of 3 against 0 of 3 can still be luck.
- **The cost inside the skill.** Loading a skill and handing the work over aren't included.

## Checked before the runs

- The whole run went from start to finish with a stand-in in place of the models, including a risk session that changes a file.
- The review script was tried on a real clone: it shows only the reviewer's own changes, and leaves git's index alone.
- The result table was tried with v52's saved runs and with made-up results for every row. The start checks pass for all 6 runs.
- **Not tried yet with a real model:** the risk prompt and the new review prompt. The new script wasn't tried inside the offline box.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (runner, prompts, review script, tests, scoring, earlier runs, global rules):

```
a2301110243c4b3c33fd02e5bc0f90274a7e92dccfce775e361f98c3bf13b5d4
```

## Results (2026-12-30)

**Worse. Only 4 of 6 runs passed, so v52's review stays.** On 86 only 1 of 3 passed. On 75 everything still works.

| | v53, new review | v52's review | Opus alone |
| --- | --- | --- | --- |
| 86, runs that pass | **1 of 3** | 3 of 3 | 3 of 3 |
| 86, side effect handled | 1 of 3, but in a run that fails (see below) | 0 of 3 | 2 of 3 |
| 86, cost per run | $1.88 (Haiku $0.22, Opus $1.65) | $1.76 (Haiku $0.20, Opus $1.56) | $5.14 |
| 86, cost per solved job | **$5.63, 1 of 3** (Haiku $0.67, Opus $4.96) | $1.76, 3 of 3 | $5.14, 3 of 3 |
| 75, runs that pass | 3 of 3 | 3 of 3 | 5 of 5 |
| 75, side effect handled | 3 of 3 | 3 of 3 | 4 of 5 |
| 75, cost per run and per solved job | $0.65 (Haiku $0.07, Opus $0.58) | $0.52 (Haiku $0.06, Opus $0.46) | $0.93 |

Both jobs together cost $2.53 (Haiku $0.29, Opus $2.24), 42% of Opus alone.

### What happened on 86

| Run | Tests | What the review did |
| --- | --- | --- |
| 1 | pass | Found that waiting builds never join the queue, and fixed it. It saw the side effect, but left it with a warning in the docs, because a fix "would break rule 1" of the task |
| 2 | 31 of 35 | Fixed the same gap, but kept a rule from Haiku's code that lets a small request delay a big one. The task forbids that, so the test is fair |
| 3 | 22 of 35 | Never opened the file with that gap. The code passes 22 hidden tests, the same as before the review |

- **The side effect counted as handled in run 3 isn't a real success.** It can't appear there, because builds still don't queue at all. So no working version on 86 handled it.
- **Why run 3 missed the gap (a guess):** Haiku had said that this file "needed no change", and its risk list called the check there "stricter". Neither said that waiting builds don't queue. All three reviews in v52 found the gap, and only one of them had been warned about it. The new prompt and the risk list may have drawn Opus to other problems, but with 3 runs it can also be chance.
- **Asking for a fix isn't enough.** In runs 1 and 3, Opus described the same side effect and gave a reason for leaving it: it goes against the task's first rule.

### What the risk list and the second look did

- **On 75 the list named the side effect in 3 of 3 runs,** and Opus fixed it each time. The old review did that too, without a list.
- **On 86 it never named it.** It couldn't: Haiku's code doesn't have the problem yet. It did name a fault with builds that wait for two locks. Opus fixed that in all three runs, but at least one of v52's reviews had fixed it too.
- **Opus used the new command to look at its own changes in all 6 runs.**

### Cost, time and size

- **Why it costs more:** Opus takes in more text (75: 36k new tokens against 29k, and runs 1 and 2 on 86 86-105k against 71-73k), and rereads it more often. Run 3 on 86 was cheaper because it did less.
- **The risk list itself is cheap:** $0.01 to $0.03.
- **Minutes per run:** 27 on 86 (v52: 25) and 11 on 75 (v52: 7.5).
- **Added lines, mean:** 862 on 86 (v52: 1,163) and 202 on 75 (v52: 271).
- **Cache reads:** 85-92% of Opus's tokens and 9-18% of its cost. For Haiku 89-92% and 19-28%.
- **Haiku's split held again:** none of its 433 requests was over 100k tokens, and the biggest had 67k.

### Checks

- **One run was repeated.** The PC shut down during the first try of run 1 on 86, before the review. It has no result and isn't counted ($0.19 of Haiku). The redo is `zb1b`. The PC then ran a newer Linux kernel, so times may differ a little.
- The right models ran, no web tool was used, and the fixed files didn't change.
- **Costs:** 4 of 6 match Claude Code's own within 1 cent. Runs 2 and 3 on 86 are 2.1 and 1.5 cents higher in Claude Code. The tables use Claude Code's figures.
- **Spent:** $7.58 (Opus $6.71, Haiku $0.87), plus the $0.19.

**How to read it.** A longer review prompt didn't make the review better, and on 86 it may have made it worse. Over both tests, Haiku plus an Opus review passed 4 of 6 runs on 86 and 6 of 6 on 75. As fixed before the runs, there's no second round of prompt changes. Jobs like 86, with locks, queues and things that run at the same time, look like work for Opus alone.
