# The 5.6 re-run: does more effort make Sonnet 5.6 good enough for big docs checks?

Written 2026-12-27, before any of its runs. Same models, Claude Code version (2.1.354), offline box, tasks and prompts as the medium runs in `data/tasks-v31.md` (buildbot) and `data/tasks-v35.md` (beets). Only the effort level changes.

**Why.** On big docs checks, Sonnet 5.6 alone is the cheapest setup I've tested on 5.6, but it misses errors that the others find. All of this is at medium effort:

| Mean per run | Real errors | Clear errors | Wrong claims | Cost |
| --- | --- | --- | --- | --- |
| **buildbot** | | | | |
| Sonnet alone (5 runs) | 121.0 | 97.4 | 3.0 | $3.10 |
| Opus alone (3) | 149.3 | 118.3 | 1.7 | $5.71 |
| The 5.6 skill, Opus with Haiku helpers (3) | 166.3 | 120.7 | 1.7 | $3.91 (Opus $2.45, Haiku $1.46) |
| **beets** | | | | |
| Sonnet alone (3 runs) | 66.0 | 42.3 | 2.0 | $3.77 |
| Opus alone (3) | 103.7 | 58.3 | 5.7 | $6.57 |
| The 5.6 skill (3) | 114.0 | 52.0 | 5.0 | $4.29 (Opus $2.48, Haiku $1.80) |

*Clear errors* leaves out the borderline ones.

On beets, reading wasn't the problem. Sonnet had the code that proves an error on screen for 92-94% of the errors I could check, and reported 27-28% of those (Opus 37-43%). More thinking might close part of that gap. It might also just cost more.

**Question:** does Sonnet alone at high or xhigh effort find enough on both projects, and stay clearly cheaper than Opus alone? And does it beat the skill?

**The room is small.** To stay within 75% of Opus's cost, Sonnet can cost at most 1.38 times its medium runs on buildbot, and 1.31 times on beets. To be cheaper than the skill, at most 1.26 and 1.14 times.

## Setup

Sonnet 5.6 alone, with subagents and skills blocked. Task 43 (buildbot, 85 pages) and task 33 (beets, 80 pages). Tags `h1` to `h3` for high, `x1` to `x3` for xhigh. One run at a time.

`max` is left out: Anthropic's [guide on effort](https://platform.claude.com/docs/en/build-with-claude/effort) says to try `high` and `xhigh` on Sonnet 5.6 first, because `max` can use many more tokens for no gain.

## Stage 1: one run each, 4 runs

Both projects, at high and at xhigh. A level goes on to stage 2 if, summed over the two projects:

1. it finds at least 10% more real errors than medium: **206 or more** (medium: 187), and
2. it costs at most 80% of Opus alone: **$9.82 or less** (Opus: $12.28).

- **Both pass:** the one with more real errors goes on. If they're within 10% of each other, the cheaper one does.
- **None passes:** the test stops, I report it, and medium stays the advice for Sonnet.

One run can mislead: at medium, the five buildbot runs went from 102 to 133. So stage 1 only picks what to test further, and its cost limit is a bit looser than the final one.

## Stage 2: two more runs on each project, 4 runs

Read on the mean of all 3 runs per project, stage 1's included. Three separate conclusions:

| Conclusion | It holds if |
| --- | --- |
| **1. More effort finds more** | At least 15% more real errors than medium, summed over both projects, and the same for clear errors. Not fewer on either project |
| **2. Sonnet alone is good enough for big docs checks** | On each project, the lines the skill had to pass: at least 80% of Opus alone's real errors and of its clear ones, at most 75% of its cost, at most 1 in 10 claims wrong |
| **3. Sonnet alone beats the skill** | Number 2 holds, and on each project it finds at least 90% of the skill's real errors and of its clear ones, for less money |

In numbers:

| | buildbot: 2 | buildbot: 3 | beets: 2 | beets: 3 |
| --- | --- | --- | --- | --- |
| Real errors, at least | 119.5 | 149.7 | 82.9 | 102.6 |
| Clear errors, at least | 94.7 | 108.6 | 46.7 | 46.8 |
| Cost | at most $4.28 | under $3.91 | at most $4.93 | under $4.29 |

At medium, Sonnet already meets number 2 on buildbot. It fails on beets, so beets decides.

**What happens then, decided now:**

| Result | What I'd advise for big docs checks |
| --- | --- |
| Number 3 holds | Sonnet alone at that level, in place of the skill |
| Only number 2 holds | The skill stays first. Sonnet at that level becomes the simple option: no skill, no helpers, no setting |
| Neither holds | Nothing changes. Sonnet at medium stays the option for a tighter budget |

If one holds on one project only, it depends on the project, and it doesn't become general advice. The result gets published whichever way it goes.

## Scoring

Blind, by Opus 5.5, with the criteria and known-error lists used so far. Each packet also holds one medium Sonnet run that's already scored. It keeps its first score. If its real errors move by more than 10%, I say so next to the results.

| | buildbot | beets |
| --- | --- | --- |
| Stage 1 | `h1`, `x1`, old run `Sz2` | `h1`, `x1`, old run `Sz1` |
| Stage 2 | the two new runs, old run `Sz4` | the two new runs, old run `Sz3` |

The known lists have grown since the medium runs and Opus alone were scored. That can help the new runs a little.

**Every finished run counts.** A run cut off by the usage limit is set aside and started again under a new tag. After each run, a script checks in the transcript that every request used Sonnet 5.6 at the right level, with no helpers.

## Also reported, without a pass mark

- Tokens (new, re-read, written, thinking) and time per run.
- **Why it changed:** on beets, the share of errors with the proving code on screen, and the share of those it reported. That shows if more effort means more reading or more noticing.

## Cost and time

How much more high and xhigh use isn't known. I assumed 1.2 to 2 times medium's cost.

| | Cost (a guess) |
| --- | --- |
| Stage 1: 4 runs, 2 packets | $22-38 |
| Stage 2: 4 runs, 2 packets | $22-38 |
| **Both** | **$44-76** |

At medium, a run took 5 to 9 minutes. High and xhigh will probably take longer, and the usage limit can add waits.

## What this can't show

- Two projects and one kind of job. Nothing about coding.
- The medium runs, Opus alone and the skill ran 2 to 6 days earlier, not mixed in with these.
- Opus alone isn't tested at higher effort, so this isn't a full comparison of effort levels.
- Small differences. 3 runs per project at most, and the level that goes on is picked from single runs, so its first run may be a lucky one.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (prompts, runner, effort switch, scoring scripts, the medium results, global rules):

```
230cc7d7e9911724c7170097737448b728cb0152e7269f768f9a23c761e475cb
```

## Changes after this was written

None.
