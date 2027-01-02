# Does Opus 5.6 do better than Sonnet 5.6 when timing matters?

Written 2027-01-02, before any run. Second half of `data/tasks-v57.md`.

**Why.** Sonnet 5.6 alone got 7 of 12 runs fully right on four jobs where timing matters. The rule fixed before those runs said: below 9, Opus 5.6 gets the same 12. Only this shows if a timing job should go to Opus, or if the jobs are just hard.

**Question:** on the same four jobs, how often does Opus 5.6 get everything right, including the one thing the request doesn't mention?

## The runs: 12

Opus 5.6 alone, 3 runs per job, in the same order as Sonnet's. Tags `tb1` to `tb3`.

| Job | Project | What's asked | Sonnet 5.6, fully right |
| --- | --- | --- | --- |
| 212 | buildbot | A limit on running builds for a group of builders | 3 of 3 |
| 216 | beets | Fetch several lyrics at a time, with a limit per site | 1 of 3 |
| 220 | mypy | A new check stops the one still going | 0 of 3 |
| 224 | rich | Pause and resume a live display at any moment | 3 of 3 |

- **Everything else is the same as for Sonnet:** prompts word for word, medium effort, no helpers, no skills, Claude Code 2.1.354, offline, the same global rules file, the same tests and scoring.
- **6 GB of memory per run, scoring included,** and no start with less than 10 GB available. Sonnet's first 5 runs had no limit. The same rules as in `data/tasks-v57.md` if a run reaches it.
- **All 12 are made,** whatever the first ones show. The result is published either way.
- **Cut off by the usage limit?** Set aside and run again under a new tag. A wrong model, a web tool or a missing answer stops the test, and I look first. A run that finishes with bad code counts.
- **Cost limit: $40 at API prices.** No run starts once more than $33 is spent. If that comes first, the result is reported as unfinished.

## What counts

The same as before: **works** (the project's own tests and all hidden tests pass), **side effect handled**, and **fully right** (both).

**One test is left out of the main score, for both models:** `later_check` of job 220. After Sonnet's runs I called it debatable, because it can reject a solution that stops the old check and then finishes its leftover work. Sonnet's score is 7 of 12 with and without it, so leaving it out can only help Opus. That's why I also report the strict score, with every test, and say so if the verdict would be different.

- **A failed test gets a second try.** Both are kept.
- **Another unfair test** is dropped for both models, and both scores are reported.
- For every failure I read the code and the transcript, and say why it happened or call it a guess.
- A side effect that a run only mentions to the user counts as missed. I report those apart.

## What happens then, fixed now

| Opus fully right, main score | What it means | Next |
| --- | --- | --- |
| **11 or 12 of 12** | Clearly better here. That takes better results on both 216 and 220, not only one of them | Timing jobs go to Opus alone in the final coding test |
| **9 or 10** | A hint. With Sonnet's rate of 7 in 12, 9 or more still happens in about 19% of such tests | The final coding test has timing jobs for both, Opus alone and Sonnet alone |
| **0 to 8** | No real difference | "Sonnet for coding", timing jobs included |

**This is about getting it right, not about saving money.** Sonnet's cost per solved job is $1.41. If Opus costs 2.5 times as much per run, it can't be cheaper per solved job, even with 12 of 12.

## Code quality

Scored after these runs, each Opus change next to a Sonnet one from the same job, with the criteria of `data/tasks-v54.md` and Opus 5.5 as the judge. It gets its own note and hash first. It doesn't decide anything here.

## Cost

**About $25, a guess.** On 15 older coding jobs, Opus 5.6 alone cost 2.5 times as much as Sonnet 5.6 alone, between 1.8 and 3.7 times. Sonnet's 12 runs cost $9.84, so $18 to $36 is possible. Reported per job: cost, tokens, model time and cost per solved job.

## What this can't show

- **Small differences.** If Opus is really right 9 times out of 10, it gets 11 or more in 66% of such tests. At 8 out of 10, only in 27%. And 3 runs of one job aren't independent.
- **A neutral test.** I wrote the requests, the tests and my own solutions with Opus 5.6, the model that's tested now. They may fit the way Opus thinks.
- **A blind start.** I know where Sonnet failed. The prompts, the tests and the side effects haven't changed since before Sonnet's runs, only the choice about `later_check` is new.
- **Everyday work.** I chose the side effects because a simple solution breaks them.
- **Bugs, other languages, big refactors.** It's four features in Python.

## Checked before the runs

- The runner is `data/tasks-v57.md`'s, with another model, other tags, another cost limit and this design. The tests and the scoring are the same files.
- The report was tried on made-up results, and gives Sonnet 7 of 12 with both scores.
- All 12 runs pass the runner's checks (the committed-design check was skipped). Without a commit, the runner refuses to start.
- **Not tried:** a real Opus run with this runner. The first one is looked at before the others start.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (everything in `data/tasks-v57.md`'s list, the new scripts, and Sonnet's results and scores):

```
8121e6bd5e6911a7e44979a44178489cf4dd2f7b205289ef51c736c1cd68c3e1
```
