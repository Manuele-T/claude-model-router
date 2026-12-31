# How well is the code written? Scoring the code we already have

Written 2026-12-31, before any scoring. No new coding runs: every change scored here was made in an earlier test.

**Why.** So far the coding tests only say if the code works. In the last ones almost everything passes, so they can't tell a clean change from a messy one. A reader on Reddit asked for this too.

**Questions**

1. **Round 1:** is Haiku's code, after one Opus review, as well written as Sonnet 5.6's or Opus 5.6's?
2. **Round 2:** do the newer models write better code than the 5.5 ones, on the same prompt?

## The code

**Round 1: 36 changes.** Four jobs on buildbot, three setups, runs 1 to 3 of each. All 36 passed every fair test, so the scores are about quality only.

| Job | Opus 5.6 alone | Sonnet 5.6 alone | Haiku 5.5, then an Opus 5.6 review |
| --- | --- | --- | --- |
| 56, fast API endpoint | `Fz1-3` | `Sya1-3` | `HLza1-3` |
| 83, big feature | `Fz1-3` | `Sya1-3` | `HLza1-3` |
| 86, lock bug | `Fz1-3` | `Syb1-3` | `HLza1-3` |
| 75, stale cache | `Fyb1-3` | `Syb1-3` | `HLza1-3` |

**By script only, not judged:** Sonnet plus an Opus review (12 runs of `data/tasks-v52.md`), the longer review of `data/tasks-v53.md` (6 runs, dropped after that test), and Haiku's code before each review.

**Round 2: 5.5 against 5.6.** It starts only after round 1 is written up, on its own go.

| Jobs | Opus 5.5 | Opus 5.6 | Sonnet 5.5 | Sonnet 5.6 |
| --- | --- | --- | --- | --- |
| 56 and 75 on buildbot | `Fr1-2` | `Fz1-2`, `Fyb1-2` | `Sr1-2` | `Sya1-2`, `Syb1-2` |
| 207, 208 and 209 on beets | `Fye1` | `Fyt1` | `Sye1`, `Sye2` | `Syt1`, `Syg2` |

**Left out:** runs that were cut off, our own hidden tests where they're still in a clone, and files that a test run leaves behind. The clones are only read, never changed.

## Part A: by script

Each project's own rules, on the changed files before and after. **Only what a change adds counts.**

| Measure | How |
| --- | --- |
| Size | Lines added and removed, split into code, tests and docs |
| Complexity | Added branching in total, the most complex function touched, and functions that are new or worse and over 10 (ruff's usual limit) |
| Lint | New warnings with the project's own ruff settings |
| Security | New warnings from ruff's security rules, in code but not in tests |
| New dependencies | Modules the project never imported before, and changes to its dependency files |

These numbers are hints and **don't decide anything by themselves:** shorter or simpler isn't always better. I check every security warning and new dependency by hand, and name the real ones.

ruff 0.17.1 is already installed, so nothing new is needed.

## Part B: a blind review

Opus 5.5 is the judge, as in all earlier tests. It works at medium effort, in a new session for each packet.

- **A packet is one job:** the task and one change from each setup, in random order, without names. Round 1 has 12 of them.
- **Four scores from 1 to 5:** structure, duplication, fit with the project, and performance. 5 means "I'd merge it as it is", 3 "after a few changes", 1 "write it again". The overall score is the mean of the four.
- **Problems need proof:** a file and line for each one, and a size, major or minor. A 3 or lower needs at least one.
- **It doesn't score** whether the code works, its length by itself, or who wrote it. Bugs it notices go in a separate list.
- **Is the judge steady?** One packet of each job is judged a second time, shuffled again. The second scores only test the judge and don't count in the result.
- **I check every major problem in the code** and report how many hold. The scores stay as the judge gave them.

## What happens with each result, fixed now

**A clear difference** between two setups needs both: a gap of at least 0.5 in the mean overall score, and the better one ahead in at least 9 of the 12 packets (a tie counts as half).

The first row that fits counts. Round 1 only:

| Result | What I do |
| --- | --- |
| The same change, judged twice, is more than 0.5 apart on average | **Noisy.** No conclusion from the scores |
| Haiku plus review is clearly worse than Sonnet alone | **It's out.** The coding rule for the skill is Sonnet alone, with Opus alone for locks and queues |
| It's clearly better than Sonnet alone | It goes to the final test on new jobs, and quality speaks for it |
| No clear difference | It goes to the final test, and quality isn't a reason against it |

The comparison with Opus alone is reported the same way, but decides nothing.

**Round 2 gets no verdict,** only a hint: 7 pairs for Opus and 10 for Sonnet are too few.

## Cost and time

| | Estimate |
| --- | --- |
| Part A | nothing, a few minutes |
| Round 1, 16 judge sessions (Opus 5.5) | about $20 |
| Round 2, 10 judge sessions (Opus 5.5) | about $10 |

These are guesses. The diffs of round 1 are about 680,000 tokens together, and round 2 about 220,000. The last judge session, on docs, cost $3.08. Everything runs one session at a time, and can stop between two packets.

## What this can't show

- **What people would say.** The judge is a model, and an Opus too. It may like code that looks like its own, and Opus had its hands in two of the three setups. No person scores this.
- **Whether it's fully blind.** Names are gone, but a judge could still guess from the style or the length.
- **Other code.** Round 1 is four jobs on one Python project. Two of them were chosen because they're hard.
- **Small gaps.** With 12 packets, "no clear difference" doesn't mean "equal".
- **The model alone, in round 2.** On 56 and 75 the 5.5 runs used an older Claude Code (2.1.317, now 2.1.354) and weren't offline. On 207 to 209 the version is the same, but there's only one Opus run per job. Some of the 5.5 code there also fails the tests, and I'll say which.

## Checked before the scoring

- **I haven't seen any quality number.** The measuring was tried on three made-up changes, and the result table on made-up scores.
- All 106 pieces of code can be read, and all 26 packets can be built. A search for model names, session words and paths found nothing in them.
- The start checks work, tried on three packets.
- **Not tried yet:** the judge's prompt with a real model.

## Fixed files

SHA-256 of the list of hashes the judge's runner checks before every session (criteria, scripts, task texts, the scored code, global rules):

```
e6651923711fcdcead24ab6c9f0afd06bae8c633afd5896fd853226947c435ac
```
