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

## Note, 2027-01-01: restarted after a crash, with a memory limit

Written after 5 of the 12 runs, before the other 7. I had already seen the results of those 5. Prompts, tests, scoring and the rule for what happens next haven't changed.

**What happened.** The laptop ran out of memory during `t220-Sta2`, and everything stopped. Sonnet had started 4 copies of its own stress test at once, 10.7 GB together. The 5 runs before it were finished and scored, and they count.

**That run is set aside** and made again as `t220-Sta2b`, because it has no answer and the laptop ended it. Its cost (at least $0.68) counts towards the $25 limit, not in the results.

**What's different for the 7 runs left:**

- **A limit of 6 GB of memory per run,** tests and scoring included, no swap. If a run goes over it, Linux stops a process inside the run, normally the one using the most. The run goes on and counts, and I report it. If Claude Code itself is stopped, the run is set aside and made again. If something is stopped during the scoring, I look first.
- **No run starts with less than 10 GB available.**
- The 5 finished runs had no limit. I'll say so with the results.

**Why 6 GB is enough for normal work.** Highest use of the projects' own tests on clean copies, file cache included: mypy's daemon tests 1.2 GB, buildbot 1.5 GB, beets 0.3 GB, rich 0.1 GB. mypy's whole test suite on all cores, much more than the job asks for, needs 4.5 GB. Claude Code itself comes on top, and I didn't measure that.

**Same instructions for all 12.** My global rules file got a new rule about heavy jobs after the crash. The 7 runs still see the old file, with the same hash as before, through `scripts/offline-rule/claude`.

**Checked without a model:** the whole runner with a stand-in for Claude Code and a 1 GB limit. The greedy command was stopped, the next one still worked, the scoring ran, and the old rules file was the one it saw. All 7 runs pass the runner's checks (the committed-design check was skipped).

New SHA-256 of the list of hashes. It replaces the one above:

```
5736a4ea67e73cda13414e1d0bad30befd03c98cf9c2c6553617f9d582435b78
```

## Results, 2027-01-01

**7 of 12 runs are fully right, and 9 were needed.** So by the rule above, Opus 5.6 gets the same 12 runs, with its own design, limit and go. Nothing here says that Opus does better.

| Job | Works | Side effect handled | Fully right | Mean cost | Tokens | Model time | Cost per solved job |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 212 (buildbot) | 3 of 3 | 3 of 3 | 3 of 3 | $0.67 | 1.1M | 2 min | $0.67 |
| 216 (beets) | 3 of 3 | 1 of 3 | 1 of 3 | $0.68 | 0.8M | 3 min | $2.05 |
| 220 (mypy) | 0 of 3 | 3 of 3 | 0 of 3 | $1.43 | 4.0M | 6 min | none solved |
| 224 (rich) | 3 of 3 | 3 of 3 | 3 of 3 | $0.50 | 0.7M | 2 min | $0.50 |
| **All** | **9 of 12** | **10 of 12** | **7 of 12** | $0.82 | | | **$1.41** |

The 12 runs cost $9.84 at API prices. The run that was set aside is on top (at least $0.68). Every cost matches Claude Code's own figure within 1 cent. Only Sonnet 5.6 ran.

**The side effects**

- **212:** one builder of the group has its worker offline. The others must still go on.
- **216:** one song fails with an unexpected error. Songs already found, or ahead of it in the list, must still be saved.
- **220:** `dmypy status` comes in during a check. The check must still give its answer.
- **224:** the program ends while the display is paused. Printed text, cursor and output have to come back.

**Why 216 misses it (2 of 3).** Both runs raise the error as soon as it arrives. Songs that are still being fetched at that moment are lost, also the ones ahead of it in the list. The original code works through the list in order, so it had saved those. The third run saves the others first and raises the error at the end. The two runs don't mention it in their answers.

**Why 220 fails (3 of 3).** All three let the first check after the daemon starts run to the end, on purpose, and say so in the answer and the docs. Two give the reason: stopping it means starting over. But the request makes no exception, and asks for the result for the files as they are now. I changed the files during a first check and asked again: all three reported 41 errors where there was 1, also after another check and after saving the files again. The original code has the same bug. My own solution gives the right answer.

**Are the three failed tests fair?**

- **Two are:** `first_check` and `test_daemon_stays_usable`. Both change files during a first check.
- **One is debatable:** `later_check`. There the old check does stop, and with files saved in between the new one is right after 0.3 seconds. But if the new check asks for only one other file, it first does the old one's leftover work: 30 to 40 seconds, against 40 on the original code and 1.6 with my solution. My test counts that as "the old check went on".
- **Without `later_check` the scores are the same:** 0 of 3 on this job, 7 of 12 in all.

**The memory limit** was reached in one run, `t220-Sta2b`: 17 processes of its own tests were stopped, and it went on and counts. The other 6 runs with a limit used 1.7 GB or less. The first 5 runs had no limit.

**What I can't say:** if Opus does better, how often this happens in everyday work, or why Sonnet chose the same exception three times. The code quality isn't scored yet.
