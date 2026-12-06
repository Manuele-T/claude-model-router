# Task set v17: a gentler merge on the big review (v4 Part 1b)

Written and committed before any run (2026-12-06), after Part 1 was judged. It's a follow-up to Part 1, so it says plainly what Part 1 found and why this test exists.

**Why.** In v4 Part 1 (`data/tasks-v16.md`), the 16 Haiku helper reports of each baseline run (C16), joined with nothing removed, held 106 real errors and 15.2 false claims per run. Opus's merge kept 84.8 and 5.4. So the merge works mostly as a filter: it drops about two thirds of the false claims and about a fifth of the real errors with them. This part asks one question: **does a merge told to drop only what the code clearly disproves keep more of the real errors, without letting the false claims back in?** And can Haiku do that merge?

## Setup

- **No helpers run.** Each run merges the 16 saved helper reports of one v4 Part 1 C16 run (`n1` to `n5`), so every arm sees exactly the same reports, and each report set is merged once by every arm (a paired design).
- **The saved reports:** each helper's final report, exactly as its lead received it, in group order under `## Group k` headings, with nothing deduplicated or edited. The only change: the old clone's absolute path is removed, so file paths read relative to the repository root. Built by a private script from the transcripts; hashes below.
- **Each run:** a fresh clone of `~/bench-src/buildbot-planted`, with the reports copied in as an untracked `helper-reports.md` at the root. Headless, medium effort, `--permission-mode auto`, **Agent and Skill blocked** (one session, no subagents), Claude Code version recorded. Task 43's prompt unchanged from `data/tasks-v5.md`.

## Arms

| Arm | Merger | Merge wording | Runs |
| --- | --- | --- | --- |
| MS16 | Opus | **Standard:** the sentence C16's lead got in Part 1 | 5 (`n1`-`n5`) |
| MG16 | Opus | **Gentle** (below) | 5 |
| MH16 | Haiku (`--model haiku`) | **Gentle** | 5 |

15 runs. Run names `t43-MS16n1`, `t43-MG16n1`, `t43-MH16n1` and so on.

**Prompt** (all three arms):

> Sixteen subagents each checked one group of the pages for the task below and reported back. Their reports are in helper-reports.md at the repository root, one section per group. Don't start any subagents. [merge wording]
>
> Task: [task 43 prompt]

- **Standard:** `Check and merge their findings yourself and give the final report.`
- **Gentle:** `Merge their findings into one final report. Remove duplicates. Drop a claim only if you check the code and it clearly shows the claim is wrong. Keep every claim you can't disprove. Then give the final report.`

`PRINT_ONLY=1 TASKS=data/tasks-v5.md scripts/run_bench.sh 43 MG16 n1` prints any arm's exact prompt and flags. The existing arms build byte-identical prompts to before this change (checked for A, B, C, D, F, H, R, S, C1, C4, C8, C16, O16, CH16, CO16, H16, HV16, CL16).

**MS16 is the control.** A merge of saved reports isn't quite a live run: the live lead also wrote the helper prompts and saw the helpers working. MS16 shows how close a saved-report merge with the standard wording comes to the live C16 merge, so MG16 and MH16 are compared with MS16, not with the live runs.

## Order and pacing

Rounds of 3 (one run per arm, report set `n<k>` in round k), arm order rotated by one place each round (round 1: MS16, MG16, MH16; round 2: MG16, MH16, MS16; and so on). One run at a time. Rounds may run on the same day: no helpers run, so the day effects seen with long multi-agent runs matter less here.

## How runs are scored

Same method as Part 1: every claim in every final answer judged blind by fresh Opus sessions (setup words stripped, answers shuffled), against `~/bench-src/buildbot-planted`, with the known list as it stood at the end of Part 1 (179 real errors found there, plus the planted ones). 15 answers in 3 batches of 5, each batch mixing arms. New finds get new ID letters and join the list for later batches. Spot checks of new finds and false verdicts against `~/bench-src/buildbot`.

**Per run:** real errors, strict (borderline excluded), planted found (of 20), false claims, cost split per model, wall time.
**Per arm:** means, with the cheapest and the most expensive run next to every mean cost.
**Paired view:** for each report set, the live C16 merge (Part 1), MS16, MG16, MH16, and the no-merge U16 reference side by side.
**Whole-setup cost:** a merge arm's cost plus the mean Haiku cost of the helpers that wrote the reports ($0.38 per run in Part 1), shown separately.

## Decision rules (fixed now)

Against MS16's means:

1. **The gentle wording goes into the skill's mode 2 merge** if MG16's real errors are at least 5% higher, its false claims at most 1.5 times MS16's, and its cost at most 30% higher. If it passes, it ships only after a short live check (C16 with the gentle wording, 3 runs) shows real errors at least as high as Part 1's C16.
2. **Haiku as the merger** becomes a cheap option for big reviews if MH16's real errors are within 10% of MS16's and its false claims at most 1.5 times MS16's. Like Part 1's Haiku-only setup, it would need the session itself on Haiku, so it can't be one click in the skill.
3. **Control check:** if MS16's mean real errors differ from Part 1's C16 (84.8) by more than 15%, saved-report merges don't stand in for live ones well. Results are then reported as measured, and rule 1 needs the live check before anything changes.
4. Anything else: reported as measured, no change to the skill.
- **A run counts only if** it starts no subagents and its final answer is a whole report. If 2 or more of an arm's 5 runs miss, stop and ask.

## Weaknesses

- One task, one codebase, the friendly case for merging (pages barely overlap).
- The gentle wording is mine.
- The reports come from 5 runs only, so the paired comparison has 5 pairs.
- The judge is Claude Opus.
- **Safety:** every run is on a buildbot copy. No run touches the small private project, network services, package installs or `sudo`. Commands are audited after each round.

## Cost estimate

Guesses per run: MS16 and MG16 about $1.20-1.80 (the live lead's Opus cost was $1.50 including writing the helper prompts), MH16 about $0.10-0.20. About $15-18 in total, one usage window. Judging is 3 batches.

## Files

- `scripts/run_bench.sh`: new arms `MS16`, `MG16`, `MH16` (they need `REPORTS=<file>`); existing arms unchanged.
- Private: `data/private/scripts/v17_reports.py` (builds the saved report files), `data/private/v17-reports/C16n1.md` to `C16n5.md`, `data/private/v17_one_run.sh` (one run plus the short report; it refuses a report file whose hash differs from the list below).

```
8c0e90e15cc8c5d5eb9ebeb81c938cc50e64f42ab3e6b77a3477bf2befcb130c  run_bench.sh
e60c7665ae4afb4e571af4fcb76ecc8cd6f4ffc6ec7504c06d083aabf60ce579  v17_one_run.sh
37601f40430216145ef00a096d7a746f2accef9e58eaa350c73105bdc5c50017  v17_reports.py
36c6208c3a27f45897d625f651caf62da9340ae9c571aecedb9a890d4a4b7ab2  C16n1.md
6f75ba5b46b4e550602926727f265a37e7c9df73a5ca318d48ebab8a9cede548  C16n2.md
f39421904fab2ee3a363cf139b04d3d0f04633396a6b508cd23a5f9aa6decbaa  C16n3.md
b43c550fc6e950e7fc392b432aebfef03da5e66152593f56ccc202ed033d899f  C16n4.md
99dff7af36a801a0f4ff3e6ad6e2be900f24dcc940e7daf6d90cb5fc9aa56bcf  C16n5.md
b10f9046dea4c27d5243da10bc894ade4afe05e8882e8c5b03ff225702d99862  SKILL.md
```
