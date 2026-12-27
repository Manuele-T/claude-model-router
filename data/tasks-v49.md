# Sonnet 5.5 against Sonnet 5.6 on the three tricky coding jobs

Written 2026-12-27, before any run on Sonnet 5.5. Same Claude Code version (2.1.354), offline box, prompts and tests as `data/tasks-v48.md`.

**Why.** Sonnet 5.6 solved all three jobs of `data/tasks-v48.md`. Those jobs didn't separate it from Opus 5.6, but they may show how far Sonnet has come.

**Question:** how much better is Sonnet 5.6 than Sonnet 5.5 on these jobs, and what does it cost?

## The runs: 9 new ones

| Job | Sonnet 5.5 | Sonnet 5.6 |
| --- | --- | --- |
| 207, a vague bug report | 2 new | the trial run of v48, plus 1 new |
| 208, two things at once | 2 new | the same |
| 209, change how data is stored | 2 new | the same |

Medium effort, no subagents, no skills, one run at a time, in 2 rounds. The only difference is the model. Tags: `ye1` and `ye2` for 5.5, `yt1` and `yg2` for 5.6.

## What counts

"Works", "fully right" and "points" mean the same as in `data/tasks-v48.md`. The care test on 207 that was dropped there as unfair stays out, for both versions. The changelog is reported apart. If another test turns out to reject a valid solution, it's dropped for both, and both scores are reported.

For each version: the share of fully right runs per job, then the mean over the three jobs.

| Result | Name |
| --- | --- |
| 5.6 is at least 40 points ahead | **Sonnet 5.6 is clearly better** |
| 5.5 is at least 40 points ahead | **Sonnet 5.5 is clearly better** |
| Anything else | **No clear difference** |

- Cost, tokens and time are reported per job, for both versions.
- For every failed check I read the run's code and transcript, and say why it failed or call it a guess.
- **All 9 runs are made, whatever the first ones show.** The result is published either way.
- The advice in the README doesn't change because of this test. It's about 5.6.

**Hard stop at $10** at API prices for the new runs. If it comes first, the result is reported as unfinished.

A run cut off by the usage limit is set aside and run again under a new tag (`b`, `c`, `d`). Anything else (wrong model, a web tool called, no answer) stops the round, and I look before going on. A run that finishes with bad code counts.

## Cost

About $6: a guess from the three trial runs of Sonnet 5.6, which cost $2.08 together, if 5.5 costs about the same.

## What this can't show

- **Small gaps.** With 2 runs per job, 6 per version, only a big difference is visible. "Clearly better" needs a lead of at least 3 of the 6 runs, and even that is a strong hint, not proof.
- **A fair start.** The first Sonnet 5.6 run on each job was already known, and all three were fully right. Only its 1 new run per job is open, so 5.6 starts ahead. I report them apart too.
- **How each version does with the Claude Code of its own time.** Both run on 2.1.354, so this compares the models only. The older Sonnet 5.5 runs in this repo used older versions.
- **Other kinds of work.** Three jobs, one Python project, all on the same database code.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run:

```
dc1b2263233bd608763589e992119b62862f1dbd916205ee7720c3b74ab92bc9
```
