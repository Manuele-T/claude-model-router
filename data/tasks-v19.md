# v4 Part 1d and Part 2: a Haiku merge with the skill's sentence, and a fresh Opus merge step live (task 43)

Written 2026-12-06, after Part 1c ran and was scored, and committed before any run of either part.

**Why.** In Part 1c (`data/tasks-v18.md`), a fresh Opus session merging the 16 saved Haiku helper reports with the skill's merge sentence ("Read every result. Check each finding against the code before keeping it, and drop what you can't confirm. Many small helpers find more but also make more false claims.") kept 99.4 real errors and 1.4 false claims per run. The live Part 1 baseline (C16) kept 84.8 and 5.4. Two questions follow:

- **Part 1d:** can Haiku do that merge? In Part 1b, Haiku with the gentle wording filtered nothing (15.2 false claims). Does it filter with the strict sentence, and does higher effort help?
- **Part 2:** does a fresh Opus merge step hold up live, with new helper reports instead of saved ones?

## Part 1d: Haiku merges the saved reports with the sentence

Same as Part 1c (same 5 saved report sets `n1`-`n5`, same prompt word for word, Agent and Skill blocked, no helpers), with Haiku as the merger:

- **KH16:** Haiku, medium effort (the effort every run so far used).
- **KX16:** Haiku, xhigh effort.

Before the design, a one-prompt check (2026-12-06): Claude Code 2.1.331 accepts `--effort xhigh` with Haiku without an error, and the reply used more output tokens (132 against 93 at medium on the same prompt). Transcripts don't show the thinking text, so output tokens per run are the measure of whether effort changed anything.

10 runs, `t43-KH16n1` to `t43-KX16n5`. Rounds of 2 (report set `n<k>` in round k), order swapped each round (round 1: KH16, KX16; round 2: KX16, KH16; and so on), one at a time, same day allowed (no helpers run). Run one with `data/private/v17_one_run.sh KH16|KX16 n<k>`.

## Part 2: a fresh Opus merge step, live

**CM16:** the Part 1 baseline (C16: the skill, `use haiku`, the 16 fixed page groups, one Haiku helper per group), except the lead doesn't merge. When the helpers have reported, it writes their reports unchanged to `helper-reports.md` and starts one Opus merge subagent with exactly Part 1c's merge prompt. Its report is the final answer. The added text:

> When all 16 have reported, don't check or merge their findings yourself: this replaces the merge step above. Write every helper's report, in full and unchanged, to helper-reports.md at the repository root, one section per group (## Group 1 to ## Group 16). Then, as the only exception to "no other subagents" and overriding "use haiku" for this one subagent, start one merge subagent (model: opus) with exactly the prompt between the two lines below. Give its report as your final answer, in full and unchanged.

followed by Part 1c's merge prompt between two `----------` lines. `PRINT_ONLY=1 TASKS=data/tasks-v5.md scripts/run_bench.sh 43 CM16 r1` prints the whole prompt. The skill itself is unchanged (hash below).

5 runs, `t43-CM16r1` to `r5`, one at a time, at most 2 per calendar day (the v3/v4 rule for runs with helpers). Run one with `data/private/v16_one_run.sh CM16 r<k>`; it also runs `data/private/scripts/v19_cm16_check.py`, which reports the helpers and merge subagent by model, whether the merge prompt matches the design exactly, the sections and size of `helper-reports.md` against the helpers' own reports, and how closely the final answer matches the merge subagent's report.

**A CM16 run counts only if** it has 16 Haiku helpers and exactly one Opus merge subagent, `helper-reports.md` has 16 group sections, and the final answer is the merge subagent's whole report. If 2 or more runs miss, stop and ask.

Every existing arm builds a byte-identical prompt to before this change (checked for A, B, C, D, F, H, R, S, C16, O16, CH16, CO16, H16, HV16, CL16, MS16, MG16, MH16, MK16). `run_bench.sh` now takes the effort from the arm (medium for every arm except KX16).

## How runs are scored

Same as Parts 1-1c: every claim in every final answer judged blind by fresh Opus sessions (setup words stripped, answers shuffled), against `~/bench-src/buildbot-planted`, with the known list as it stood at the end of Part 1c. Part 1d: 2 batches of 5, each mixing KH16 and KX16 (new-find letters J, then U). Part 2: 1 batch of 5 once all CM16 runs are done (letter F). Main count: every claim in the final answer. Spot checks of new finds and a sample of verdicts against `~/bench-src/buildbot`.

**Per run:** real errors, strict, planted found, false claims, claims, cost split per model, output tokens, wall time. **Paired view** (Part 1d) per report set: live C16, MS16, MK16, KH16, KX16, U16. **Whole-setup cost** for Part 1d adds the helpers' Haiku cost from Part 1 ($0.38).

## Decision rules (fixed now)

**Part 1d,** against MK16's means (same reports, same sentence, Opus):

1. **A Haiku merge with the sentence is a cheap option for big reviews** if its real errors are within 10% of MK16's 99.4 (at least 89.5) and its false claims are at most the live baseline's 5.4. KH16 and KX16 are judged separately; if both pass, the cheaper whole setup is named.
2. **Effort:** if KX16's mean output tokens are under 1.2 times KH16's, the write-up says xhigh made no visible difference.
3. Passing rule 1 changes nothing in the skill on its own: a Haiku merge step would need a live test like Part 2.

**Part 2,** against Part 1's C16 means:

4. **The fresh merge step goes into the skill's mode 2** if CM16's false claims are at most half of C16's (2.7 or fewer), its real errors at least C16's (84.8 or more), and its whole cost at most twice C16's ($3.76 or less). The skill change is then proposed separately, with Manuele's yes.
5. Anything else: reported as measured, no change to the skill.

## Weaknesses

- One task, one codebase, the friendly case for merging (pages barely overlap). The judge is Claude Opus.
- Part 2 compares with C16 runs from 2-4 December. Same Claude Code version (2.1.331) so far, but day effects can't be ruled out; the version is recorded with each run.
- In CM16 the lead copies the reports by hand. It may shorten or reword them; the check script compares sizes, and the write-up reports it.
- Part 1d: whether xhigh changes Haiku's thinking can only be seen through output tokens.
- **Safety:** every run is on a buildbot copy. No run touches the small private project, network services, package installs or `sudo`. Commands are audited after each run.

## Cost estimate

Part 1d: about $0.05-0.40 per run, $1-3 in all. Part 2: about $3-4 per run (Haiku helpers about $0.38, the lead's briefs and copying, an Opus merge like Part 1c's $2.15), about $15-20. Plus 3 judging batches.

## Files

- `scripts/run_bench.sh`: new arms `KH16`, `KX16` (need `REPORTS=<file>`) and `CM16`; an `effort` setting, medium unless the arm says otherwise.
- Private: `data/private/v17_one_run.sh` (accepts KH16 and KX16, prints output tokens), `data/private/v16_one_run.sh` (accepts CM16, runs the check script), `data/private/scripts/v19_cm16_check.py`; report files unchanged.

```
ec56612fd4658db84df85a0ea1f62f46d477aa32c82e4c9a59960b25b70ef53b  run_bench.sh
e7fbf884ca424dbc995f6863e856fe08e501e2cc9b3decb5e2344469683e6de1  v16_one_run.sh
b59631997392fb8f66b43ff344ab011fdc5d59c51a08f9ecb1976e82476dbbc4  v17_one_run.sh
65f3a4f4b09b4adbf0d5a0b174c6bc7548f43ed867b248469c98c5547ce75e79  v19_cm16_check.py
36c6208c3a27f45897d625f651caf62da9340ae9c571aecedb9a890d4a4b7ab2  C16n1.md
6f75ba5b46b4e550602926727f265a37e7c9df73a5ca318d48ebab8a9cede548  C16n2.md
f39421904fab2ee3a363cf139b04d3d0f04633396a6b508cd23a5f9aa6decbaa  C16n3.md
b43c550fc6e950e7fc392b432aebfef03da5e66152593f56ccc202ed033d899f  C16n4.md
99dff7af36a801a0f4ff3e6ad6e2be900f24dcc940e7daf6d90cb5fc9aa56bcf  C16n5.md
b10f9046dea4c27d5243da10bc894ade4afe05e8882e8c5b03ff225702d99862  SKILL.md
```
