# Does Sonnet 5.6 miss hidden side effects when timing matters?

Written 2027-01-01, before any run.

**Why.** Sonnet 5.6 alone has passed every fair coding test so far, usually for less than half of what Opus 5.6 costs. The one reason left to give a job to Opus is timing: locks, queues, threads, two things at once. That reason rests on two side effects, on jobs 75 and 86. Opus 5.6 handled them in 6 of 8 runs, Sonnet in 0 of 10. I found both after the runs, so it's only a hint.

`data/tasks-v56.md` also showed that choosing between the two costs money. If Sonnet handles these cases well enough, the choice isn't needed.

**Question:** on four new jobs where timing matters, how often does Sonnet 5.6 get everything right, including one thing the request doesn't mention?

## The jobs

The four features from `data/tasks-v56.md` where timing matters. Same prompts, word for word. They stay private until the test is done.

| Job | Project | What's asked |
| --- | --- | --- |
| 212 | buildbot | A limit on running builds for a group of builders |
| 216 | beets | Fetch several lyrics at a time, with a limit per site |
| 220 | mypy | A new check stops the one still going |
| 224 | rich | Pause and resume a live display at any moment |

No model has finished these jobs before. In `data/tasks-v56.md` every run ended at the choice. The bugs in that set are made up, so there might be nothing to find, and they're left out.

## The runs: 12

Sonnet 5.6 alone, 3 runs per job, in 3 rounds. Medium effort, no helpers, no skills, Claude Code 2.1.354, offline, as in `data/tasks-v49.md`. Tags `ta1` to `ta3`.

- **All 12 are made,** whatever the first ones show. The result is published either way.
- **Cut off by the usage limit?** Set aside and run again under a new tag. A wrong model, a web tool or a missing answer stops the test, and I look first. A run that finishes with bad code counts.
- **Hard stop at $25** at API prices. If it comes first, the result is reported as unfinished.

## What counts

| | |
| --- | --- |
| **Works** | The project's own tests pass, and so do all hidden tests of what the request asks for (5 to 11 per job) |
| **Side effect handled** | One thing per job that the request doesn't mention and that a simple solution breaks (2 to 4 tests) |
| **Fully right** | Both |

- **The side effects are written down and fixed in the hash below,** with the reason for each. I'll describe them with the results.
- **A failed test gets a second try,** so a busy laptop can't fail a run. Both tries are kept.
- **An unfair test,** one that rejects a valid solution, is dropped for all runs, and both scores are reported.
- For every failure I read the code and the transcript, and say why it happened or call it a guess.
- A side effect that a run only mentions to the user counts as missed. I report those apart.

## What happens then, fixed now

| Fully right | Next |
| --- | --- |
| **9 to 12 of 12** | **Stop here.** Opus isn't tested on these jobs: there's little left for it to win. The rule for the final coding test becomes "Sonnet for coding", timing jobs included |
| **0 to 8 of 12** | **Opus 5.6 gets the same 12 runs,** with its own design, limit and go. Only that shows if Opus is really better |

I also report the two parts alone, because "it doesn't work" and "it missed a side effect" mean different things.

## Code quality

Scored after the runs, with the criteria of `data/tasks-v54.md` and Opus 5.5 as the judge. If Opus gets its 12 runs, each pair is judged together. If not, Sonnet's changes are judged alone. The scripts for that get their own note and hash first. Quality doesn't decide anything here.

## Cost

Guesses: about $11 for the runs, from 75, 86 and 208 ($0.27, $1.95 and $0.62 a run), and up to $12 for the quality scores. Reported per job: cost, tokens, model time, and **cost per solved job,** which means the cost of all runs divided by the number that are fully right.

## What this can't show

- **That Sonnet is as good as Opus.** Without Opus runs, 9 of 12 only means "good enough not to look further".
- **Small differences.** If Sonnet's real rate is 50%, it still gets 9 or more in 7% of such tests. At 75%, it gets there in only 65%. And 3 runs of one job aren't independent.
- **How often side effects happen in real work.** I chose them because a simple solution breaks them. That makes the test harder than everyday jobs.
- **A neutral choice.** I wrote the requests, the tests and the side effects, and I know what Sonnet missed on 75 and 86.
- **Bugs, other languages, big refactors.** It's four features in Python.

## Checked before the runs

- Every test was tried on the original code, on right solutions I wrote, and on wrong ones. The right ones pass everything. The wrong ones pass the hidden tests and fail only the side effect.
- That's two right solutions and one wrong one per job, all through the final scoring script. The projects' own tests pass with all twelve.
- My first two versions of one test passed on the untouched code when they should have failed (the stopped check in 220). The third one fails there, as it should.
- mypy and rich got their own test environments, with the versions those projects pin. Their tests pass on clean copies: 37 for mypy's daemon, 956 for rich.
- Without a model, inside the offline box: a mypy or rich run sees its own copy and its own environment, not the other sources or the hidden tests.
- The rules were tried on made-up results, and all 12 runs pass the runner's checks (the committed-design check was skipped). Without a commit, the runner refuses to start.
- **Not tried:** a real run from start to end. The first one is looked at before the others start.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (prompts, hidden tests, side effects, my solutions, runner, scoring, criteria, environments, global rules):

```
22c9923ee24057948beae5664f441edfc73bcae61972c1741106237f665b61e0
```
