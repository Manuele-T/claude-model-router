# v4 Part 3: a small Opus team instead of a Haiku swarm (task 43)

Written 2026-12-07, after Part 2 was scored, and committed before any run.

**The question (from a Reddit comment):** Haiku swarms lose on cleanup and review. Wouldn't one Opus lead with 2-3 Opus helpers at lower effort do better? So far the best live setup on this review is the Part 1 baseline: an Opus lead with 16 Haiku helpers.

## The setup

**OL3:** the same task, source and wording as the Part 1 baseline (C16), with three changes:

- `use opus` instead of `use haiku`.
- 3 page groups instead of 16. They're cut by the same method as the existing splits (85 pages sorted by path, contiguous groups of about equal line count; a page goes to the group holding its middle line). The method reproduces the existing 4, 8 and 16 groups exactly. Groups: 24, 31 and 30 pages; 1,995, 1,981 and 2,011 lines. They're in `data/splits-v15.txt` as N=3.
- One added sentence: `Start each of the 3 subagents at low effort: pass effort "low" on every Agent call.`

The lead stays at medium effort, like every run so far. The full prompt is what `PRINT_ONLY=1 TASKS=data/tasks-v5.md scripts/run_bench.sh 43 OL3` prints.

**Pre-check (2026-12-07, Claude Code 2.1.331):** the Agent tool takes an `effort` parameter. In a one-subagent probe the lead ran at medium and the subagent's transcript shows `perTurnEffort: low`.

## Runs

5 runs, tags `r1` to `r5`, one at a time: `data/private/v16_one_run.sh OL3 r<k>`. No per-day limit; Manuele's call after Part 2, since a normal user may run the same task several times a day. The version is recorded with each run.

**A run counts** only if it has exactly 3 subagents, all on Opus, and every helper turn is at low effort (`data/private/scripts/v20_effort_check.py`). A run that doesn't, or that hits the usage limit, is set aside unscored (files moved to `data/runs/dead/`) and run again.

## Judging

Same as Parts 1-2. Every claim in every final answer is judged blind by a fresh Opus session (setup words stripped, answers shuffled), against `~/bench-src/buildbot-planted`. The known list is the one at the end of Part 2. One batch of 5 once all runs are done, with new finds as H IDs. Spot checks of new finds and a sample of verdicts against `~/bench-src/buildbot`. Main count: every claim in the final answer.

**Per run:** real errors, strict (excluding borderline), planted found, false claims, claims, cost split per model (lead and helpers), output tokens, wall time.

## Decision rules (fixed before any run)

Against Part 1's live baseline C16 (84.8 real errors, 5.4 false claims, $1.88 whole cost):

1. **OL3 is a better default for big reviews** if its real errors are at least C16's (84.8 or more), its false claims at most C16's (5.4 or fewer) and its whole cost at most twice C16's ($3.76 or less). A skill change is then proposed separately, with Manuele's yes.
2. **If real errors and false claims pass but the cost doesn't,** it's reported as a quality option at its price, with no change to the skill.
3. **The Reddit claim about cleanup** is checked on false claims alone: OL3 makes fewer false claims than C16 if its mean is at most 4.3 (C16's 5.4 minus a fifth). Reported either way.
4. Anything else: reported as measured, no change.

The fresh Opus merge on saved reports (Part 1c: 99.4 real, 1.4 false, $2.53) and v3's 16 Opus helpers (89 real, 3.8 false, $8.12; older known list and Claude Code version) are shown for reference only. No rule uses them.

## Limits

- One task, 5 runs.
- With about 28 pages each, helpers read far more than C16's (about 5 pages each). They may run long or compact their context. v3 showed that a single Haiku helper with all 85 pages found far less, but Opus at low effort hasn't been tested that way.
- Only low effort is tested. A medium-effort control with the same 3 groups is left out to save cost; it's worth adding only if OL3 lands close to a rule line.
- C16 ran 2-4 December on the same Claude Code version (2.1.331). Day effects can't be ruled out.
- **Safety:** every run is on a buildbot copy. No run touches the small private project, network services, package installs or `sudo`. Commands are audited after each run.

## Cost

Unknown in advance. v3's 16 Opus helpers at medium cost about $7 per run for the helpers. Three helpers at low effort should cost less, but each reads about 28 pages. Estimate: $2-6 per run, $10-30 in all, plus one judging batch.

## Files

- `scripts/run_bench.sh`: arm OL3 (sha256 starts `0d8ac346e77d3f58`). All existing arms print byte-identical prompts (checked with `PRINT_ONLY`).
- `data/splits-v15.txt`: N=3 rows and one header line added (`51e2372a71f09298`); N=1, 4, 8 and 16 unchanged.
- Private: `data/private/v16_one_run.sh` accepts OL3 (`6c16a07475a04433`); `data/private/scripts/v20_effort_check.py` (`6b5a46d441edf8c7`).
