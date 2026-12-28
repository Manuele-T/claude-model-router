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

## Results (2026-12-28)

**Sonnet 5.6 is clearly better: 6 of 6 runs fully right, against 0 of 6 for Sonnet 5.5.** Without its trial runs, which I knew before, it's 3 of 3.

| 2 runs per job and version | Sonnet 5.5: fully right (points) | Sonnet 5.6: fully right (points) | Cost per run, 5.5 / 5.6 | Minutes, 5.5 / 5.6 |
| --- | --- | --- | --- | --- |
| 207, a vague bug report | 0 of 2 (84%) | 2 of 2 (100%) | $0.26 / $0.55 | 1.6 / 2.6 |
| 208, two things at once | 0 of 2 (61%) | 2 of 2 (100%) | $0.36 / $0.72 | 6.3 / 9.0 |
| 209, change how data is stored | 0 of 2 (95%) | 2 of 2 (100%), without two unfair tests | $0.80 / $0.91 | 4.8 / 3.7 |
| **The three jobs added up** | **0 of 6** | **6 of 6** | **$1.42** / $2.17 | |

With the two unfair tests left in, Sonnet 5.6 has 5 of 6 and the verdict is the same. The minutes on 208 include commands that hung.

### What Sonnet 5.5 got wrong

Both runs made nearly the same mistakes on each job.

- **207: it fixed two causes and missed a third.** A track that changes after a search, but before the script uses it, still shows old data. Both runs fixed changes from other processes and from the script's own saves. Neither changed the code that builds search results.
- **208: it fell into the traps.** While one script writes, `beet ls`, `beet fields` and the web statistics fail with "database is locked". If `beet modify` or `beet remove` fails halfway, the library no longer matches the files on disk. Both runs only changed the database file and its tests, and the source files of the commands that move or delete files never come up in their transcripts. One of the two told the user "Readers aren't blocked", which is wrong.
- **209: the conversion is right, a plugin isn't.** The web API lists lengths in milliseconds instead of seconds in both runs, and one also gets bpd's total playing time wrong. Neither run ever had the web plugin's code for that list on screen.
- **Changelog:** left out in 4 of 6 runs. Sonnet 5.6 wrote it in all 6.

### Why 5.6 costs more

The price per token is the same. Sonnet 5.6 took in more new text on every job: 77k tokens against 35k on 207, 86k against 34k on 208, and 129k against 73k on 209. On 207 and 208 it also wrote more than twice as much.

### Two more unfair tests

`test_failed_halfway` and `test_large_library_failed_late` are dropped on 209 for both versions. The new Sonnet 5.6 run failed them and nothing else.

- **What they do:** they make the conversion fail when it updates a certain track, then check the lengths after opening the library again.
- **Why they're unfair:** this run copies the tracks into a new table instead of updating them. So the planned failure never happens, and the test fails because nothing went wrong.
- **How it was checked:** I wrote a version that stops SQLite itself at 117 different points, whatever the way of converting. All six solutions of Sonnet 5.5, Sonnet 5.6, Opus 5.6 and me end up with every length right. A wrong solution I wrote for v48 ends up with wrong lengths at 55 of the 117.
- **The other side:** I decided this after seeing the result, and it helps Sonnet 5.6.

### Checks

- No run was cut off or repeated, no web tool was called, and no transcript mentions the private tests. Every cost matches Claude Code's own within 1 cent.
- beets' suite passed the first time in 8 of 9 runs. In the other one (5.6 on 208), a single test failed once and passed on the second try.
- **Spent:** $5.11 (Sonnet 5.5 $2.84, Sonnet 5.6 $2.27).

**How to read it.** On these jobs the gain comes from looking further: Sonnet 5.5 fixes what the prompt names, and Sonnet 5.6 also checks what else depends on it. It's three jobs on one project, with 2 runs each.
