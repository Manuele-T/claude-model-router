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
