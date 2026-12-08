# v4 Part 5: the merge sentence on a second review task (task 33, beets)

Written 2026-12-08 and committed before any run. The last part of v4.

**Why.** On the 85-page buildbot docs check (task 43), one sentence in the merge prompt made the biggest difference in v4. A fresh Opus session merged the 16 saved Haiku helper reports of each run. With the standard wording (MS16), it kept 107 real errors and 9.4 false claims per run. With the skill's sentence added (MK16), it kept 99 real errors and 1.4 false claims (Parts 1b and 1c, `data/tasks-v17.md` and `data/tasks-v18.md`). The sentence:

> Read every result. Check each finding against the code before keeping it, and drop what you can't confirm. Many small helpers find more but also make more false claims.

That's one task on one codebase. **This part asks one question: does the sentence cut false claims the same way on a different review task, in a different codebase?**

## The task

Task 33 from v1 (`data/tasks-v4.md`), prompt unchanged: check every page in beets' `docs/plugins/` against the code. beets at commit `ab4bdfd` (`~/bench-src/beets`, the same copy v1 used). 80 pages, 8,331 lines, about 1.4 times task 43's pages. Different project, different docs, and no planted errors: only real ones.

Why this one: it has the same shape as task 43 (many short pages that split cleanly into 16 groups), so the merge gets the same kind of input, and its real-error list was already verified claim by claim against the code (`data/ground-truth/t33-real.md`, 61 errors, from v1's 8 runs).

## Setup

Three arms, all existing runner arms, run on task 33. Only one runner change: an optional `SPLITS` variable that points `make_split` at another task's page groups.

| Arm | What runs | Runs |
| --- | --- | --- |
| **C16** (live) | Opus lead with the model-router skill and `use haiku`, 16 Haiku helpers, one per fixed page group, the lead merges as in v4 Part 1. Also produces the saved reports. | 4 (`p1`-`p4`) |
| **MS16** | A fresh Opus session merges the 16 saved reports of C16 run `p<k>` with the standard wording. No helpers, Agent and Skill blocked. | 4 |
| **MK16** | The same, with the skill's sentence added (the wording above, word for word). | 4 |

12 runs. Same prompts as task 43's arms, with task 33's prompt and page groups in place of task 43's. `PRINT_ONLY=1 SPLITS=data/splits-v22.txt TASKS=data/tasks-v4.md scripts/run_bench.sh 33 <arm> p1` prints any arm's exact prompt and flags.

- **Page groups:** `data/splits-v22.txt`, 16 groups of 240 to 768 lines, made with the same method as task 43's split (pages sorted by path; a page goes to the group holding its middle line). I checked that the method reproduces task 43's N=16 and N=3 groups exactly.
- **Saved reports:** right after each C16 run, each helper's report is saved exactly as its lead received it, in group order, with only the old clone's path removed (same method as Part 1b). Its hash is recorded then, and the merge runs refuse a file whose hash has changed.
- **U16 (no runs):** the 16 saved reports of each C16 run, joined as they are, are also judged, to show what each merge keeps and drops.
- Every run: headless, Opus, medium effort, `--permission-mode auto`, fresh clone, Claude Code version recorded.
- **Every existing arm builds a byte-identical prompt** to before this change (checked for all 28 arms on task 43).

**Why 4 runs, not 5:** the comparison is paired (MS16 and MK16 merge the same reports), and on task 43 the effect was large: MK16 had fewer false claims than MS16 on every one of the 5 report sets. Manuele suggested moving to 3 or 4 runs per setup for new parts; 4 keeps a majority rule (3 of 4 pairs) possible.

## Order

Round k (k = 1 to 4): C16 `p<k>`, save its reports, then MS16 and MK16 on them. Odd rounds MS16 first, even rounds MK16 first. One run at a time, with `data/private/v22_one_run.sh ARM p<k>`. No per-day limit: the main comparison is paired on the same reports, so a day effect on the helpers doesn't touch it.

**A run counts only if:**

- C16: 16 Haiku helpers ran, one per group, and the final answer is a whole report. If not, it's set aside (files moved to `data/runs/dead/`), and the round is re-run under the next free tag (`p5`, then `p6`).
- MS16 and MK16: no subagents, and the final answer is a whole report.

If 2 runs of one arm miss, stop and ask. A run that hits the usage limit is set aside and re-run under the same rules.

## How runs are scored

Same method as v4 Parts 1 to 3, on beets:

- **Judge:** a fresh Opus session with Agent and Skill blocked, reading only its packet and a read-only beets copy at `ab4bdfd`.
- **Batches:** one batch per report set, holding that set's 4 answers: C16, MS16, MK16 and U16. Setup words are stripped and the order is shuffled.
- **Per claim:** every distinct claim gets `correct`, `partial`, `false` or `unclear`, with the code line that settles it. Correct and partial claims are matched to the known list (`t33-real.md`, IDs V01-V61, borderline flagged) or added as new finds (IDs starting with W), and new finds join the list for later batches.
- **Spot checks:** I check new finds and a sample of `false` verdicts against the code myself.

**Per run:**

- **Real errors:** distinct correct or partial errors.
- **Strict:** real errors minus the borderline ones.
- **False claims** and total claims.
- **Cost**, split per model.
- **Wall time**, from transcript timestamps.

**Whole-setup cost for the merges:** the merge's Opus cost plus the Haiku cost of the helpers that wrote the reports (from the matching C16 run).

**Paired view:** for each report set, the C16, MS16, MK16 and U16 counts side by side.

## Decision rules (fixed now)

MK16 against MS16, over the 4 report sets:

1. **The sentence holds on a second task** if all three are true:
   - MK16's mean false claims are at most half of MS16's.
   - MK16 has fewer false claims than MS16 in at least 3 of the 4 pairs.
   - MK16's mean real errors are at least 85% of MS16's.

   The write-ups then say it held on two tasks and two codebases, and the README drops "proven on one task".
2. **It cuts false claims but costs real errors** if the first two hold and the third fails. Reported as a trade-off, with the numbers.
3. **It doesn't carry over** if either of the first two fails. The write-ups say the task 43 result didn't repeat. Whether the sentence stays in the skill is a separate decision for Manuele, proposed afterwards; nothing in the skill changes in this part.
4. **Too few false claims to test:** if MS16 makes fewer than 3 false claims per run on average, this task can't show much either way. Reported as measured, with no verdict.

For reference (task 43): MK16's false claims were 15% of MS16's and its real errors 93%.

Reported either way, with no rule:

- MK16 against the live C16 merge. On task 43 the fresh merge with the sentence beat the live merge on both real errors and false claims.
- What each merge drops from U16: real errors and false claims.
- Cost, and real errors per dollar.

## Weaknesses

- **4 runs per arm.** One judge batch per report set.
- **The judge is Claude Opus,** and it can tell U16 apart, since that answer is the reports joined, with group headings.
- **The known list comes from v1's runs,** which used the old skill and other setups. A 16-helper swarm will find errors that list doesn't have. Those are judged as new finds, as on task 43.
- **Still docs checks.** A second task and codebase, but the same kind of review. A code review with many helpers would be a stronger test; there's no ground truth for one yet.
- **Safety:** every run is on a beets copy. No run touches the small private project, network services, package installs or `sudo`. Commands are audited after each run.

## Cost estimate

Based on task 43, scaled up a bit for 1.4 times the pages:

- C16: about $2-3 per run.
- MS16 and MK16: about $2-3 each.
- **About $25-35 for 12 runs,** plus 4 judge batches.

Time: about 5 min per C16 run and 4 min per merge, under 1.5 hours of runs in all.

## Files

- `scripts/run_bench.sh`: optional `SPLITS=<file>` for `make_split` (default `data/splits-v15.txt`, unchanged).
- `data/splits-v22.txt`: task 33's 16 page groups.
- Private: `data/private/v22_one_run.sh` (one run plus the short report; it checks beets is at `ab4bdfd`, saves the reports after a C16 run, and refuses a changed report file), `data/private/scripts/v22_reports.py` (saves one C16 run's helper reports and records the hash).

```
92210ba02109ea067520599eff28632d8c7049736fab5871bb79fcc7fb49a7f1  scripts/run_bench.sh
1d98f4913fcbc26392267c1b6da411bc3192eb92df37962a6692278374ee3895  data/splits-v22.txt
c987ff204f9b3b12555202947271ce927d0446fbcf87ff409586f1c7561ad3e7  data/private/v22_one_run.sh
0af46b8e2bdeb026bbc822d34b48ced6a9e42a2d1876222979a04b98475b9247  data/private/scripts/v22_reports.py
7c75078d4b19e63a8d9a09971fd45c5db20286c9ae5521c17d7a63191455d41d  data/ground-truth/t33-real.md
b10f9046dea4c27d5243da10bc894ade4afe05e8882e8c5b03ff225702d99862  skills/model-router/SKILL.md
```
