# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A Claude Code skill experiment: Opus orchestrates and routes subagents to Haiku/Sonnet/Opus (`skills/model-router/SKILL.md`), and a standalone Python checker (`scripts/verify_models.py`) reads Claude Code's own transcripts to confirm which model actually ran and to total tokens per model. `BUILD_PLAN.md` (local only, gitignored) is the original plan for phases, the 10-task benchmark, and troubleshooting; read it before changing scope if it exists. It assumes the repo lives at `~/claude-model-router`; it actually lives at `~/Documents/Coding/claude-model-router`. `README.md` covers Opus 5.6 only (skill `skills/model-router-5-6/`), kept short: the full 5.6 results and charts are in `findings-recap/5.6-findings.md`; everything on 5.5, with its charts, is in `docs/opus-5.5.md`; results and discussion live in `docs/v1-results.md`, `docs/v2-results.md` and `data/results.md`.

## Handover files (keep them current)

`recap/brief-task-explainer.md` (start here: what to run next and how) and `recap/recap.md` (full history) are the local, gitignored handover for new sessions. After each finished task (a round of runs, a judging batch, a write-up, a design, a change to how things are run), update both before reporting the task done, without being asked: status, results, next steps and any new rule or file. Also add a short entry at the top of `recap/partial-findings.md` (gitignored, findings at a glance): what the task showed in plain words, marked provisional until published.

## Reporting cost per model

From 2026-11-17 on, any setup that uses more than one model (Opus plus Haiku helpers, Haiku then an Opus review, and so on) is reported with its cost split per model, not only the total, in run reports, findings, docs text and charts (for example "$1.85: Opus $1.04, Haiku $0.81"). `scripts/verify_models.py --project bench-<run>/` prints the split (`haiku`, `haiku>100k`, `sonnet`, `opus` lines); count `haiku>100k` as Haiku. Results published before that date stay as published. From 2026-12-08 on, run reports also give the checker's cache-read share (tokens and estimated cost) and, for runs with subagents, the lead's cost by phase (before, while and after the helpers ran; while plus after = handling and checking their results). Asked for in GitHub issue 1. From 2026-12-29 on, coding tests also report the cost per solved job: the cost of all counted runs, failed ones included, divided by the number of runs that solved the job, always with the solved count (for example "$0.72, 6 of 6"). If none did, write "none solved".

## Private small project rules

Follow the rules in `recap/brief-task-explainer.md` (section 8) for anything that mentions the private small project.

## Commands

No build, lint or test suite. The checker is stdlib-only Python 3.8+:

```bash
python3 scripts/verify_models.py                          # all transcripts
python3 scripts/verify_models.py --since 2026-10-26       # sessions starting on/after date (UTC)
python3 scripts/verify_models.py --project <substring>    # filter on transcript path
python3 scripts/verify_models.py --csv data/<date>.csv    # also write per-subagent rows
```

Skill install (symlink, so edits apply immediately):

```bash
ln -s ~/Documents/Coding/claude-model-router/skills/model-router ~/.claude/skills/model-router
```

Routing log written by the skill: `~/.claude/model-router/routing.log` (`time | project | mode | model | description | reason`; lines before 2026-11-20 have no mode column). In mode 3 the skill saves its two prompts to `~/.claude/model-router/handoff/<project>-<UTC time>/` (`haiku-prompt.md`, `review-prompt.md`). Benchmark arms B and C (see `docs/commands.md`) ran the v1 rules (the synced copy, tag `v3.0`); with the new skill installed they no longer reproduce those runs, so label any new B or C run "new skill".

### Benchmarks

**Before running, scoring or changing any benchmark, read `docs/commands.md`.** It has the setups (arms), the runner for each test, the task sources, and how to score and check a run. Skip it for other work.

```bash
scripts/run_bench.sh <NN> <ARM> [TAG]                              # one headless run, clone in ~/bench/, result in data/runs/
python3 scripts/verify_models.py --project bench-t<NN>-<ARM><TAG>/  # check it (keep the trailing slash)
```

These always apply, even if you haven't opened that file:

- `skills/model-router/SKILL.md` is read-only: ask before editing it.
- Every file a test's design hashes stays as it is. An edit needs a new hash and a commit by Manuele.
- The judge stays Opus 5.5.
- Answer keys, planted errors, hidden tests and the real prompts stay private (`data/ground-truth/`, `data/private/`).
- A run that hits the usage limit still exits 0, so read its `result` before scoring.
- Any figure for Haiku then Opus review (arm R) leaves out the skill's handoff, about $0.50: say so whenever it's quoted.

Headless runs must use `--permission-mode auto`: the skill's log line uses `$(...)` substitutions, which `--allowedTools` prefix rules never match, so in `dontAsk` mode every log line is silently denied.

The skill is installed as a symlink to the repo copy (`~/.claude/skills/model-router`, since 2026-11-20). Every benchmark run used an older claude.ai-synced copy (dated 2026-10-21, the v1 rules, three lines worded differently from tag `v3.0`'s `SKILL.md`, same meaning). That copy is deleted on claude.ai and kept in `~/.claude/model-router/synced-backup-2026-10-21/`. Don't upload the skill to claude.ai again: a synced copy is a frozen snapshot and would load next to the symlink.

## Architecture

Two independent halves joined only by Claude Code's transcript format:

- **SKILL.md** (instructions to the orchestrator): default to `haiku`, step up only with a nameable reason; always pass `model` explicitly on Agent calls; log a line before every Agent call (and `inline` for kept-inline tasks); escalate a failed Haiku result once to Sonnet; honour `no routing` / `use <tier>` overrides. It must never touch `CLAUDE_CODE_SUBAGENT_MODEL` or settings files — that env var silently overrides every subagent's model and is the #1 cause of "everything ran on Opus".
- **verify_models.py** scans `~/.claude/projects/**/*.jsonl`:
  - A file is a subagent transcript if its path contains `subagents/`, its name starts with `agent-`, or an early entry has `isSidechain`.
  - Orchestrator side: collects `tool_use` blocks named `Agent`/`Task` and records requested model keyed by the **exact prompt text**.
  - Subagent side: first user message = prompt; models seen in assistant messages = actual. Pairing is by exact prompt-string match, so any transcript-format drift shows up as "could not pair".
  - Status: >1 model in a subagent → `FALLBACK`; requested ∉ actual → `MISMATCH`; `inherit`/unpaired → treated as ok.
  - Tokens de-duplicated by message id; cost uses the `PRICES` table (USD/MTok) plus cache read/write multipliers, compared against re-pricing everything at Opus rates. Cost is an API-price proxy for subscription usage, not a real number — keep that caveat in any output/README.
  - The checker does **not** read `routing.log`; the log is for the human write-up.

When editing the script, update `PRICES` against current Anthropic pricing rather than guessing, and keep it stdlib-only.

## Data

`data/` holds CSVs, `tasks.md` and `results.md` from benchmark runs. The CSVs and `data/runs/*.json` contain local file paths, so `.gitignore` ignores `data/*` except `.gitkeep`, the task files `tasks.md` and `tasks-v2.md` to `tasks-v31.md`, `splits-v15.txt` (needed by `run_bench.sh`) and `results.md` — publish summary numbers only. The small private project's original prompts are in `data/private/` (gitignored); public files describe it only in generic terms, so re-scan them for identifying names before each commit.
