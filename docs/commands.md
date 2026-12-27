# Running the benchmarks: full details

Moved here from `CLAUDE.md` on 2026-12-27, word for word. Only the headings and paragraph breaks are new. Read the section for the test you're about to run, score or change. You don't need this file for anything else.

For the 5.6 tests after `tasks-v31.md`, see that test's own design file in `data/`.

## The basic command

Benchmark (Phase 3): `scripts/run_bench.sh <NN> <A|B|C|D|E|F|H>` clones `SRC` (default `~/bench-src/small`, a symlink to the private ~10k-line project; committed files only, origin removed) into `~/bench/t<NN>-<arm>`, runs the prompt from row `<NN>` of `data/tasks.md` headless on Opus, and writes `data/runs/t<NN>-<arm>.json`.

## Setups (arms)

Arms (README names in brackets): A ("Opus only, forced") prefixes `no routing.` and passes `--disallowedTools Agent`, so a delegation rule in the global CLAUDE.md can't make its runs spawn subagents (the block was added on 2026-10-27; sets 1-3 and t32 A r1/r2 ran without it); B ("Skill-routed") prefixes `Use the model-router skill.`; C ("Forced Haiku") prefixes `Use the model-router skill. use haiku.` (every subagent forced onto Haiku);

D ("Opus only, spontaneous") adds no prefix and passes `--disallowedTools Skill`, so Opus may spawn subagents but the installed router skill (whose description told Opus to load it before any Agent call until 2026-12-08) can't load itself and turn the run into B. Check D runs for zero `Skill` calls and zero routing-log lines.

E (D plus the `no routing.` prefix) was a one-off test of the forced vs spontaneous gap on task 32.

F (no prefix, `--disallowedTools Agent,Skill`) started as the same kind of test and is the **v2 baseline** ("Opus only, blocked"): v2 reports every percentage against F, and runs F, D, B, C (A only to measure the wording effect). G is F plus `--append-system-prompt` with one instruction Claude Code's own system prompt dropped between 2026-11-06 and 2026-11-12 (task 57 only, `data/tasks-v14.md` Part 1d).

H ("Haiku alone") is F with `--model haiku`: no Opus anywhere (`data/tasks-v9.md`). S ("Sonnet alone") is F with `--model sonnet`, on the same six tasks as H (`data/tasks-v10.md`); its docs-check scoring is in `data/ground-truth/t43-S-scored.md`.

## Judgement tasks and task set v12 (61-67, 71-79)

Judgement tasks 61-67 (`data/tasks-v11.md`) run on F, C, H, S with `TASKS=data/private/tasks-v11.md` (64-67 also need `VENV=~/bench-src/buildbot-venv SRC=~/bench-src/buildbot`); hidden tests are `test_hidden_tNN.py` and care tests `test_care_tNN.py`, reported separately. Task set v12 (71-79, `data/tasks-v12.md`) uses the same four setups; run and score one run with `data/private/v12_one_run.sh TASK ARM TAG`, after building the planted copies once by hand with `data/private/make_v12_sources.sh`.

## v3 (`data/tasks-v13.md` to `tasks-v15.md`)

R ("Haiku then Opus review", v3 Part 1, `data/tasks-v13.md`) runs H, saves its changes as `data/runs/<run>-step1.patch`, then runs a fresh Opus session (Agent and Skill blocked) in the same clone with a fixed review prompt, writing `data/runs/<run>-review.json`; run and score one with `data/private/v13_one_run.sh TASK TAG` (tasks 56, 57, 65, 78), which also scores step 1 alone in `~/bench/t<NN>-R<tag>-s1`.

Part 1b (`data/tasks-v14.md`) re-runs arm C, unchanged, on the same four tasks with tags `r3` to `r7`: run and score one with `data/private/v14_one_run.sh TASK TAG`.

v3 Parts 2-3 (`data/tasks-v15.md`) run task 43 with arms `C<N>` and `O<N>` (the skill with `use haiku` or `use opus` plus a fixed split of the pages into N groups from `data/splits-v15.txt`, one subagent per group) and R; run one with `data/private/v15_one_run.sh ARM TAG` (tags `r1` to `r5`, rounds rotated, at most 2 rounds per day); all runs are scored blind and written up in `docs/v3-results.md` (arm O16 = 16 Opus helpers, Part 3).

## v4 (`data/tasks-v16.md` to `tasks-v22.md`)

v4 Part 1 (`data/tasks-v16.md`) runs task 43 with arms C16 (tags `n1`-`n5`), CH16, CO16, H16, HV16 and CL16 (check step, Haiku-only lead, lean helpers via `data/agents-v16.json`); run one with `data/private/v16_one_run.sh ARM TAG`.

v4 Part 1b (`data/tasks-v17.md`) merges the saved helper reports of those C16 runs with no helpers: arms MS16, MG16 (Opus, standard or gentle merge wording) and MH16 (Haiku, gentle), tags `n1`-`n5`, run one with `data/private/v17_one_run.sh ARM TAG`.

v4 Part 1c (`data/tasks-v18.md`) adds arm MK16 (MS16 plus the skill's merge-and-check bullet), same runner.

v4 Part 1d and Part 2 (`data/tasks-v19.md`): KH16 and KX16 (MK16 on Haiku at medium and xhigh effort, same runner) and CM16 (C16 live, but the lead saves the 16 reports and one fresh Opus subagent merges them with MK16's prompt; `data/private/v16_one_run.sh CM16 r<k>`, at most 2 per day). `run_bench.sh` takes the effort from the arm (medium unless KX16).

v4 Part 3 (`data/tasks-v20.md`): arm OL3, an Opus lead with 3 Opus helpers at low effort (`use opus`, the N=3 groups in `data/splits-v15.txt`, one added sentence asking for `effort "low"` on every Agent call); run one with `data/private/v16_one_run.sh OL3 r<k>`, which also checks each transcript's `perTurnEffort`.

v4 Part 4 (`data/tasks-v21.md`): arm RL is R with 2 Haiku review rounds (R's review prompt, the previous answer) before R's Opus review; R is re-run on the same days as the control. Run one with `data/private/v21_one_run.sh TASK R|RL n<k>` (tasks 56, 57, 65, 78), which scores step 1, RL's state before the Opus review and the final state, and counts the lines the Opus review changed.

v4 Part 5 (`data/tasks-v22.md`): the merge sentence on task 33 (beets plugin docs, `SRC=~/bench-src/beets TASKS=data/tasks-v4.md`): arms C16 (live, with `SPLITS=data/splits-v22.txt`, the 16 beets page groups), MS16 and MK16 on its saved reports, tags `p1`-`p4`; run one with `data/private/v22_one_run.sh ARM p<k>`, which saves a C16 run's reports to `data/private/v22-reports/` and sets SRC, TASKS, SPLITS and REPORTS itself.

## v5 (`data/tasks-v23.md` to `tasks-v26.md`)

v5 Part 1 (`data/tasks-v23.md`): the 1/4/8/16 split sweep on task 33 (beets), arms C1, C4, C8 and C16 with `SPLITS=data/splits-v23.txt`, tags `u1`-`u4` (the two `s1` runs are a pilot on the pre-fix skill, labelled in the design), rounds rotated, at most 2 rounds per day; run one with `data/private/v23_one_run.sh ARM u<k>`.

v5 Part 2 (`data/tasks-v24.md`): C6 against C16 on two docs sets of about the same size, task 81 (beets, the first quarter of the plugin pages, `SRC=~/bench-src/beets`, `SPLITS=data/splits-v24-beets.txt`) and task 82 (mypy's error-code pages, `SRC=~/bench-src/mypy-planted`, a one-commit copy of `~/bench-src/mypy` at `45a4fff` with 20 private doc plants built by `data/private/make_v24_mypy_source.sh`; answer key `data/ground-truth/mypy-plants.md`), tags `v1`-`v4`, rounds rotated, at most 2 per day; run one with `data/private/v24_one_run.sh TASK ARM v<k>`, which sets SRC, TASKS and SPLITS itself.

v5 Part 3 (`data/tasks-v25.md`): task 83, a coupled feature on buildbot (`SRC=~/bench-src/buildbot`, private prompt `data/private/tasks-v25.md`, hidden and care tests `test_hidden_t83.py` and `test_care_t83.py`), arms F, C, R and P (new: the skill writes `PLAN.md` with its plan guide, then each chunk runs as a fresh Haiku session plus a fresh Opus review with the skill's own review prompt, against a `git stash create` snapshot, nothing committed; files `data/runs/t83-P<tag>-plan/` and `-c<n>-haiku.json`, `-c<n>-review.json`), tags `w1`-`w4`, rounds rotated, at most 2 per day; run and score one with `data/private/v25_one_run.sh ARM w<k>`. Part 3 is done and written up.

v5 Part 4 (`data/tasks-v26.md`): does the review prompt's wording help Haiku alone? Arms H, HS (one added line) and HB (full brief), prompts in `run_bench.sh`. Task 78, tags `x1`-`x30`, run with `data/private/v26_rounds.sh FROM TO`; then task 84 (second commit, buildbot's caches, 6 planted bugs, `SRC` built by `data/private/make_v26_source.sh`), H and HB, tags `y1`-`y20`, run with `data/private/v26b_rounds.sh FROM TO`. Before scoring, check whether an automatic message replaced a run's saved `result`; the packet scripts then take the review from the transcript. Part 4 is done and written up: the full brief didn't hold on the second commit, so no wording goes in the skill.

After v5's runs the skill changed (2026-12-14, `docs/v5-results.md`, "The skill after v5"): mode 3's steps live in `skills/model-router/mode3.md`, its review prompt runs the project's tests, and `SKILL.md` is kept read-only (ask before editing it). The v5 runners check the old `SKILL.md` hash (`f7895785...`) and refuse to start on the new one; arm P in `run_bench.sh` keeps the old review prompt. Left in v5: the release and posts.

## v6 (`data/tasks-v27.md` to `tasks-v30.md`)

v6 is done and written up in `docs/v6-results.md` (designs and full results: `data/tasks-v27.md` to `data/tasks-v30.md`); no more v6 runs. New arms in `run_bench.sh`: BH (Opus brief, then Haiku), N (plain prompt, skill allowed, $2 cap) and M3 (the skill's real mode 3: handoff, Haiku, Opus review); `STOP_HOOK=pick|load` ends a run once the choice is made (`scripts/stop_hook.py`). Private runners and reports: `data/private/v27b_*` (Part 2) and `v30_*` (small features); they check file hashes against the committed design. Any figure for Haiku then Opus review (arm R) leaves out the skill's handoff, about $0.50: say so whenever it's quoted.

## The 5.6 re-run (`data/tasks-v31.md` onwards)

The 5.6 re-run (`data/tasks-v31.md`): the old tests on Opus 5.6 and Sonnet 5.6, stage 1 is 29 task and setup pairs, tags `z1`-`z3` (`z4`, `z5` for ties). Run one with `data/private/v31_one_run.sh TASK ARM z<k>` or a round with `data/private/v31_rounds.sh FROM TO`. It puts `scripts/offline/claude` first on `PATH`: a stand-in that pins full model IDs, loads the skill version each old test used, cuts the network for shell commands, denies web and MCP tools, and hides this repo, old runs and other projects from the session. The judge stays Opus 5.5 (`data/private/v31_judge.sh`). Every file it depends on is hashed in the design, so any edit needs a new hash and a commit.

## Settings, repeat runs and task sources

`SPLITS` defaults to `data/splits-v15.txt` (task 43). Results and handover for v4: `docs/v4-results.md` and `recap/brief-task-explainer.md` section 5b. `BENCH` and `RUNS` override the clone and output folders, for dry runs only.

Optional third arg tags a repeat run (`07 B v2` → `~/bench/t07-Bv2`); the script refuses an existing clone, so a retry needs a new tag.

`TASKS=data/tasks-v2.md` picks the reading-heavy set (tasks 11-15); `SRC=~/bench-src/rich TASKS=data/tasks-v3.md` the larger-codebase set (tasks 21-22, shallow clone of Textualize/rich at `9d8f9a3`); `SRC=~/bench-src/beets TASKS=data/tasks-v4.md` the ~50k-line set (tasks 31-33, beetbox/beets at `ab4bdfd`); `SRC=~/bench-src/buildbot-planted TASKS=data/tasks-v5.md` the v2 ~100k-line set (tasks 41-43, buildbot/buildbot at `c5cdcf3`). `buildbot-planted` is a one-commit local copy (no remote) with 30 planted doc errors; `~/bench-src/buildbot` is the unmodified checkout used to verify real errors.

## Scoring docs checks and summaries

The answer key, real-error lists and doc-check scorers live in `data/ground-truth/` (gitignored: `buildbot-plants.md`, `t42-real.md`, `t43-real.md`, `score42.py`, `score43.py`); keep the planted list private so it can be reused. Score summaries (tasks 31, 41) with `python3 -I scripts/score_summaries.py <SRC> <answer> --pkg master/buildbot --pkg worker/buildbot_worker --exclude master/buildbot/test --exclude worker/buildbot_worker/test` (task 41 also excludes buildbot's secret-provider package, whose reads a local guard hook blocks); it reports coverage and the share of "works with" links backed by the AST import graph. The doc-check scorers match page plus line within one line, so check apparent misses by content before scoring a run down.

## Building and coding tasks (51-57)

Building tasks (51-52): real prompts and hidden tests are private (`data/private/tasks-v6.md`, `data/private/hidden-tests/`), `data/tasks-v6.md` is the generic public version. Run 51 with `TASKS=data/private/tasks-v6.md` and 52 with `SRC=~/bench-src/small-bug TASKS=data/private/tasks-v6.md` (a one-commit copy of the small project with one planted bug). Score by copying the hidden test into the clone's `tests/unit/`, running it, then running the whole unit suite.

Harder building tasks (53-55): `TASKS=data/private/tasks-v7.md`, default SRC, baseline commit `a3c99c4` (check it before each run, since `~/bench-src/small` is a symlink to the live project); `data/tasks-v7.md` is the public version, committed before any run with hashes of the private files and the scoring definitions. Report hidden tests as passed of total; for 55, score in a throwaway copy with `tests/unit` restored from the baseline first. `python3 scripts/run_metrics.py --task <NN>` gives diff size, complexity and verification cost for building runs. One existing project test (`test_errors_are_replies_not_crashes`) is rarely flaky, so re-run a suite failure before counting it.

Coding tasks on buildbot (56-57): `TASKS=data/private/tasks-v8.md` with `VENV=~/bench-src/buildbot-venv` (buildbot's pinned test requirements; `VENV` also makes runs import the clone's code); 56 uses `SRC=~/bench-src/buildbot`, 57 uses `SRC=~/bench-src/buildbot-t57`, a one-commit copy with one planted bug built by `data/private/make_t57_source_v2.sh`; `data/tasks-v8.md` is the public version. Task 56 has an official hidden test and a corrected second one (`test_hidden_t56b.py`); report both.

## Checking a run

`run_bench.sh` writes the Claude Code version to `data/runs/<run>.version`. Prompts in a task table can't contain ` | `: `run_bench.sh` splits rows on it. `run_bench.sh` also copies the child session's scratchpad to `data/runs/<run>-scratch/`, because `/tmp` is wiped on reboot.

Runs share the subscription's usage limit: a run that hits it still exits 0 but its `result` is "You've hit your session limit", so check `result` before scoring. Use transcript timestamps, not the result JSON's `duration_ms`, for wall time: it undercounts runs that wait on subagents. Long answers may land in the child session's scratchpad (`/tmp/claude-1000/-home-manu-bench-<run>/`), not in `result`.

A run that hits the limit before finishing leaves a clone and transcripts (`~/.claude/projects/-home-manu-bench-t<NN>-<arm><tag>/`) behind; delete both before re-running under the same tag, or the checker adds the dead run's cost. Check a run with `python3 scripts/verify_models.py --project bench-t<NN>-<A|B|C|D|F><tag>/`; the trailing slash stops `t07-B` matching `t07-Bv2`. Bench project tests: `python3 -m unittest discover -s tests/unit -t .`.
