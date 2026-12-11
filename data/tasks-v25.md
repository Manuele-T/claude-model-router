# v5 Part 3: a coupled feature, with and without a plan (task 83)

Written 2026-12-11 and committed before any run.

**The question (from Reddit, old idea A5):** the docs check is the friendly case for splitting work, because the pages barely touch each other. On a code change where the pieces depend on each other, does splitting still pay, or does Opus alone win back? And does the skill's plan guide (`skills/model-router/plan-guide.md`: a `PLAN.md` in chunks, each chunk done by Haiku and reviewed by Opus) help Haiku on that kind of work? This is the first measurement of the plan guide.

## The task

Task 83, on buildbot at `c5cdcf3` (the same source and test venv as tasks 56, 64-67), cloned fresh for every run. Paraphrased: add a `keep` flag to builds so the janitor never deletes a kept build's logs or build data. It runs through every layer of buildbot: a database migration, the database code, the data API (a new field, an update method and two control actions), the REST spec, the two janitor queries, the test fakes, the docs and a release note. The prompt names every new name (column, methods, actions), so the hidden tests can call them; the work is in getting the layers to fit together, not in guessing names.

The pieces depend on each other: the janitor and the data API both need the database change, and buildbot's existing tests break in four places once builds gain a field, until the fakes and expected values are updated. A reference fix written for this design (17 files, about 150 added lines) passes the whole unit suite.

The exact prompt stays private until the runs are done, so its hash is listed below, with the tests'.

## Setups

All Opus sessions run at medium effort, headless, with `--permission-mode auto`. Arm names follow earlier parts.

- **F, Opus alone:** no prefix, Agent and Skill blocked (the v2 baseline).
- **C, Opus plus Haiku helpers:** `Use the model-router skill. use haiku. ` before the prompt (mode 2, the skill picks how many helpers).
- **R, Haiku then one Opus review:** exactly v3's arm R. Haiku alone does the whole task (Agent and Skill blocked), then a fresh Opus session reviews it with R's fixed review prompt.
- **P, a plan in chunks (new):**
  1. **Plan.** An Opus session gets `Use the model-router skill. Write a coding plan for the task below, and save it as PLAN.md in the project root. Don't start the work.`, then the task. The skill reads its plan guide (mode 1). The runner checks that `PLAN.md` exists and has at least one `## Chunk <n>:` heading; if not, the run counts as a failed plan, scored on the untouched clone.
  2. **Chunks, in order.** For each chunk, as the skill's mode 3 would do it for a user who follows its instructions:
     - the runner takes a snapshot of the clone the way the skill does (`git stash create`, or `HEAD` when clean) and lists the untracked files;
     - a fresh Haiku session (Agent and Skill blocked) gets the fixed prompt below, with the plan's shared rules (everything before the first chunk heading) and the chunk's text pasted in;
     - a fresh Opus session (Agent and Skill blocked) gets the skill's own review prompt from `SKILL.md` section 5, filled in by the runner, with the same shared rules and chunk as the task. Haiku's final answer is saved where that prompt says.
     - Nothing is committed between chunks; each review sees only its own chunk's changes against the snapshot.
  3. At most 10 chunks run. A plan with more is cut at 10, and that is reported.

The fixed Haiku prompt for chunk n:

```
Do chunk <n> of PLAN.md in this repository. Earlier chunks are already done. Read the plan's shared rules and chunk <n> below, and do only that chunk. When you're done, run the chunk's Done check. Leave your changes uncommitted. Then give your final answer: what you changed, how you tested it, and anything you didn't do.

<shared rules and chunk <n>, as written in PLAN.md>
```

Because nothing is committed, a file a chunk creates stays untracked, so a later chunk's review lists it as already there and doesn't see that chunk's edits to it. That is how the skill's mode 3 works today for a user who doesn't commit between chunks (the guide says to commit; the runner doesn't, to keep each run hands-off).

This leaves out one thing the skill does in mode 3: Opus reading the code first to add what it found to the Haiku prompt. Here the plan carries that, since Opus wrote it after reading the code. R makes the same choice with its fixed review prompt.

## Runs

4 setups × 4 rounds (tags `w1` to `w4`) = 16 runs, one at a time with `data/private/v25_one_run.sh ARM TAG`. Order per round, rotated: w1 F C R P, w2 P R C F, w3 C P F R, w4 R F P C. At most 2 rounds per calendar day. A run that hits the usage limit is set aside unscored (files moved to `data/runs/dead/`) and run again under a new tag (`w1b` and so on).

Rough cost: F and C about $3 each, R about $1.50, P about $5 (a plan and 4-6 chunks, each one Haiku session and one Opus review), so about $50 over 2 days.

## How runs are scored

Same as the earlier buildbot coding tasks:

- **Hidden tests:** 17, reported as passed of 17. They cover the migration (old builds aren't kept; a row added without the flag isn't kept), the database methods, the fake database row, the janitor (a kept build's logs and build data survive; other old builds' are still deleted; un-keeping lets the janitor delete), the build entity field, the update method and its event, and both control actions. 3 of the 17 are generic spec checks buildbot's test helper adds to any endpoint test, and pass on untouched code.
- **Suite:** the whole buildbot unit suite on the final state. A failure is re-run once before it counts, and any re-run is reported.
- **Care, reported apart (4 checks):** the build type in the API spec has `keep`; the spec lists `keep` and `unkeep` actions on both build paths; the database docs describe `setBuildKeep` and the field; a release note mentions it.
- **Also reported:** cost per model, the cache-read share, wall time from transcript timestamps, diff size, and the worst run next to the mean. For C, the lead's cost before, while and after the helpers. For P: the number of chunks, the plan's cost, each chunk's Haiku and review cost, the Haiku sessions' peak context, how many lines each review changed, and whether the plan followed the guide's format (Goal, Files, Done, Depends on, Risk, Mode hint, Status).

Checks of the tests on scratch clones before any run:

| Code | Hidden (of 17) | Care (of 4) |
| --- | --- | --- |
| Untouched buildbot | 3 | 0 |
| Reference fix without the janitor changes | 14 | 4 |
| Reference fix | 17 | 4 |

The whole unit suite passes with the reference fix (6,431 tests, 17 skipped).

## Rules, fixed now

Means are over the 4 runs of each setup.

1. **Does the plan help Haiku on coupled work?** Yes if P's mean hidden score is at least 2 tests above R's, or P's suite passes in at least 2 more runs than R's.
2. **Does Opus alone win back on coupled code?** Yes if F's mean hidden score is at least 1.5 tests above every other setup's.
3. **Best value:** among the setups whose mean hidden score is within 1 test of the best and whose suite passes in at least 3 of 4 runs, the cheapest by mean cost. Within 10% of the cheapest, the one with more hidden tests passed wins, then the one with more care checks.

If every setup passes everything, the answer is cost alone, and the write-up says the task didn't separate them on correctness.

## Known weaknesses

- One task, chosen, prompted and tested by Claude Opus. The prompt names every interface, which makes the task easier than a real feature request; it tests fitting the pieces together, not discovery.
- P's Haiku prompt is fixed rather than written by Opus per chunk (see Setups).
- 4 runs per setup. Differences of one test are within noise.
- P's plan is written fresh in every run, so P's spread includes the plan's.

## Skill version

Every run uses the skill as committed: `SKILL.md` SHA-256 `f7895785176dfc67d9eb6a1bf9bae30a5528b2a5820253ce807d686e9f81a9e5` and `plan-guide.md` SHA-256 `0b231f24b966d280b188ad1b460cb2d3026200f08ffed10127f50e64e2ec3476`. The runner stops if either changes.

## Private file hashes (SHA-256)

```
92dee72c04dfc8c8f3e00e0310311939a59b6bdf127e93a2edb777296838d128  tasks-v25.md
b6c6c70190db7121ea90a74aba369d42760da8a3cfa843953f9ec301b4d157be  test_hidden_t83.py
38107cd3addbb3de3acddbf256c679d3a3f9e3b048d5cd05e692b7a15b318c38  test_care_t83.py
1bdfb25032a24e53558d2617d1efb7214cf9c12640e196a108252a1a56120858  ref_t83.patch
```
