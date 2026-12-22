# The 5.6 re-run: the same tests on Opus 5.6 and Sonnet 5.6

Written 2026-12-21, before any run.

**Why.** Every result up to v6 used Opus 5.5 and Sonnet 5.5. Opus 5.6 and Sonnet 5.6 came out on 21 December 2026, at the same prices. So: **do the earlier conclusions still hold with the new models, and what changes in cost and quality?**

The tasks, prompts, codebases, hidden tests and lists of known errors are the old ones. Nothing about them changes.

## What isn't the same as before

This compares 5.6 on today's Claude Code with 5.5 on an older one. **5.5 isn't run again, so a difference can't be put down to the model alone.**

| | Before | Now |
| --- | --- | --- |
| Opus, Sonnet | 5.5 | **5.6**, by full model ID, for the lead and for any Opus helpers |
| Haiku | 5.5 | 5.5 |
| Effort | medium | medium. Anthropic says a level doesn't mean the same amount of thinking on both |
| Claude Code | mostly 2.1.331 | **2.1.354**, fixed for the whole round |
| Web and network | web tools were on, and no run called them. A few runs downloaded Python packages | **off**, see below |
| My global rules | as they were on the day | today's, without one rule added on 18 December that tells Claude to check every claim, because it's so close to what the docs checks ask |
| Skill | the version of that day | the same version as in the runs each setup is compared with |

This has mattered before: Opus 5.5 alone on task 57 cost $0.82 and $1.07 in its first two runs and $0.19 to $0.46 in five later ones, on the same prompt.

## Offline, because this repo is public

The results, and several prompts, are on GitHub. A run that looked them up would be worthless. So each session runs in a box (`scripts/offline/claude`):

- **Shell commands have no network.** Localhost still works, because buildbot's tests need it.
- **Web search, web fetch and MCP tools are denied.**
- **It can't see** this repo, my other projects, other runs' clones, their transcripts and scratch files, finished handoffs, or the source checkouts (one shows where the errors were planted).
- Claude Code itself still talks to Anthropic, or nothing would run.

After every run a script lists any command that tried the network, and the round stops if a web tool was called or a wrong model answered. **What it can't rule out:** something the model already knows from training.

## Stage 1: 29 pairs, 3 runs each, 87 runs

| Task | Setups | Compared with the 5.5 runs |
| --- | --- | --- |
| 43, docs check on buildbot, 85 pages | Opus alone (F), Sonnet alone (S), 16 Haiku helpers (C16), 16 Opus helpers (O16), merge of saved Haiku reports with the skill's sentence (MK16) | F and S: 2 runs. C16: `n1`-`n5`. O16: `r1`-`r5`. MK16: `n1`-`n5` |
| 33, docs check on beets, 80 pages | 1 Haiku helper (C1), 16 (C16), merge of saved reports (MK16) | C1: `u1`-`u4`. C16: `u1`-`u3`, `u5`. MK16: `p1`-`p4` |
| 56, 57, 65 (coding) and 78 (code review), buildbot | Opus alone (F), Opus with Haiku helpers (C), Haiku then Opus review (R) | F: 2 runs, 7 on task 57. C: 7. R: 10 |
| 83, bigger feature, buildbot | F, C, R and the skill's mode 3 (M3) | 4 runs each |
| 86, the lock task, buildbot | F | 4 runs |
| 98 and 103, small features, buildbot | F, M3 | 4 runs each |

- **Tags `z1` to `z3`.** One run at a time, the order moved on by 10 places each round. A run cut off by the usage limit is done again under a new tag, and set aside.
- **Saved Haiku work is used again in MK16 and R,** so both Opus versions get exactly the same input. Run `z1` gets the first saved run of the later set (`n1`, `p1` or `w1`), and so on. Haiku isn't run again there, and its old cost is added to the total. For R, the review is compared with the 5.5 review of the same saved work first.
- **At 5.5 prices and usage: about $135.** Then I stop and decide on stage 2.

## Scoring

- **Coding:** the same hidden tests, care tests and buildbot's own suite as before.
- **Docs checks:** the same blind judging and criteria as v4 Part 1c (task 43) and v5 Part 1 (task 33). **The judge stays Opus 5.5,** in a separate session, offline too. Setup names and any mention of the model are removed from the answers.
- **Is the judge still the same?** It runs on a newer Claude Code now, so it's checked twice:
  - **Before any new answer is judged,** it re-judges v5 Part 1's first batch (4 answers, first scored 11, 22, 30 and 45 real errors). It passes if every answer lands within 3 real errors or 10%, whichever is more, and within 2 false claims. If not, I stop and look before going on.
  - **Every new batch also holds one or two old 5.5 answers,** mixed in and unmarked. If the judge scores those higher or lower than before, the new scores are reported with that gap next to them.
- **New real errors** go on the known list. Every claim in the old answers was already checked, so their scores only change if an old "false" verdict turns out to be one of the new errors. I check for that and label any change.
- **Task 78 and the care points of 57** are scored blind with v4 Part 4's criteria, also by Opus 5.5.
- **Cost** is per model, from Claude Code's own figures, checked against `verify_models.py`. Judging is reported apart.

## How the results are read, fixed now

**For each pair, on cost and on real errors:**

1. **Clear change:** the means are at least 20% apart, and the new and old runs don't overlap at all.
2. **Too close to call:** the means are at least 20% apart, but the runs overlap. That pair gets 2 more runs (`z4`, `z5`), once, and is read again with all 5. If they still overlap, it's "no clear change".
3. **No clear change:** anything else.

**Passing and care checks** are shown as counts, old and new. I call it a change only if one side passes every run and the other passes half or fewer.

**How often this is wrong by chance.** If nothing had changed, 3 new runs would still miss 5 old ones completely about 4% of the time, 4 old ones 6%, and **2 old ones 20%**. Five pairs have only 2 old runs (43 F and S, and F on 56, 65 and 78), so a clear change there is reported as a hint. With 29 pairs and more than one measure, one or two false alarms are likely.

**The earlier conclusions, tested again on 5.6 means:**

| # | Conclusion so far | It holds if |
| --- | --- | --- |
| 1 | On big docs checks, 16 Haiku helpers find more than Opus alone, for less | C16 finds at least twice F's real errors for at most 60% of its cost (task 43) |
| 2 | Opus helpers aren't worth it | O16 finds less than 15% more than C16 and costs at least 2.5 times as much |
| 3 | Splitting is what helps | C16 finds at least twice what C1 finds (task 33) |
| 4 | The skill's merge sentence cuts false claims | MK16 has fewer false claims than C16 on both docs checks. The merge reads other saved reports than the live runs, so this is a weaker test |
| 5 | Haiku then an Opus review is cheaper than Opus alone | R costs at least 25% less than F, summed over 56, 57, 65, 78 and 83, and passes at least as many runs minus 1. R leaves out the skill's brief, about $0.50 |
| 6 | Mode 3 pays off on a bigger feature | M3 costs at least 25% less than F on 83, and all its runs pass |
| 7 | On small features it depends | M3 is cheaper than F on 103 and dearer on 98 |
| 8 | Opus can't be counted on for the lock task | F fails at least 1 of 3 on 86 |

A conclusion that doesn't hold is reported just as clearly as one that does. The skill doesn't change because of this round alone.

## Stage 2, only if I decide to go on

The other task and setup pairs that used Opus or Sonnet, 2 runs each, or 1 where there was only 1: about 385 runs and $405 at 5.5 usage. Left out: setups with Haiku only, and arms E and G, two one-off checks of wording and of Claude Code's own prompt. It gets its own section here, committed before its first run.

## Fixed files

The runner checks this before every run. It's the SHA-256 of a list with the hash of every script, private prompt, hidden test, skill copy, saved Haiku result and global rule that stage 1 uses:

```
efe743169d86afb6835c916f4c45f14a5d5d738ef747e0c1e10a48aa3e398921
```

`scripts/run_bench.sh` is unchanged.

## Changes after this was written

**2026-12-22, during round 2:**

- **`t33-C1z2` is set aside and run again as `z2b`.** Its Haiku helper needed more than 10 minutes. Claude Code stops helpers 10 minutes after the lead's last turn, so Opus never wrote the report. From here on that limit is one hour (`CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=3600000`). An answer that isn't a full report no longer counts as a finished docs check. The other finished runs all have full answers.
- **Paused at the weekly usage limit** after 24 good runs of round 2. `t43-O16z2` and `z2b` were cut off and set aside. None of their helpers had finished, so there was nothing to resume, and that test starts fresh as `z2c`. More usage became available the same evening, so the two cut-off tests run again then.
- **Compaction, missed when this was written:** my settings let Opus 5.5 reach 500k tokens before Claude Code compacts the conversation. 5.6 has the default limit, and 7 of round 1's 8 docs checks were compacted once. It stays that way for all rounds.
