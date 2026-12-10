# v5 Part 1: the 1/4/8/16 split sweep on a second codebase (task 33, beets)

Written 2026-12-10 and committed before any run. The first part of v5.

**Why.** In v3 Part 2, the 85-page buildbot docs check (task 43) was split across exactly 1, 4, 8 or 16 Haiku helpers, with an Opus lead merging (`data/tasks-v15.md`). More helpers found far more for about the same money, and 16 was the best value:

| v3 Part 2, task 43, mean of 5 runs | C1 | C4 | C8 | C16 |
| --- | --- | --- | --- | --- |
| Real errors | 20.2 | 68.8 | 62.6 | 86.4 |
| Cost | $1.25 | $2.12 | $1.63 | $1.69 |
| Real errors per $ | 16.2 | 32.5 | 38.5 | 51.1 |

That's one task on one codebase, and the skill's "about 400 lines per helper" rule leans on it. A GitHub review (issue 1) asked for the sweep on a second codebase, and the reply said it's on the v5 list. **This part asks one question: does the same shape show up on a different docs check, in a different codebase?**

## Change before scoring (2026-12-10, labelled)

After the design was committed (`9c43eee`), the first two runs (C1 `s1`, C4 `s1`) showed a problem with the skill, not with the split. In C1, the single Haiku helper, handed about 8,300 lines, loaded the model-router skill itself: the trigger narrowed after GitHub issue 1 fires on any big reading job, helpers included. It picked mode 1, wrote a routing-log line saying `opus-alone`, and compared config keys with a script instead of reading the pages; its report covered 6 of 80 pages. C4's helpers (about 2,000 lines each) didn't load it.

Nothing had been scored and no answer had been read for content. Manuele decided to fix the skill and restart, so that C1 measures the split rather than the skill misfiring. Changes:

- **Skill** (`SKILL.md`, now `f789578...`): the description adds "never load it inside a subagent (a helper started with the Agent tool)"; a first line tells a subagent to stop and just do its brief; mode 2's helper brief adds "that it does its piece itself and doesn't load any skill". Nothing else in the skill changed.
- **Tags:** the restart uses `u1`-`u4` (`u5`, `u6` for repeats). The two `s1` runs are kept as a pilot on the old skill, reported in the write-up, not scored or counted.
- **Runner:** `data/private/v23_one_run.sh` now refuses to start unless `SKILL.md` matches the hash below, and reports how many times helpers called the Skill tool (want 0 in every run).
- **Side comparison:** C16 now runs a slightly different skill from v4 Part 5's C16, so that comparison is reported with this caveat.

The prompts, page groups, arms, order, scoring and rules are unchanged. Tags in the sections below were changed from `s<k>` to `u<k>`; nothing else in them changed except the skill line under Setup and the hashes under Files.

## Change to the order (2026-12-10, labelled, before round 3)

The design allows at most 2 rounds per calendar day, so rounds 3 and 4 would run on 2026-12-11 or later. Manuele isn't available then and asked to run all 4 rounds on 2026-12-10. This was decided after rounds 1 and 2's run reports (cost, helper counts, audit) but before any scoring or reading of answers for content.

- **What it costs:** the 2-rounds-a-day rule exists because Claude Code's behaviour has changed between days (v3 Part 1d), so runs from one day may not represent a setup. With all 16 runs on one day, this part's results speak for that day's Claude Code.
- **What it doesn't change:** every round still runs all four arms, rotated, so the arms are compared under the same conditions. The rules, prompts and scoring are unchanged.
- The write-up says all runs ran on one day, and names it as a limit.

## The task

Task 33 from v1 (`data/tasks-v4.md`), prompt unchanged: check every page in beets' `docs/plugins/` against the code. beets at commit `ab4bdfd` (`~/bench-src/beets`, the copy v1 and v4 Part 5 used). 80 pages, 8,331 lines, about 1.4 times task 43's pages. No planted errors, only real ones.

Why this one: v4 Part 5 already ran 16 helpers on it with fixed page groups, and its known list of real errors was built and checked claim by claim (61 from v1, minus 2 found wrong in v4 Part 5, plus 42 new finds from v4 Part 5: 101 errors, 48 of them borderline).

## Setup

Four arms, all the existing runner arm `C<N>`, no runner change:

| Arm | What runs | Runs |
| --- | --- | --- |
| **C1** | Opus lead with the model-router skill and `use haiku`, exactly 1 Haiku helper for all 80 pages, then the lead checks and merges | 4 (`u1`-`u4`) |
| **C4** | The same with exactly 4 Haiku helpers, one per fixed page group | 4 |
| **C8** | The same with 8 | 4 |
| **C16** | The same with 16 (the v4 Part 5 baseline, re-run on the same days as the others) | 4 |

16 runs. The split wording is v3's, word for word, built by `scripts/run_bench.sh` from the page groups (N = 4 shown):

> Use the model-router skill. use haiku. Split this task by page: use exactly 4 Haiku subagents, one for each group of pages below, and no other subagents. Give each subagent only its own group's pages: it checks their claims against the code and reports each claim that is wrong or out of date, with the doc file and line. Then check and merge their findings yourself and give the final report.
> Group 1: (paths) ...
>
> Task: (the task 33 prompt)

`PRINT_ONLY=1 SRC=~/bench-src/beets TASKS=data/tasks-v4.md SPLITS=data/splits-v23.txt scripts/run_bench.sh 33 C4 u1` prints any arm's exact prompt and flags.

- **Page groups:** `data/splits-v23.txt`. The 80 pages, sorted by path, cut into N contiguous groups of about equal line count; a page goes to the group holding its middle line. Same method as task 43's split; the script that made this file reproduces every N in `data/splits-v15.txt` (1, 3, 4, 8, 16) and `data/splits-v22.txt` (16) exactly. Group sizes: 8,331 lines for N = 1, 2,041 to 2,142 for N = 4, 934 to 1,107 for N = 8, 240 to 768 for N = 16. N = 16 is identical to v4 Part 5's groups, and C16 builds a byte-identical prompt to v4 Part 5's C16 (checked).
- **Lines per helper:** about 8,331, 2,083, 1,041 and 521. The skill's own rule (total ÷ 400, at most 16) would pick 16 here.
- **Skill:** the current skill (`ce3f5dd`, after the issue 1 fixes, plus the subagent fix in the labelled change above), so these are "new skill" runs. The prompt names the skill, so the narrower trigger doesn't matter here.
- Every run: headless, Opus lead, medium effort, `--permission-mode auto`, fresh clone, Claude Code version recorded.

## Order

Rounds k = 1 to 4, one run of each arm per round, order rotated by one place each round:

- Round 1: C1, C4, C8, C16
- Round 2: C4, C8, C16, C1
- Round 3: C8, C16, C1, C4
- Round 4: C16, C1, C4, C8

**At most 2 rounds per calendar day,** a round counting on the day it starts (this also keeps the live 16-helper arm to 2 runs a day). So at least 2 days. (Changed for this part: all 4 rounds on 2026-12-10, see the labelled note above.) One run at a time, with `data/private/v23_one_run.sh ARM u<k>` and a short report after each: cost per model, cache-read share, the lead's cost before, while and after the helpers ran, and helper count and models.

**A run counts only if:**

- It used exactly N subagents, all on Haiku, with no mismatches or fallbacks (checker), and
- its final answer is the whole report, not an addendum (checked by length and structure before judging, as in v3 Part 3).

A run that misses is set aside (files moved to `data/runs/dead/`) and the round's run is repeated under the next free tag (`u5`, then `u6`). If 2 runs of one arm miss, stop and ask. A run that hits the usage limit is set aside and re-run under the same rules.

## How runs are scored

Same method as v4 Part 5:

- **Judge:** a fresh Opus session with Agent and Skill blocked, reading only its packet and a read-only beets copy at `ab4bdfd`.
- **Batches:** one batch per round, holding that round's 4 answers. Setup words (helper counts, group numbers, the arm name) are stripped and the order is shuffled.
- **Per claim:** every distinct claim gets `correct`, `partial`, `false` or `unclear`, with the code line that settles it. Correct and partial claims are matched to the known list (101 errors, borderline flagged) or added as new finds (IDs starting with Y, numbered across batches). New finds join the list for later batches. As in v4 Part 5, a claim that the docs leave something out counts as false unless the omitted detail makes the doc wrong.
- **Spot checks:** I check every new find and a sample of `false` verdicts against the code myself.

**Per run:**

- **Real errors:** distinct correct or partial errors.
- **Strict:** real errors minus the borderline ones.
- **False claims** and total claims.
- **Cost**, split per model, with Haiku past 100k tokens shown separately; cache-read share; the lead's cost by phase.
- **Wall time**, from transcript timestamps.

Means per arm come with the cheapest and dearest run.

## Decision rules (fixed now)

Means over the 4 counted runs per arm, real errors on the list as it stands after this part's judging.

1. **More helpers find more:** C16's mean real errors are at least 1.5 times C1's. (On task 43: 4.3 times.)
2. **16 is the best value:** v3's rule picks 16. The rule: the arm with the most real errors per dollar; if the next arm is within 10% on that measure, take the one that found more real errors in total.

Verdicts:

- **Both hold:** the sweep repeats on a second codebase. The write-ups say so, and the README's split result stops being "one task".
- **Rule 1 holds, rule 2 fails:** splitting helps here too, but 16 isn't the best value. Reported with the arm that is, as a reason to look again at the skill's "about 400 lines per helper" rule. Nothing in the skill changes in this part; any change is a separate decision for Manuele, proposed afterwards.
- **Rule 1 fails:** the split effect doesn't repeat. The write-ups say the task 43 result didn't carry over, whatever rule 2 says.

Reported either way, with no rule:

- False claims per arm (on task 43 they rose with N: 0.2, 3.2, 2.8, 10.0).
- Strict counts, cost per model, real errors per dollar, wall time, the worst run next to the mean.
- How much of C1's and C4's Haiku cost is past the 100k price step.
- C16 against v4 Part 5's C16 runs `p1`-`p4` (same prompt, earlier days; Part 5's ran on 2026-12-08, on the same day the issue 1 skill fixes were committed, so possibly an older skill).
- For context only: v1's Opus-alone runs on this task (A, re-checked: 41 and 33 of the 61 then known). Different list, Claude Code version and skill, so not compared by any rule.

## Weaknesses

- **4 runs per arm.** v3 had 5. Rule thresholds are wide on purpose.
- **The judge is Claude Opus,** and so is the lead in every arm. A non-Opus judge was considered for v5 and set aside.
- **The known list comes from v1's runs and v4 Part 5's 16-helper runs,** so it may lean toward what 16 helpers find. New finds from any arm are judged and added, as on task 43, and all four arms are scored on the same final list.
- **Omission claims:** v4 Part 5 showed that on this task many false claims are true omissions ("the option list leaves out X"). The rule above treats them the same in every arm.
- **Still docs checks.** A second codebase, but the same kind of review, and the friendly case for splitting (pages barely overlap).
- **The skill and Claude Code version differ from v3's,** so only this part's own arms are compared by the rules; v3's numbers are the shape to compare against, not a baseline.
- **Safety:** every run is on a beets copy. No run touches the small private project, network services, package installs or `sudo`. Commands are audited after each run.

## Cost estimate

From v3 Part 2 and v4 Part 5, scaled for 1.4 times the pages:

- C1: about $1.50-3 (one helper reading everything will spend most requests past Haiku's 100k price step).
- C4: about $2-3. C8: about $1.50-2.50. C16: about $1.70-2.10 (v4 Part 5: $1.66-2.07).
- **About $30-40 for 16 runs,** plus 4 judge batches (v4 Part 5: $8.64 for 4).

Time: about 25 minutes per round, 2 days at least.

## Files

- `data/splits-v23.txt`: the page groups for N = 1, 4, 8 and 16.
- `scripts/run_bench.sh`: unchanged (arm `C<N>` with `SPLITS=`, added in v4 Part 5).
- Private: `data/private/v23_one_run.sh` (one run plus the short report; checks no API key or subagent model override is set, beets is at `ab4bdfd` and no leftovers exist), `data/private/scripts/v23_make_splits.py` (makes and checks the page groups).

```
92210ba02109ea067520599eff28632d8c7049736fab5871bb79fcc7fb49a7f1  scripts/run_bench.sh
6a6640f375b4b4ebc99d3e947bab1be8614062466b4320903f47e90fa7410117  data/splits-v23.txt
41785888aeb0a4c581bbe04408198bf73ce69f50cc625a800ce00d1be9be91e9  data/private/v23_one_run.sh
61c29ef5cfe6c2425226a53ef838ffb7c96f16df1e5479d0f93b11249c090042  data/private/scripts/v23_make_splits.py
7c75078d4b19e63a8d9a09971fd45c5db20286c9ae5521c17d7a63191455d41d  data/ground-truth/t33-real.md
f7895785176dfc67d9eb6a1bf9bae30a5528b2a5820253ce807d686e9f81a9e5  skills/model-router/SKILL.md
```

Hashes as of the labelled change (2026-12-10). At commit `9c43eee` they were `3c6460b4...` for `v23_one_run.sh` and `01828195...` for `SKILL.md`.

`t33-real.md` holds the 61 errors from v1; v4 Part 5's 42 new finds and its two corrections are kept in that part's private judge key, and both are used as the starting list here.
