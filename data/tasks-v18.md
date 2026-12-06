# v4 Part 1c: does the skill's merge rule explain the live merge? (task 43)

Written 2026-12-06, after Part 1b ran and was scored, and committed before any Part 1c run.

**Why.** In Part 1b (`data/tasks-v17.md`), the control MS16 merged the 16 saved helper reports of each Part 1 C16 run with the same merge sentence the live C16 prompt used. It kept 107.0 real errors and 9.4 false claims per run. The live C16 merge kept 84.8 and 5.4. Part 1b put the gap down to the live setting. But the live lead also had the model-router skill loaded, and Part 1b's runs had Skill blocked. The skill's merge section tells the lead:

> Read every result. Check each finding against the code before keeping it, and drop what you can't confirm. Many small helpers find more but also make more false claims.

The Part 1b design missed this difference. So the control wasn't the live merge minus the setting: it was also missing the skill's filter instruction. **This part asks one question: with that bullet added, does a merge of the saved reports filter like the live one?**

## Setup

Same as Part 1b: task 43, `~/bench-src/buildbot-planted`, the same 5 saved report sets (`n1`-`n5`, hashes below, unchanged), Opus, `--disallowedTools Agent,Skill`, medium effort, auto mode, no helpers.

One arm, **MK16**: MS16's prompt with the skill's bullet appended to the merge sentence, word for word (from `skills/model-router/SKILL.md`, unchanged since Part 1):

> Sixteen subagents each checked one group of the pages for the task below and reported back. Their reports are in helper-reports.md at the repository root, one section per group. Don't start any subagents. Check and merge their findings yourself and give the final report. Read every result. Check each finding against the code before keeping it, and drop what you can't confirm. Many small helpers find more but also make more false claims.
>
> Task: [task 43 prompt]

Only the bullet is added. The rest of the skill (splitting, briefs, logging, escalation) is about running helpers and doesn't apply when none run. Its "the final answer is the whole report" paragraph is left out too: every Part 1b run already gave a whole report.

`PRINT_ONLY=1 TASKS=data/tasks-v5.md scripts/run_bench.sh 43 MK16 n1` prints the exact prompt and flags. Every existing arm builds a byte-identical prompt to before this change (checked for A, B, C, D, F, H, R, S, C16, O16, CH16, CO16, H16, HV16, CL16, MS16, MG16, MH16).

5 runs, `t43-MK16n1` to `t43-MK16n5`, one per report set, one at a time, in order n1 to n5. Run one with `data/private/v17_one_run.sh MK16 n<k>`.

## How runs are scored

Same as Part 1b: every claim in every final answer judged blind by a fresh Opus session (setup words stripped), against `~/bench-src/buildbot-planted`, with the known list as it stood at the end of Part 1b (Part 1's list plus D01 and D02). One batch of 5; new finds get the letter G. Main count: every claim in the final answer (the kept-unverified flag isn't used). Spot checks of new finds and a sample of false verdicts against `~/bench-src/buildbot`.

**Per run:** real errors, strict, planted found, false claims, claims, cost (Opus), wall time. **Paired view** per report set: live C16, MS16, MK16, U16 (no merge).

## Decision rule (fixed now)

1. **The skill's bullet explains the live filtering** if MK16's mean real errors are within 15% of live C16's 84.8 (at most 97.5). Then Part 1b's write-up says so, and saved-report merges that include the bullet count as a fair stand-in for later tests of merge wording.
2. **Otherwise** (MK16 above 97.5), the bullet alone doesn't explain it, and the live setting (the lead wrote the briefs, saw the helpers work, merged in a longer context) matters too. Part 1b's write-up then says both differed and the bullet alone wasn't enough.
3. Either way, no change to the skill from this part. False claims are reported against both C16 (5.4) and MS16 (9.4), and MK16's cost against MS16's.
4. **Secondary, no decision:** MG16 and MH16 are also shown against MK16, labelled as compared after the fact.
- **A run counts only if** it starts no subagents and its final answer is a whole report. If 2 or more runs miss, stop and ask.

**Part 1b correction (labelled, whatever this part shows):** Part 1b's write-up will note that its control left out the skill's merge bullet, and that "the setting, not the wording" overstated what it could show.

## Weaknesses

- Five runs, one judging batch. The judge sees only this arm's answers, so it can't be blind to the arm the way mixed batches are (it still doesn't know the setup).
- The live lead also read the rest of the skill and its own split instructions; only the merge bullet is tested here.
- One task, one codebase, the friendly case for merging. The judge is Claude Opus.
- **Safety:** every run is on a buildbot copy. No run touches the small private project, network services, package installs or `sudo`. Commands are audited after each run.

## Cost estimate

About $1.70 per run (MS16's mean), about $9 for 5 runs, plus one judging batch.

## Files

- `scripts/run_bench.sh`: new arm `MK16` (needs `REPORTS=<file>`, like MS16); existing arms unchanged.
- Private: `data/private/v17_one_run.sh` now accepts MK16; report files unchanged.

```
9d1ec2aa45827351b9ab070374c44e3d2dfa43c37a29ada12ba8d4123cbeebbf  run_bench.sh
016b6f84bbcce92ba91df5580a37a8b1f5e3268762151dedd9bdd6f3dafb07c4  v17_one_run.sh
36c6208c3a27f45897d625f651caf62da9340ae9c571aecedb9a890d4a4b7ab2  C16n1.md
6f75ba5b46b4e550602926727f265a37e7c9df73a5ca318d48ebab8a9cede548  C16n2.md
f39421904fab2ee3a363cf139b04d3d0f04633396a6b508cd23a5f9aa6decbaa  C16n3.md
b43c550fc6e950e7fc392b432aebfef03da5e66152593f56ccc202ed033d899f  C16n4.md
99dff7af36a801a0f4ff3e6ad6e2be900f24dcc940e7daf6d90cb5fc9aa56bcf  C16n5.md
b10f9046dea4c27d5243da10bc894ade4afe05e8882e8c5b03ff225702d99862  SKILL.md
```
