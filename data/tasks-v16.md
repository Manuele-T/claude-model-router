# Task set v16: a check step, no Opus merge, and lean helpers on the big review (v4 Part 1)

Written and committed before any run (2026-12-02).

v3 Part 2 found that on the 85-page docs check (task 43), 16 Haiku helpers found the most real errors per dollar: 86 for $1.69 (Opus $1.30, Haiku $0.39). Two weak spots: Opus was about three quarters of the bill, mostly checking and merging 16 reports, and the helpers made about 10 false claims per run that Opus didn't catch. Three suggestions from Reddit (2026-12-02) go at those spots:

- **A check step:** a fresh verifier re-checks each helper's claims against the code before Opus merges. Does it cut false claims, and what does it cost in real errors dropped and money?
- **No Opus merge:** one commenter dropped the final Opus step on their own project and lost little. What does the Opus merge actually add here?
- **Lean helpers:** a custom subagent type with only read tools started their helpers at about 15k tokens instead of 75k. Ours started at about 30k. Does a lean helper type cut cost without losing errors?

This file is committed before any run. The decision rules at the end are fixed now.

## Setup

- **Task 43, prompt unchanged** from `data/tasks-v5.md`. Source: `~/bench-src/buildbot-planted` (buildbot at `c5cdcf3` with planted doc errors), cloned fresh per run.
- **The same 16 page groups** as v3 Part 2 (`data/splits-v15.txt`, N = 16), and the same split wording as v3's C16, except where an arm says otherwise.
- Headless, medium effort, `--permission-mode auto`, fresh clone, Claude Code version recorded per run.
- **The skill is the one installed now** (the v3.0+ rules, three modes), not the copy v3 ran. So v3's C16 can't be re-run like-for-like, and this part runs its own baseline. v3's C16 numbers are shown for reference only, labelled.

## Arms

| Arm | What runs | Opus does | Runs |
| --- | --- | --- | --- |
| C16 (tags `n1`-`n5`) | Baseline: v3's C16 wording on the current skill. 16 Haiku helpers, Opus checks and merges | lead, check, merge | 5 |
| CH16 | C16 plus a check step: after the 16 helpers return, 16 fresh **Haiku** verifiers, one per group, each get that group's claims only and mark each one confirmed, false or unsure against the code. Opus keeps confirmed claims, checks unsure ones itself, drops false ones, and merges | lead, unsure claims, merge | 5 |
| CO16 | CH16 with **Opus** verifiers | lead, unsure claims, merge; verifiers are Opus | 5 |
| H16 | No Opus at all: Haiku is the main model (`--model haiku`, Skill blocked, Agent allowed), with the C16 split wording minus the skill line. 16 Haiku helpers, Haiku checks and merges | nothing | 5 |
| CL16 | C16 with a lean helper type: `--agents data/agents-v16.json` defines `lean-reader` (Haiku, tools Read, Grep and Glob only, a short reading-only prompt), and the wording asks for that type for every helper | lead, check, merge | 5 |
| HV16 | No Opus, with a check step: H16 plus the CH16 verifier wording (16 Haiku verifiers). Haiku leads, checks UNSURE claims itself and merges | nothing | 5 |

30 runs. Run names `t43-C16n1`, `t43-CH16r1`, `t43-CO16r1`, `t43-H16r1`, `t43-CL16r1`, `t43-HV16r1` and so on.

**Verifier wording** (CH16, CO16 and HV16, a new line after the group list, before `Task:`):

> When all 16 have reported, and as the only exception to "no other subagents", start 16 verifier subagents (model: Haiku [or Opus]), one per group. Give each verifier only that group's reported claims, not the helper's reasoning. For each claim it re-checks the doc line and the code, and marks it CONFIRMED, FALSE or UNSURE with the code location it checked. Keep CONFIRMED claims, check UNSURE ones yourself, drop FALSE ones. Then merge and give the final report.

CO16 adds: `This overrides "use haiku" for the verifiers only.` (the skill's `use haiku` would otherwise put every subagent on Haiku).

**Lean wording** (CL16, a new line after the group list): `Start every one of these subagents with the lean-reader subagent type (subagent_type: "lean-reader") and model: "haiku".`

**H16 and HV16** have no skill line, so the prompt starts with `Split this task by page:`, and they add a line after the group list: `Pass model: "haiku" on every subagent call.` (the skill says this in the other arms; without it, a guard hook in my global setup rejects the call and suggests Sonnet). Everything else is word for word as in C16. `PRINT_ONLY=1 scripts/run_bench.sh 43 <ARM> r1` prints any arm's exact prompt and flags without running anything; the existing arms build byte-identical prompts to before this change (checked for A, B, C, D, F, H, R, S, C1, C4, C8, C16, O16).

**Reference from v3** (old skill, Claude Code 2.1.325, run C16r1): each Haiku helper started at about 30,500 tokens (30,339 to 30,634), used Bash and Read, and one of 16 had a request over 100k.

**No-merge reference (no runs):** the 16 helper reports from each C16 run, joined as they are with exact duplicates removed, are scored like a final answer (`U16`). This shows what the Opus merge added and what it dropped, with no extra runs.

### Not in this part

- **Fable verifiers.** Fable's list price is 2.5x Opus's. Only if CO16 clearly beats CH16, as a follow-up with its own committed design.
- **Effort levels** (B2) and more than 16 helpers (A7).

## Order: spread across days

- Rounds of 6 runs, one per arm, rotated by one place each round (round 1: C16, CH16, CO16, H16, CL16, HV16; round 2: CH16, CO16, H16, CL16, HV16, C16; and so on). Tags `r1`-`r5` (`n1`-`n5` for C16).
- At most 2 rounds per calendar day, so at least 3 days.
- One run at a time, in the background, short report after each.

## Before the first run

1. A dry check of `--agents` with `tools` and `model` fields: one cheap headless run in a throwaway folder (two tiny files, Opus lead, Skill blocked) that spawns one `lean-reader`, asks it to check one file against the other, and to try Bash. It passes if the helper's transcript shows Haiku, the `lean-reader` type, and only Read, Grep or Glob calls (Bash unavailable). If it fails, CL16 is dropped or redesigned before commit, not after.
2. `data/private/v16_one_run.sh` refuses to start if an API key or `CLAUDE_CODE_SUBAGENT_MODEL` is set, or if the run's clone, transcripts or result file already exist. Skill symlink in place, `SKILL.md` hash below.

**Dry check result (2026-12-02):** passed on the second try. First try: the lead called `lean-reader` without a `model`, my global guard hook rejected it, and the lead retried with Sonnet, which overrode the agent file's `model`. So the `model` on the Agent call wins, and CL16, H16 and HV16 now name Haiku in their wording. Second try: one `lean-reader` on Haiku, type `lean-reader`, only Read calls, no Bash (it said so), starting context 7,361 tokens (a tiny brief, so not comparable with task 43). Cost $0.11 and $0.36 (result JSON; the checker's $0.25 for the first misses something, not investigated).

## Compliance

- **A run counts in its arm only if** it used exactly 16 helpers (C16, CL16, H16) or 16 helpers plus 16 verifiers (CH16, CO16, HV16), each on the named model, and CL16's helpers used the `lean-reader` type. Others are scored and reported, but kept out of the means.
- If 2 or more of the first 5 runs of any arm miss, stop and ask.
- The current skill's own split rule gives 15 helpers for this material (lines ÷ 400). The wording says 16; a run that follows the skill instead is a miss, reported as such.

## How runs are scored

Same method as v3 Parts 2-3 (blind batches, fresh judge sessions, shuffled, setup words stripped, the list of real errors grows with new finds, spot checks against `~/bench-src/buildbot`).

**Per run:**

- Real errors found, strict count (no borderline items), planted errors found (of 20), false claims.
- Cost, **split per model** (checker lines `haiku`, `haiku>100k`, `opus`), and for CO16 the verifiers' Opus cost separately from the lead's.
- Real errors per dollar, wall time from transcript timestamps.
- **Per helper (promised on Reddit):** starting context (input plus cache tokens of its first request), total tokens, cost, and whether any request passed 100k. From `verify_models.py --csv`.
- **Check step only:** claims the verifiers marked FALSE that the judge found real (real errors the check threw away), and FALSE marks the judge agreed with.

**Per arm:** means, plus **the cheapest and the most expensive run** next to every mean cost (from now on, in every cost report).

## Decision rules (fixed now)

Five runs per arm can't see small differences: C16's real errors ranged 77-94 in v3. So the thresholds are wide on purpose.

1. **The check step goes into mode 2** if, against C16 (means): false claims at least halve, real errors stay within 10%, and cost rises at most 30%. If CH16 and CO16 both pass, take the cheaper.
2. **No Opus merge:** H16 or HV16 becomes a cheap option for big reviews if its real errors are within 10% of C16's and its false claims are at most 1.5 times C16's. If both pass, take the one with fewer false claims; if those are within 10% of each other, the cheaper. A skill can't switch the session to Haiku, so it would ship as a mode 3 style handoff (manual, or an API run), with its own design and no Opus review at the end.
3. **Lean helpers ship** (as an agent file users install, plus one line in the skill) if CL16's mean helper starting context drops by at least 30% against C16's, real errors stay within 10%, and false claims rise less than 25%.
4. Anything else: reported as measured, no change to the skill.

## Weaknesses

- One task, one codebase, the friendly case for merging (pages barely overlap). Says nothing about coupled code (that's A5).
- The verifier and lean-helper wording are mine.
- The judge is Claude Opus, judging setups where Opus checks claims. A hand-checked sample (A2) runs alongside, with no extra runs.
- The current skill and Claude Code version differ from v3's, so only this part's own C16 is the baseline.
- **Safety:** every run is on a buildbot copy. No run touches the small private project, network services, package installs or `sudo`. Commands are audited after each round.

## Cost estimate

Per run, guesses: C16 $1.70, CH16 $2.20, CO16 $5-6, H16 $0.50, CL16 $1.50, HV16 $0.80. About $12-13 per round, $60-65 in total. At about $20 per 5-hour usage window (O16 hit the limit after about $21 in v3), that's 3 windows, and at most 2 rounds a day makes it at least 3 days. Judging 30 answers plus 5 U16 references is about 7 batches.

## Files

- `data/splits-v15.txt`: the page groups (unchanged).
- `data/agents-v16.json`: the `lean-reader` definition.
- `scripts/run_bench.sh`: new arms `CH16`, `CO16`, `H16`, `HV16`, `CL16` and a `PRINT_ONLY` dry check; existing arms unchanged.
- Private: `data/private/v16_one_run.sh` (one run plus the short report) and `data/private/scripts/v16_helpers.py` (per-helper starting context, tokens, tools and agent type).

```
7e760df16732ae6b6aaf14485a868952287e5129ebc1d9c644fa0c7eafffafda  agents-v16.json
f17f07a7d2c2830bd5b3f48bc7bbcbb2ad147e312c38fdd1c3365fc1da44eb65  run_bench.sh
d78f20c02acf4cf76a30ab374eb5decdeae2737336a1ff38180191a8f412f20f  v16_one_run.sh
09b06a0b5f56cf1e61429701d8f90f69ad3c8115437faee907bfa1ca47b6dfac  v16_helpers.py
b10f9046dea4c27d5243da10bc894ade4afe05e8882e8c5b03ff225702d99862  SKILL.md
```
