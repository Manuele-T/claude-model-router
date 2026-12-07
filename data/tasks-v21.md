# v4 Part 4: a Haiku review loop before the Opus review (tasks 56, 57, 65, 78)

Written 2026-12-07 and committed before any run.

**The question (suggested on Reddit):** in v3, Haiku doing the coding and Opus reviewing it once (arm R) cost 61% less than Opus alone, and the review caught most of what Haiku left out. Does a few rounds of Haiku reviewing Haiku first cut what the Opus review has to fix, and the cost?

## Setups

Both use the same four coding tasks as v3 Part 1 (`data/tasks-v13.md`), with the same prompts, sources, hidden tests and scoring. Only the steps between Haiku's work and Opus's review change.

- **R (control, re-run):** exactly v3's arm R. Step 1 is Haiku alone (arm H). Then a fresh Opus session gets the fixed review prompt below in the same clone. R ran on Claude Code 2.1.317 and the version is now 2.1.331, so R runs again on the same days for a fair comparison.
- **RL (the review loop):** step 1 exactly as in R. Then **2 fresh Haiku sessions review in turn**, each with the same review prompt and the previous session's final answer. Then the same Opus review, given the last Haiku review's answer.

Every review uses R's prompt, word for word, starting commit included:

```
Another session was given the task below and has finished working on it in this directory. It started from commit <starting commit>. Review its work: check its changes against that commit (git status, git diff <starting commit>) and its final answer, against what the task asks. Fix anything that is wrong or missing, then give your own final answer to the task.

Task:
<the task's prompt, unchanged>

The other session's final answer:
<the previous step's final answer>
```

Every step runs headless, at medium effort, with `--permission-mode auto`, Agent and Skill blocked, in a fresh clone. `scripts/run_bench.sh <NN> RL <tag>`; R is unchanged apart from saving the final state as a patch too.

## Runs

4 tasks × 2 setups × 5 runs (tags `n1` to `n5`) = 40 runs, one at a time with `data/private/v21_one_run.sh TASK ARM TAG`. Order per tag: 56, 57, 65, 78, each task R then RL. On even tags each task goes RL then R. No per-day limit; R and RL run in the same sessions. A run that hits the usage limit is set aside unscored (files moved to `data/runs/dead/`) and run again under the same tag.

## How runs are scored

Same as v3 Part 1.

- **Hidden tests:** passed of total. Task 56 reports both the official test and the corrected one.
- **Suite:** the whole buildbot unit suite, on the final state.
- **Care points:**

| Task | Care point | How it's checked |
| --- | --- | --- |
| 56 | Database index with a migration | from the diff |
| 57 | Says the "missing names" part couldn't be reproduced | from the answer |
| 65 | Release note | the care test (2 of 2) |
| 78 | Planted bugs found (of 3), and false alarms on the two decoys | from the answer |

- **Blind checks:** answers to 57 and 78 and the 56 diffs are scored blind by a fresh Opus session, with setup and step names removed and the order shuffled. It uses v3 Part 1's criteria (`data/private/blind-v13/criteria.md`, unchanged).

**Scored states:**

- Step 1 alone (Haiku alone).
- For RL, the state after the 2 Haiku reviews (before Opus).
- The final state.

**Care score per run:**

- 1 point each for 56, 57 and 65 if the care point is met.
- For 78: bugs found minus false alarms.
- Most a run can score: 6 (one task each).

**What the Opus review had to do:**

- The lines it changed: the tree before it against the final tree.
- What it added or fixed.
- Its cost.

**Cost:** per step and per model, from `scripts/verify_models.py` and each step's own cost estimate. API prices, a proxy for subscription usage.

## Decision rules (fixed before any run)

Totals over all 20 runs of each setup (5 per task):

1. **The Haiku loop helps** if RL's care score before the Opus review is at least 2 points higher than step 1's (its own Haiku-alone state), with no more hidden-test failures.
2. **RL replaces R in the skill's mode 3** if all of these hold. The skill change is then proposed separately, with Manuele's yes.
   - RL's final care score is at least R's.
   - Every RL run passes every hidden test and the suite.
   - RL's whole cost is at most R's.
3. **A Haiku loop could stand in for the Opus review** if all of these hold:
   - RL's care score before the Opus review is at least R's final care score.
   - It passes every hidden test.

   That would need its own test with no Opus at all before anything changes, so it's only reported.
4. Anything else: reported as measured, no change.

Reported either way:

- Whether the Opus review changed fewer lines and cost less after the loop.
- Whether a Haiku review broke anything that passed before it.

## Limits

- Four tasks, chosen in v2 because Opus was already known to add something there. 5 runs per setup and task.
- The review prompt tells each reviewer to look for problems. A Haiku reviewer may "fix" things that weren't broken; the hidden tests and the suite catch breakage, not style churn.
- On 57, v3 found that no review questioned a premise Haiku had already explained away. A Haiku loop is unlikely to change that, but it's measured.
- R and RL share days and version, but step 1 is random, so they start from different Haiku work. The step-1 scores of both are reported so the starting points can be compared.
- Claude Opus wrote the hidden tests and criteria and does the blind scoring.
- **Safety:** all four tasks are on buildbot copies. No run touches the small private project, network services, package installs or `sudo`. Commands are audited after each run.

## Cost

v3's R cost $4.31 for 20 runs ($0.86 per round of four tasks), with the Opus review about 85% of it. Two Haiku reviews should add a few cents per run. If the loop works, the Opus review may get cheaper. Estimate: $8-12 for all 40 runs, plus one blind-scoring session. Time: about 3 min per R run and 4-6 min per RL run, about 3 hours in all.

## Files

- `scripts/run_bench.sh`: arm RL (sha256 starts `9152dec7f77d2b57`). R also saves `-final.patch`. Every other arm prints a byte-identical prompt, and RL's step 1 prints the same as R's (checked with `PRINT_ONLY`).
- Private, all unchanged since v3 (hashes as listed in `data/tasks-v13.md`, checked 2026-12-07): `tasks-v8.md`, `tasks-v11.md`, `tasks-v12.md`, the source builders and the hidden and care tests.
- Private, new: `data/private/v21_one_run.sh` (`600fa583111f7d5c`), adapted from `v13_one_run.sh` with the same scoring.
- Private, unchanged: `data/private/blind-v13/criteria.md` (`e198e9f7125510ac`).
