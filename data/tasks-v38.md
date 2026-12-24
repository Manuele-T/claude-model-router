# The 5.6 re-run: tuning Opus 5.6 with Haiku helpers

Written 2026-12-23, before any run. Same models, Claude Code version (2.1.354), offline box and page groups as `data/tasks-v31.md` and `data/tasks-v33.md`.

**Goal:** Opus 5.6 at a cost closer to 5.5's, that still gains from splitting the work across subagents.

**Starting point:** 16 Haiku helpers and an Opus told to read less (`data/tasks-v33.md`, version `q`). One run per codebase so far:

| | Opus alone | With helpers, normal | With helpers, reads less |
| --- | --- | --- | --- |
| buildbot: real errors (without borderline) | 149.3 (118.3) | 169.0 (122.3) | 132 (104) |
| buildbot: false | 1.7 | 9.3 | 7 |
| buildbot: cost | $5.71 | $6.86 | $3.97 |
| beets: real errors (without borderline) | 103.7 (58.3) | 113.7 (57.0) | 95 (49) |
| beets: false | 5.7 | 9.0 | 3 |
| beets: cost | $6.57 | $7.24 | $4.09 |

**What the saved runs show:**

- **Errors are lost at the helpers.** Of the 43 errors this run lost on buildbot, no helper reported 36 (22 of 38 on beets). Matched by page and line, so approximate.
- **Opus's money goes on new text.** On buildbot that was 243k tokens, about $1.94 of its $3.20. A good part of it is code and doc lines printed to check findings, up to 50k characters at a time.

**Question:** can the helpers find more, or can Opus check for less, without losing what the other side gains?

## Setups, one change at a time

All of them are the starting point plus one change:

| Arm | Change | What it should do |
| --- | --- | --- |
| **Q** | None, a repeat | Shows how far one run moves by chance |
| **QE** | Helpers at xhigh effort (now medium) | Haiku finds more by itself |
| **Q2** | Two independent helpers per page group, 32 in all | One catches what the other misses |
| **QN** | Opus checks each finding on a few lines | Opus takes in less text |

**Wording:**

- **QE** adds this line to the prompt, before the task: `Start every subagent at xhigh effort: pass effort "xhigh" on every Agent call.`
- **Q2** changes one sentence of the prompt. "use exactly 16 Haiku subagents, one for each group of pages below, and no other subagents" becomes `use exactly 32 Haiku subagents, two for each group of pages below, and no other subagents. Give both subagents of a group the same brief, and don't tell them about each other.`
- **QN** adds a fifth rule to the reading instruction, in `scripts/offline-tune/narrow.txt`: at most 10 lines for each finding it checks, many findings in one command, and more only if those lines leave one undecided.

`scripts/offline-tune/claude` makes these changes just before each session starts, so `scripts/run_bench.sh` stays as it is.

**Why xhigh and not high:** with one run each, only a big effect shows. In v4, xhigh made Haiku write 2.4 times as much, so it does change what Haiku does. There it also kept more false claims (8.4 against 6.6), so that's the risk to watch.

**Left out: Opus waits for all helpers before checking.** On beets it already did, and buildbot shows why it wouldn't save much. It only avoids re-reads, and all of buildbot's re-reads cost $0.67.

## Stage 1: buildbot, 4 runs

Task 43, arm C16, one run each, tags `tq1` (Q), `te1` (QE), `tn1` (QN) and `td1` (Q2), in that order. The baseline is the mean of Q's new run and the old one. A change goes on to stage 2 if it passes its line and makes **at most 9 false errors** (normal 5.6 with helpers: 9.3):

| Arm | Passes if |
| --- | --- |
| QE, Q2 | At least 10% more real errors than the baseline, with and without borderline, for at most $4.85 (85% of Opus alone) |
| QN | At least 15% cheaper than the baseline, with at least 90% of its real errors, with and without borderline |

If the better of Q's two runs found over 15% more real errors than the other, one run per arm can't answer this. Then each arm gets one more run (tags with `2`, reverse order) before I read the rules, now on the means.

**First, a small check:** one session that starts 32 Haiku helpers at xhigh, each only answering "ok". If they don't all start, or not at xhigh, nothing else runs.

## Stage 2: the best mix, 6 runs

- **What's in it:** QN if it passed, plus QE or Q2. If both of those passed, the one with more real errors per dollar.
- **Where:** tags `tm1`-`tm3`, 3 runs on buildbot and 3 on beets, which played no part in choosing the changes.
- **If nothing passed:** no stage 2. I report that these changes don't help, and the starting point stays the best we have.

**The goal is met if, on each codebase, the mean of 3 runs has:**

| | buildbot | beets |
| --- | --- | --- |
| Real errors, at least (90% of Opus alone) | 134.4 | 93.3 |
| Without borderline, at least (90%) | 106.5 | 52.5 |
| False, at most | 9 | 9 |
| Cost, at most (75% of Opus alone) | $4.28 | $4.93 |

It also has to find more real errors than Sonnet alone at medium effort (121.0 and 66.0), which is simpler and costs $3.10 and $3.77.

The starting point just misses this: 132 and 104 on buildbot, 49 without borderline on beets.

## Scoring

Blind, by Opus 5.5, with the criteria and known-error lists used so far. Stage 1 is one packet: the 4 new answers and the old Q run (`C16q1`), which keeps its first score. If its real errors move by more than 10%, I say so next to the results. Stage 2 is one packet per codebase, each with an old scored answer.

## Also reported, without a pass mark

- Tokens split by model into new, re-read and written, Opus's cost before, while and after the helpers ran, and time.
- **Why it changed:** how many known errors the helpers reported, how many Opus left out, and how many it found itself (`data/private/lost_errors.py`). For Q2, how many only one of the two helpers had.
- **A run counts** only with the right number of helpers, all on Haiku, and at the effort asked for, checked in the transcripts.

## Cost and time

Guesses, because three of the arms are new:

| | Runs | Cost |
| --- | --- | --- |
| Stage 1 | 4 and the small check | $16-25, plus about $4 scoring |
| One more run each, only if the baselines are too far apart | 4 | the same again |
| Stage 2 | 6 | $24-30, plus about $6 scoring |

The normal and "reads less" runs took 5 to 9 minutes each. QE may take a good deal longer.

## What this can't show

- Small effects. Stage 1 only picks what's worth repeating.
- Whether a change works for summaries, audits or coding.
- Whether it works through the skill on its own. The page groups and the reading instruction are given here. If the goal is met, the wording goes into the draft skill, and Part 2 of `data/tasks-v36.md` has to be redone with it.
- How the changes work together, beyond the one mix in stage 2.
- The runs of Opus alone and Sonnet alone are from 1-2 days earlier, not mixed in with these.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (the stand-in, prompts, skill copies, page groups, runners, scoring scripts and global rules):

```
2d506f20c51b128def17a2e7f7164b55b86416f636a2b80cdcc0da4741188db2
```

## Changes after this was written

**1. A run set aside (2026-12-23, before any result).** `tq1` was stopped by hand after 3 minutes, with 4 of 16 helpers missing. It's never counted. `tq1b` replaces it, from the start.

**2. Stage 2 runs QN and Q2 together (2026-12-23, decided after seeing stage 1, before any stage 2 run).** The rule above allows only QN, because Q2 didn't pass. Stage 1, one run per change on buildbot:

| | Baseline (2 runs) | QE | Q2 | QN |
| --- | --- | --- | --- | --- |
| Real errors (without borderline) | 136 (107.5) | 186 (134) | 153 (115) | 133 (98) |
| False | 4 | 12 | 3 | 5 |
| Cost | $3.90 | $9.09 | $4.62 | $2.80 |
| Opus, Haiku | $3.10, $0.80 | $5.07, $4.02 | $3.22, $1.40 | $2.24, $0.56 |
| Verdict | | Fails: cost, false | Fails: needed 118.25 without borderline | Passes |

- **Why:** QN's run is under both error lines of the goal (134.4 and 106.5), so QN alone will probably miss it. Q2's run is over both and misses only on cost.
- **What it means for the result:** the mix was picked after seeing buildbot's results, so buildbot's 3 runs aren't an independent test of the choice. Beets is, because it played no part in it.
- **Not changed:** the runs, tags, scoring and the lines for meeting the goal. If the mix misses a line, the goal isn't met.
- **Not shown by this:** how QN alone does in repeats, or how much of the result comes from each of the two changes.

**3. A second run set aside (2026-12-24).** `t43-C16tm2` hit the 5-hour usage limit before its final answer ($4.36). `tm2b` replaces it, from the start.

## Results of stage 2 (2026-12-24)

**The goal isn't met on either codebase.** Means of 3 runs, two helpers per group plus the narrow check:

| | buildbot | needed | beets | needed |
| --- | --- | --- | --- | --- |
| Real errors | 155.3 (173, 137, 156) | 134.4 | 102.0 (98, 114, 94) | 93.3 |
| Without borderline | 115.3 (125, 104, 117) | 106.5 | **52.3** (48, 56, 53) | 52.5 |
| False | 1.3 | at most 9 | 4.0 | at most 9 |
| Cost | **$5.10** (6.67, 4.51, 4.11) | at most $4.28 | **$5.63** (5.14, 6.49, 5.26) | at most $4.93 |
| Opus, Haiku | $3.25, $1.84 | | $3.01, $2.62 | |
| More real errors than Sonnet alone | yes (121.0) | | yes (66.0) | |

- **Errors are close to Opus alone** (149.3 and 103.7), but the cost is only 11% and 14% lower, not 25%.
- **The narrow check's saving didn't last in the mix.** Opus printed less, but it got twice as many reports and was woken for nearly every helper that finished. Its cost stayed at $3.25, against $3.10 for the stage 1 baseline.
- **Many helpers went over 100k tokens,** where Haiku costs five times as much: 6 to 25 of 32 per run on buildbot, 13 to 23 on beets. That surcharge is $0.72 and $1.34 per run on average.
- The old answers, scored again, moved by 1% each. All six costs match Claude Code's own within 1 cent.
