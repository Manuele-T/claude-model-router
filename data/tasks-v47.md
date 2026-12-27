# The 5.6 re-run: Sonnet 5.6 on coding in a second project

Written 2026-12-27, before any run. Same Claude Code version (2.1.354) and offline box as the earlier 5.6 runs (`data/tasks-v31.md`).

**Why.** Sonnet 5.6 alone passed seven coding jobs for less than half of what Opus 5.6 cost (`data/tasks-v45.md`, `data/tasks-v46.md`). All seven were on one project, buildbot.

**Question:** does that hold on another project, with new jobs?

## The project and the five jobs

**beets** is a music library manager with a command line, plugins, a small web API and an SQLite database, at commit `ab4bdfd`. Until now it was used for docs checks and other reading jobs. No finished code on it was ever scored.

| Job | What it asks | What's easy to miss | Same kind of job on buildbot |
| --- | --- | --- | --- |
| **202, a setting** (small) | Change one default value | The docs page and the changelog | 65 |
| **203, a review** (small) | Review a commit and list only the real bugs. It has 3 planted bugs, and 2 things that only look like bugs | The tests in the commit pass | 78 |
| **204, a far-off bug** (medium) | Smart playlists don't update by themselves. Find out why and fix it. This is a real bug in beets, not a planted one | The most obvious fixes break something else | 57 |
| **205, an endpoint** (medium) | Statistics for one artist in the web API, fast on a huge library | A database index | 56 |
| **206, a big feature** (large) | A history of removed songs: database, command, web API, cleanup setting and docs | The importer removes songs in several places, and not all of them count as removed | 83 |

The exact prompts, the tests and the planted bugs stay private.

## The runs: 40

| | Sonnet 5.6 alone | Opus 5.6 alone |
| --- | --- | --- |
| Each job | 5 runs | 3 runs |
| In total | 25 | 15 |

Medium effort, no subagents, no skills. The only difference between the two setups is the model. One run at a time, in 5 rounds, and each round starts with another job. Opus runs in rounds 1, 3 and 5. Tags `yc1` to `yc5`.

**Why more Sonnet runs:** the question is whether Sonnet can be trusted, so its failures matter most.

## What counts as good enough

These are close to the rules of `data/tasks-v45.md`. A job is good enough for Sonnet if:

| Job | Works in all 5 runs | Missing in at most 1 of 5 runs |
| --- | --- | --- |
| 202 | Hidden tests and beets' own suite pass | The docs page |
| 204 | The same | A test that fails on the original code |
| 205 | The same | Speed that doesn't drop with the size of the library, and the docs page |
| 206 | The same | The docs for the command, the setting and the web API |
| 203 | At least 14 of the 15 planted bugs found (3 in each of 5 runs) | A false alarm on one of the two lookalikes |

- **The changelog is reported apart,** like the release note before.
- **Speed is counted in database steps,** not in seconds, so it doesn't depend on the laptop.
- beets' suite gets one second try, because a test in it can fail by chance. `test/extra` is left out, because it needs a tool that isn't installed.
- **Scoring is by script,** except for 203: Opus 5.5 scores those 8 answers blind, shuffled and without names.
- I read every failed run to check that the test was fair. If a test rejects a valid solution, it's dropped for both models, and both scores are reported.

## What happens with each result, fixed now

If Sonnet isn't good enough on a job, and Opus's share of fully right runs there is no higher, the job is reported as hard for both and doesn't count against Sonnet.

| Result | Name | What I do |
| --- | --- | --- |
| No job counts against Sonnet | **Sonnet holds up** | The README says the advice was tested on two projects |
| One job does | **Sonnet holds up, except on that job** | The same, and the README names the kind of job that should go to Opus |
| Two or more do | **Sonnet doesn't hold up here** | The README limits the Sonnet advice to buildbot, and says what went wrong on beets |

- **Cost:** the five jobs added up, mean per run, have to cost at most 75% of Opus. Cost, tokens and time are reported per job.
- **The skill doesn't change because of this test.**

## If something goes wrong

- **A run cut off by the usage limit** is set aside and run again under a new tag (`b`, `c`, `d`).
- **Anything else** (wrong model, a web tool called, no answer, a failed check) stops the round, and I look before going on. A run that finishes with bad code counts, and isn't run again.

## Cost and time

About $20 to $25 for the runs, and less than $1 for the scoring. About 4 to 6 hours, plus any wait for the usage limit. Both are guesses from the buildbot runs.

## Checked before any run

No model was started for these checks.

- **Every coding job can be done.** I wrote a solution for each of the four. All pass the hidden tests, the care checks and beets' suite (2,778 passed, 196 skipped).
- **The tests catch what they should.** The original code fails on all four. Six incomplete solutions each fail on the point they get wrong, for example the endpoint without an index.
- **The three planted bugs are real.** A small script shows the wrong result for each one, while the tests in that commit pass.
- **The offline box works for beets.** Its suite passes inside, there's no network, and this repo's files aren't visible.
- **One full pass** with a stand-in for Claude went through for both models on 205, scoring included. For each job, the two commands differ only in the model name.
- **The result rules** gave the expected answer on 11 made-up sets of results.

## What this can't show

- **A direct comparison with buildbot.** The kinds of jobs match, but not their size or difficulty.
- **Small gaps.** With 5 and 3 runs, only big differences are visible. A job can also fail the rules through one unlucky run, and Sonnet has 5 chances for that.
- **Other projects or languages.** Both projects are in Python and well tested.
- **What the models already know.** beets is public. I didn't check whether the bug in 204 has been fixed in a newer version. The runs are offline, but training can't be ruled out, for either model.
- **Fair tests.** Claude Opus wrote the jobs, the tests and the planted bugs.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (prompts, tests, runner, scorers, sources, global rules):

```
9474a9918ae318b82d85442ff391267b8eb1a6b90e272c54dee974076b915a36
```

## Results (2026-12-27)

**Sonnet holds up: it passed all five jobs, for 42% of what Opus cost.** That's the first row of the table above. Opus passed everything too.

| | Sonnet 5.6 (5 runs per job) | Opus 5.6 (3 runs per job) |
| --- | --- | --- |
| Code works (202, 204, 205, 206) | 20 of 20 | 12 of 12 |
| Nothing missing (docs, index, a test that catches the bug) | 20 of 20 | 12 of 12 |
| Changelog in the right place | 19 of 20 | 12 of 12 |
| Planted bugs found (203) | 15 of 15 | 9 of 9 |
| False alarms (203) | 0 | 0 |
| **Cost, the five jobs added up, mean per run** | **$1.46** | $3.50 |

The missing changelog entry was there, but under a version that is already out.

### Cost per job

| Mean per run | Sonnet | Opus | Sonnet's share | Minutes, Sonnet / Opus | New tokens, Sonnet / Opus | Written tokens, Sonnet / Opus |
| --- | --- | --- | --- | --- | --- | --- |
| 202, a setting | $0.11 | $0.20 | 56% | 0.4 / 0.6 | 22k / 17k | 1.0k / 1.3k |
| 203, a review | $0.12 | $0.27 | 45% | 0.6 / 0.5 | 16k / 22k | 3.8k / 3.2k |
| 204, a far-off bug | $0.24 | $0.68 | 35% | 1.4 / 1.7 | 33k / 53k | 6.4k / 8.7k |
| 205, an endpoint | $0.29 | $0.57 | 50% | 1.4 / 1.3 | 40k / 44k | 8.2k / 8.4k |
| 206, a big feature | $0.70 | $1.77 | 40% | 2.7 / 4.1 | 101k / 131k | 19.5k / 24.9k |

**Why it's cheaper:** the price per token is half. On 204 and 206 Sonnet also took in and wrote fewer tokens.

### Beyond the tests: Opus told the user more

I looked at these after the runs, so they don't count for the result. They're hints.

| | Sonnet 5.6 | Opus 5.6 |
| --- | --- | --- |
| **206:** reports an old bug in beets. On the running web server, deleting a track together with its file removes the track, but leaves the file on disk | 0 of 5 | 3 of 3 |
| **206:** the cleanup of old entries stays fast with a long history. The prompt doesn't ask for it | 2 of 5 | 3 of 3 |
| **204:** the fix fits the tests that were already there. The others changed one existing check to match their fix | 0 of 5 | 3 of 3 |

- **The old bug is real.** I confirmed it on the untouched code with a running server. Nobody fixed it: Opus left it alone because it's outside the task, and said so.
- **Why only Opus saw it:** all three Opus runs tried that request while testing their work. No Sonnet run did.
- **On 204 both kinds of fix work.** Changing that check is reasonable, because it only looks at a starting value inside the plugin.
- **Six other awkward cases on 206** gave the same result on all eight versions, for example a file that's already gone, or a wrong `limit` in the web API.

### Checks

- **"Alone" holds.** Claude Code offers Sonnet sessions a tool called `advisor`, which runs on Opus 5.6. None of the 76 Sonnet 5.6 runs of this re-run ever called it, and every one was billed for Sonnet only.
- Every cost matches Claude Code's own within 1 cent. No run was cut off or repeated, and no web tool was called. No transcript mentions the private tests.
- beets' suite passed the first time in 31 of 32 coding runs. In the other one, a single test failed once and passed on the second try. My script didn't save its name.
- The blind scorer loaded an old copy of this repo's `CLAUDE.md` by itself. It says nothing about this test.
- **Spent:** $17.79 for the runs (Sonnet $7.29, Opus $10.50) and $0.47 for the scoring (Opus 5.5). It took about an hour.

**How to read it.** The advice to use Sonnet 5.6 alone for coding now rests on twelve jobs in two projects. Both models passed everything here, so these jobs were too easy to separate them. The hints point the same way as in `data/tasks-v46.md`: Opus looks further than the task.
