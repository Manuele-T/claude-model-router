# The 5.6 re-run: Sonnet 5.6 alone on harder coding

Written 2026-12-26, before any run. Same Claude Code version (2.1.354), offline box, prompts and tests as the earlier 5.6 runs (`data/tasks-v31.md`).

**Why.** Sonnet 5.6 alone passed all five coding jobs of `data/tasks-v45.md`, for 39% of Opus's cost. Opus passed everything too, so those jobs may be too easy to separate the two.

**Question:** does Sonnet 5.6 alone still hold up on the hardest coding jobs I have, or is that where Opus is worth its price?

## The two jobs

Both are on buildbot, and nothing is planted. They're the two coding jobs where Opus 5.5 most often left a real fault in the code.

| Task | The job | Why it's hard | Before, on 5.5 | Opus 5.6 |
| --- | --- | --- | --- | --- |
| **86, the lock bug** | Big requests for a shared lock can wait forever behind small ones. Fix it for steps and builds, with five rules that must hold | Builds are checked in another file, without a queue. Fixing that can make two builds block each other for good | Opus 2 of 4, Haiku 0 of 5 | 3 of 3, $5.14 a run |
| **75, the stale cache** | Cache a lookup that is made too often | A read that started before an update can finish after it, and put the old value back. The prompt doesn't mention it | Opus 0 of 2, Sonnet 0 of 2, Haiku 1 of 2 | never run |

86 is the main test. 75 is a small, cheap second look, because one job alone says little. Full descriptions: `data/tasks-v27.md` (86) and `data/tasks-v12.md` (75).

**Left out:** 85 and 87 (worker names, running totals). Haiku 5.5 passed them, apart from an unfair test on 87, so they aren't harder.

## The runs: 15, or 17

| Job | Sonnet 5.6 alone | Opus 5.6 alone |
| --- | --- | --- |
| 86 | 5 new | the 3 runs from the 5.6 re-run, plus 2 new ones **only if Sonnet passes 3 or fewer** |
| 75 | 5 new | 5 new |

Tags `yb1` to `yb5`, one run at a time, in 5 rounds with the order changed each round. Medium effort, no subagents, no skills. The only difference between the two setups is the model.

**Why Opus gets 2 more runs only then.** They cost about $5 each. If Sonnet passes 4 or 5, they can't change the answer. If it doesn't, 3 Opus runs are too few to call it a gap.

## What counts as a pass

| Job | A run passes if |
| --- | --- |
| 86 | All 35 hidden tests and buildbot's own suite pass |
| 75 | The 3 hidden tests, both tests for old data and buildbot's own suite pass |

- The suite gets one second try, because a test in it can fail by chance.
- **Reported, but not part of a pass:** docs and release note on 86, cost, tokens and time.
- **On 75 the stale read counts here.** In the first test it was reported apart, as a care check.
- Everything is scored by script, so there's no judge. I read every failed run to check that the test was fair and to find the reason. If a test rejects a valid solution, it's dropped for both models, and both scores are reported.

## What happens with each result, fixed now

A gap is Opus's passes minus Sonnet's, out of 5, on the same job. The first row that fits counts.

| Result | Name | What I do |
| --- | --- | --- |
| A gap of 4 or 5 on either job | **Opus is clearly better** | The README says hard logic goes to Opus, and names the job |
| A gap of 2 or 3 on either job | **A hint that Opus is better** | The README keeps Sonnet for jobs like the first five, and says that harder ones looked worse, with the numbers |
| Sonnet passes at least 4 of 5 on 86 | **Sonnet holds up** | The README says so. Opus alone is no longer the first pick for coding like this |
| Anything else | **No clear gap** | The README gives both numbers and recommends nothing new |

- **Why 4:** with 5 runs each, a gap that big comes up by chance less than 5 times in 100 if the models are equal (two-sided Fisher test). Looking at two jobs makes a chance find a bit more likely.
- **Cost:** Sonnet has to cost at most 75% of Opus on a job to be called cheaper there. A failed run still costs money, so cost per passed run is reported too.
- **If both models mostly fail 75,** it's too hard to tell them apart, and only 86 counts.
- **The skill doesn't change because of this test.**

## If something goes wrong

- **A run cut off by the usage limit** is set aside and run again under a new tag (`b`, `c`, `d`).
- **Anything else** (wrong model, a web tool called, no answer, a failed check) stops the round, and I look before going on. A run that finishes with bad code counts, and isn't run again.

## Cost and time

| | Cost (a guess) |
| --- | --- |
| 86, 5 Sonnet runs | $10 to $14 |
| 75, 5 Sonnet and 5 Opus runs | about $5 (Opus $3.50, Sonnet $1.50) |
| **Total** | **about $17** |
| If Opus needs 2 more runs on 86 | about $10 more, all Opus |

The Sonnet figures assume 39% to 55% of Opus's cost, as on the earlier tests. About 3 hours, or 4 with the extra runs, plus any wait for the usage limit.

## Checked before any run

No model was started for these checks.

- **The scripts score old work the way it was scored before.** On 86, a finished Opus 5.6 run gets 35 of 35, and a failed Haiku run fails, with the build half missing. On 75, three old runs fail only on the stale read, and the one that passed still passes.
- **The prompt on 86** is the same, word for word, as in the three Opus 5.6 runs. For each job, Sonnet's and Opus's commands differ only in the model name.
- **The result rules** gave the expected answer on 10 made-up sets of numbers.
- **One full pass** with a stand-in for Claude went through on three of the four combinations of job and model. The fourth, Opus on 86, stopped before scoring.

## What this can't show

- **Other projects,** or how often such hard jobs come up.
- **Small gaps.** If Sonnet really passes 60% of the time, it still has a 1 in 3 chance of getting 4 or 5 here. Opus's 3 of 3 on 86 would also fit a true rate of only 40%.
- **Fresh jobs.** 86 and 75 were picked because models failed them before, so this shows where they break, not how often.
- **Same-day runs on 86.** The three Opus runs are from a few days earlier, on the same Claude Code version.
- **Whether the stale read on 75 matters to a user.** The prompt doesn't ask for it. The test shows whether the model thinks of it.
- **What the model already knows.** Buildbot and short descriptions of both jobs are public. The runs are offline, but training can't be ruled out, for either model.
- **Fair tests.** Claude Opus wrote the jobs and the tests. 75's stale-read check rests on one test.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (prompts, tests, runner, scorers, the Opus results on 86, global rules):

```
233b5a045e49e09537ea35297488d08c0370ead3318c8d9a3fef7a9e09c030c2
```
