# The 5.6 re-run: Sonnet 5.6 and Opus 5.6 on hard coding

Written 2026-12-27, before any run. Same Claude Code version (2.1.354) and offline box as the earlier 5.6 runs (`data/tasks-v31.md`).

**Why.** Sonnet 5.6 alone passed all twelve coding jobs so far. On the last five, Opus 5.6 passed everything too (`data/tasks-v47.md`), so they couldn't show where Sonnet stops being good enough.

**Question:** on small but tricky jobs, is Opus clearly better than Sonnet?

## The three jobs

All on **beets**, at commit `ab4bdfd`. The first two are real problems in beets at that commit. Nothing is planted.

| Job | What it asks | The trap |
| --- | --- | --- |
| **207, a vague bug report** | A script that stays open sometimes shows old data. Find out why and fix it | The same fault shows up in several ways. Fixing the first one you find leaves the others |
| **208, two things at once** | Two scripts lose each other's changes, and a failed block of changes is half saved. Fix both | The simple fix blocks people who only read, or leaves the library out of step with the files on disk |
| **209, change how data is stored** | Store track lengths in milliseconds, and convert existing libraries exactly once | Converting twice ruins every length, and beets' usual way of converting data can do that after a failure |

The exact prompts and the tests stay private.

## What counts

| Word | Meaning |
| --- | --- |
| **Works** | All hidden tests pass, and beets' own suite too |
| **Fully right** | It works, breaks nothing around it (the "care" tests), and the run added a test that fails on the original code |
| **Points** | The share of all checks that pass, so a near miss counts for more than a bad one |

- **The result rests on "fully right".** Points and "works" are reported next to it.
- The changelog is reported apart and doesn't count.
- beets' suite gets one second try, because a test in it can fail by chance. `test/extra` is left out, because it needs a tool that isn't installed.
- A test run that hangs counts as failed.
- **All scoring is by script.** I read every failed run to check that the test was fair. If a test rejects a valid solution, it's dropped for both models, and both scores are reported.

## The runs

Sonnet 5.6 alone and Opus 5.6 alone, medium effort, no subagents, no skills. The only difference is the model. One run at a time.

1. **Trial: 1 run per model on each job, 6 runs** (tag `yt1`). These don't count in the result.
   - If both models are fully right on a job, it's too easy: I make it harder and try it again (`yt2`, `yt3`), or drop it.
   - A job stays if **either** model isn't fully right. It doesn't matter which one.
   - If a job, a test or a rule changes after the trial, this file gets a new hash and a new commit before any scored run.
2. **Scored: 3 runs per model on each job that stays, 18 runs** (tags `yd1` to `yd3`).
3. **2 more runs per model on a job (`yd4`, `yd5`), only if its result is mixed:** at least one model was fully right in some of its 3 runs, but not in all.

**Hard stop at $40** at API prices, for everything together: trials, scored runs, extra runs and repeats. A run doesn't start if it could go past that.

## What happens with each result, fixed now

For each model: the share of fully right runs per job, then the mean over the jobs.

| Result | Name | What I do |
| --- | --- | --- |
| Opus is at least 40 points ahead | **Opus is clearly better** | The README says to use Opus for this kind of hard job, and names the jobs |
| Sonnet is at least 40 points ahead | **Sonnet is clearly better** | The README says so |
| Both are at 85% or more | **Too easy again** | The README says that Sonnet held up on these too, and that I still haven't found its limit |
| Anything else | **No clear difference** | The README says so, with both scores and both costs. If both score low: hard for both |

- **Cost per run is reported per job,** and as Sonnet's share of Opus.
- If all jobs are dropped as too easy after the trial, that's reported as the result, with the trial's numbers.
- If the $40 stop comes first, the result is reported as unfinished, with what's there.
- **The skill doesn't change because of this test.**

## If something goes wrong

- **A run cut off by the usage limit** is set aside and run again under a new tag (`b`, `c`, `d`).
- **Anything else** (wrong model, a web tool called, no answer) stops the round, and I look before going on. A run that finishes with bad code counts, and isn't run again.

## Cost

About $12 to $30 for the trial and the 18 runs. It's a guess, from the two dearest jobs of `data/tasks-v47.md`.

## Checked before any run

No model was started for these checks.

- **Every job can be done.** I wrote a solution for each. All three pass every hidden and care test, and beets' suite.
- **The tests catch wrong solutions.** The original code fails on all three. Eleven incomplete solutions each fail on the point they get wrong: for example one that only fixes the first cause in 207, one that locks out readers in 208, and one that converts in the usual way in 209.
- **The tests are steady.** Three rounds of scoring gave the same result for the hidden and care tests.
- **What must keep working does work today.** Every check of that kind passes on the original code, except where the job is to change it.
- **The scorer** runs in the offline box, handles a solution that hangs, and the rules gave the expected answer on 8 made-up sets of results.
- **Not checked:** a full pass from start to end with a stand-in for Claude. The trial does that.

## What this can't show

- **Small gaps.** With 3 runs per job, only a big difference is visible. Even 40 points is a strong hint, not proof.
- **A fair sample of coding work.** The jobs are picked to be hard, and jobs that both models solve in the trial are dropped. So the scores say nothing about ordinary jobs.
- **Three separate skills.** All three jobs touch the same database code, so a model that knows it well gains on all of them.
- **What the models already know.** beets is public. I didn't check whether newer versions fix these problems.
- **Fair tests.** Claude Opus 5.6, one of the two models tested, wrote the jobs and the tests. It may find its own kind of trap easier to see.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (prompts, tests, runner, scorer, source, global rules):

```
d1c42c98f399d6113d3be13ab855a3f2a2258e976d70d5f7595ab58f5519b7dd
```

## Results (2026-12-27)

**Too easy again: both models solved all three jobs in the trial.** So all three are dropped, as fixed above, and no scored runs were made. The trial's numbers are the result.

| One run each | Sonnet 5.6 | Opus 5.6 | Cost, Sonnet / Opus | Minutes, Sonnet / Opus |
| --- | --- | --- | --- | --- |
| 207, a vague bug report | Fully right, without an unfair test | Fully right | $0.55 / $1.18 | 2.5 / 3.3 |
| 208, two things at once | Fully right | Fully right | $0.62 / $1.59 | 3.6 / 7.2 |
| 209, change how data is stored | Fully right | Fully right | $0.91 / $2.19 | 4.1 / 8.3 |
| **The three jobs added up** | | | **$2.08** / $4.96 (42%) | |

**Sonnet got past the traps:**

- **207:** it found every cause the tests look for, not only the first.
- **208:** people can still read while another script writes, and the library stays in step with the files when a move or a delete fails.
- **209:** each length is converted once, also after a failure. It fixed the two plugins that read the column with their own SQL too.

### The unfair test

One care test on 207 is dropped for both models. Sonnet's run failed it and nothing else.

- **What it asked:** after a script saves its own change, the next `load()` must not read the track again.
- **Why it's unfair:** the prompt only forbids that "when nothing has changed in the library", and a save is a change. Sonnet's answer says it reads once more there, and why.
- **The other side:** I decided this after seeing the result, and it helps Sonnet. With the test left in, 207 would have stayed in, and the scored runs would have gone ahead on that job.

### Checks

- No run was cut off or repeated, no web tool was called, and no transcript mentions the private tests.
- Sonnet never called the `advisor` tool, which runs on Opus. Every run was billed for its own model only.
- beets' suite passed the first time in all six runs.
- **Spent:** $7.04 (Sonnet $2.08, Opus $4.96), of the $40.

**How to read it.** I still haven't found the coding job where Sonnet 5.6 stops being good enough. But it's one run per job, so this says little about how often it would fail.

**Why I stopped.** I could keep making jobs harder until Sonnet fails, but that would mostly show that I can write such a job.
