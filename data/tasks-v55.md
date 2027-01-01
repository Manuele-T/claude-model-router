# Is Opus 5.6's code really less clean than Opus 5.5's? Scoring four more jobs

Written 2026-12-31, before any scoring. No new coding runs: every change scored here was made in an earlier test.

**Why.** In `data/tasks-v54.md`, Opus 5.6 scored a bit lower than Opus 5.5: 4.14 against 4.54 out of 5. That was only 7 pairs, so only a hint. Four more jobs were run on both versions, and their code is still saved. Scoring them brings it to 19 pairs.

**Question:** on the same prompts, is Opus 5.6's code less clean than Opus 5.5's?

## The code: 24 changes, 12 pairs

Opus alone, runs 1 to 3 of each version, all on buildbot at `c5cdcf3`. Run 1 is paired with run 1, and so on.

| Job | Opus 5.5 | Opus 5.6 | Passed the tests, 5.5 and 5.6 |
| --- | --- | --- | --- |
| 98, small API endpoint | `Fs1-3` | `Fz1-3` | 3 of 3, 3 of 3 |
| 103, an option for a report | `Fs1-3` | `Fz1-3` | 3 of 3, 3 of 3 |
| 83, bigger feature | `Fw1-3` | `Fz1-3` | 3 of 3, 3 of 3 |
| 86, the lock bug | `Fb1-3` | `Fz1-3` | 2 of 3, 3 of 3 |

- **Run 4 of Opus 5.5 is left out on every job,** because 5.6 has only three. The rule is the number, not the result.
- **On 86, run 2 of Opus 5.5 fails one hidden test:** two builds that need the same two locks in opposite order block each other. It's scored anyway, because the score isn't about whether the code works. I'll say so next to the result.
- **Not included:** jobs 57 and 65, where the change is too small to judge, and Sonnet, which has no 5.5 runs on these four jobs.

**Same prompt and same starting code** in all 24 runs, and the right model answered in each one. I checked this in the transcripts and the saved results.

## How it's scored

Everything is as in `data/tasks-v54.md`: the same criteria, the same script measures, and the same judge.

- **By script:** size, complexity, lint, security warnings and new dependencies. These are hints and decide nothing.
- **By a blind judge:** Opus 5.5 at medium effort, in a new session for each pair. It sees the task and two changes in random order, without names. It gives four marks from 1 to 5: structure, duplication, fit with the project, and performance. The score is their mean.
- **It doesn't score** whether the code works, its length by itself, or who wrote it.
- **Is the judge steady?** Pair 1 of each job is judged a second time in the other order. Those four only test the judge and don't count in the result.
- **I check every major problem in the code** before opening the names. The scores stay as the judge gave them.

That's 16 sessions: 12 pairs and 4 repeats.

## What happens with each result, fixed now

**A clear difference** needs both, as in `data/tasks-v54.md`: a gap of at least 0.5 in the mean score, and the better version ahead in at least 9 of the 12 new pairs (a tie counts as half). The first row that fits counts:

| Result on the 12 new pairs | What I write |
| --- | --- |
| The same change, judged twice, is more than 0.5 apart on average | **Noisy.** No conclusion, and the old hint stays a hint |
| Opus 5.6 is clearly lower | On these jobs an Opus 5.5 judge finds Opus 5.6's code less clean, with the reasons |
| Opus 5.6 is clearly higher | The old hint was wrong, and I say so |
| No clear difference | There's no clear difference, and that replaces the old hint |

**Also reported, but deciding nothing:** all 19 pairs together, the 12 without job 86, and each job by itself. I name 86 now because one hard job with very low scores can move the whole mean.

**The skill doesn't change,** whatever comes out. This is about what I can say in public.

## Cost and time

About $13 for the 16 judge sessions, all Opus 5.5. That's a guess from the last test, where a session cost $0.46 to $1.59. The script part costs nothing. One session at a time, and it can stop between two pairs.

## What this can't show

- **Whether the judge is fair to 5.6.** It's Opus 5.5, so it may prefer code that looks like its own. A lower score for 5.6 can't be told apart from that. A higher one would be more convincing.
- **The model alone.** The 5.5 runs used Claude Code 2.1.331 and weren't offline. The 5.6 runs used 2.1.354, offline.
- **A small difference.** The gap in the last test was 0.39, and that wouldn't count as clear here either. So "no clear difference" is a likely result, and it doesn't mean "equal".
- **Other code.** It's one Python project, and no person scores anything.
- **I'm not blind to everything.** Opus 5.6's code on 83 and 86 was already scored in the last test, next to other setups: 4.83 and 2.25. It gets new scores here, and I report how far they are from the old ones. I haven't seen any score for the other 18 changes.

## Checked before the scoring

- All 16 packets can be built. A search for model names, session words and paths found nothing in them.
- The result table gives the right answer on seven sets of made-up scores.
- The script that adds the 7 old pairs gives the published figures again: 0.39 lower, ahead in 1.5 of 7.
- The hidden tests of job 86 were run again on copies of the four Opus 5.5 runs: 2 of 4 pass, as published.

## Fixed files

SHA-256 of the list of hashes the judge's runner checks before every session (criteria, scripts, task texts, the scored code, the old scores, global rules):

```
2c13a72aa01cee637280a2d6de8174612a622c97009210466549a54c8472cca9
```

**Changed before any scoring, 2026-12-31:** the hash is new because I edited one of my own Claude Code safety hooks, which now asks about big deletions and less often about small ones. Nothing else in the list changed.

## Results (2027-01-01)

**No clear difference between Opus 5.5 and Opus 5.6.** That replaces the hint from `data/tasks-v54.md` that 5.6's code is less clean.

Mean score, 1 to 5, three runs each:

| Job | Opus 5.5 | Opus 5.6 | 5.6 ahead in |
| --- | --- | --- | --- |
| 98, small API endpoint | 3.83 | 4.67 | 3 of 3 |
| 103, an option for a report | 4.50 | 4.83 | 2.5 of 3 |
| 83, bigger feature | 4.17 | 4.42 | 1.5 of 3 |
| 86, the lock bug | 3.75 | 2.42 | 0 of 3 |
| **All 12 pairs** | **4.06** | **4.08** | **7 of 12** |

| All four jobs | Opus 5.5 | Opus 5.6 |
| --- | --- | --- |
| Structure | 4.08 | 4.08 |
| Duplication | 4.00 | 4.33 |
| Fit with the project | 4.08 | 3.67 |
| Performance | 4.08 | 4.25 |
| Major problems | 6 | 18 |
| Minor problems | 42 | 33 |

Reported, but deciding nothing:

| | Gap for 5.6 | 5.6 ahead in |
| --- | --- | --- |
| The 12 new pairs | +0.02 | 7 of 12 |
| Without job 86 | +0.47 | 7 of 9 |
| The 7 old pairs | -0.39 | 1.5 of 7 |
| All 19 pairs | -0.13 | 8.5 of 19 |

### What's behind it

- **The equal score hides two opposite results.** Opus 5.6 scores higher on the three ordinary jobs and much lower on the lock bug. All 18 of its major problems are on the lock bug.
- **98:** in two of three runs, Opus 5.5 copied a block of code from the endpoint next to it. Opus 5.6 moved that block into a shared function every time.
- **103:** small things. the judge says Opus 5.5 added checks for cases that never happen, and a few test steps that add nothing.
- **83:** in one run, Opus 5.5 left the new field out of the database filter, so filtering on it can load the whole table. In the other two runs the versions are about level.
- **86:** Opus 5.6 adds 821 lines of code on average, against 460, with twice the complexity (154 against 75). Much of it works out which builds are stuck waiting for each other. The judge calls that far more than the task needs, and very hard to follow.
- **Was the extra code needed?** Not to pass the tests: two of the three Opus 5.5 runs pass everything with about 60% of the code. But the third fails one hidden test, and that test is about two builds blocking each other. All three Opus 5.6 runs pass it.

### By script

Mean per run, code lines added / test lines added / complexity:

| Job | Opus 5.5 | Opus 5.6 |
| --- | --- | --- |
| 98 | 36 / 112 / 3 | 51 / 106 / 4 |
| 103 | 32 / 108 / 6 | 26 / 88 / 5 |
| 83 | 117 / 399 / 12 | 109 / 281 / 12 |
| 86 | 460 / 822 / 75 | 821 / 757 / 154 |

No new dependencies, no lint warnings, and no real security problem: all the warnings are `assert` lines.

### Checks

- **The judge was steady:** the same change judged twice is 0.06 apart on average. Using the second scores gives the same result.
- **Opus 5.6's old scores on two jobs:** 83 got 4.83 before and 4.42 now, 86 got 2.25 before and 2.42 now. The comparison next to it was different each time.
- **I checked the major problems in the code** before opening the names. Each one is about something that's really there. Two on 86 look overstated, and I didn't measure how slow any of it is.
- **Blind:** in the transcripts, no judge opened the names, another packet or an earlier run.
- **Spent:** $11.75, all Opus 5.5, for 16 sessions.

**How to read it.** On ordinary jobs, Opus 5.6's code is at least as clean as 5.5's here. The judge is Opus 5.5, so if it prefers its own style, that didn't decide these three jobs. On one hard job, 5.6 writes much more code than 5.5. Whether it does that on other hard jobs is open: 86 is a single job, and the split between ordinary and hard is something I noticed in the results, not a rule I set before.
