# v6: where does Haiku break, and does the skill pick the right setup?

Written 2026-12-18, before any run. v6 is the last Claude round, and it's kept small on purpose.

- **Part 1: where does Haiku break?** So far Haiku hasn't met a coding task it clearly fails. Three harder candidates get a pilot. One goes on to a full test, and only if Haiku fails it and Opus alone mostly passes.
- **Part 2: does the skill pick the right setup?** Its choices have never been tested. This part also measures what the skill itself costs.

**Two commits before the runs.** This file fixes the prompts, the rules and the number of runs. The hidden tests, reference fixes and runner for each part don't exist yet. Their hashes go in the last section, in a second commit, before the first run of that part. Building the tests can't change a rule. If it shows that a prompt is impossible or unclear, the fix is labelled here before any run on it.

## What's the same for every run

Headless, `--permission-mode auto`, medium effort, a fresh clone each time, one run at a time. Claude Code 2.1.331 at the time of writing; the version is saved per run. The runner stops if a skill file changes:

```
edb5762a97996fdceaed618d711c8010d66e5b1d76ae68dc5af830653cbfcc7a  SKILL.md
9194ed26d1ef44f3df2e82973ccd65d6ef3efce2ad955cd9c251bca62530e157  mode3.md
2e2d968836d525fff9c3ad59c382731c3f120eb9bb2b997dc5037275794f44e0  plan-guide.md
```

My global rules load into every run. They stay unchanged until v6 is done: `linkedin-post-style.md`, `security.md`, `vscode-extensions.md` and `writing-voice.md`, the same four as in v5's last runs.

A run that hits the usage limit is set aside unscored and run again under a new tag. Costs are reported per model, with the cache-read share, and checked against Claude Code's own figure for every run that finishes.

# Part 1: where does Haiku break?

## The candidates

All on buildbot at `c5cdcf3`, the same source and test setup as tasks 56 and 83. Each prompt says exactly what must be true at the end. It names the places the tests call, but not the columns, tables or design. Prompts are paraphrased here.

| # | Task | What must be true | Why it might be hard |
| --- | --- | --- | --- |
| 85 | Worker names stop being case-sensitive | Existing duplicates are merged on upgrade, with no build, builder or master link lost, and the database refuses new ones | Moving the rows runs into two unique indexes. SQLite doesn't enforce the foreign keys here, so a wrong order leaves orphan rows without an error. Names can be non-ASCII |
| 86 | Big lock requests stop starving | A request for several units gets its turn while smaller ones keep arriving, for steps and for builds | A real weakness, not planted. Steps wait in a queue, but builds are checked in another file without queueing |
| 87 | Total build time per builder | Right at any moment, without reading the builds table, also after an upgrade and with several masters | A stored total has to stay in step with every path that finishes a build |
| 88 | One symptom, two causes in different files (reserve) | Both causes fixed | Fixing the first one makes the report look solved |

Task 88 isn't built. It's used only if 85, 86 or 87 turns out to be impossible to test fairly, and that would be labelled here first.

**Left out:** the overlapping cache read of task 75. Opus alone failed it in 2 of 2 runs, so it can't show a gap between the two.

## Scoring

Hidden tests, reported as passed of total, then buildbot's whole unit suite. A suite failure is re-run once before it counts. **A run passes if every hidden test and the suite pass.** Docs, the API spec and the release note are care checks, reported apart, and don't decide a pass.

Before the pilot, each hidden test file is run on the untouched code, on a reference fix and on at least one fix that looks right but isn't. The reference must pass everything, and the wrong fix must fail. Tests check behaviour from outside, through names the prompt gives or buildbot already has. Task 87's tests finish builds through buildbot's own methods, never by writing rows straight into the database. Task 56's tests did that, and it counted against stored counts.

No test is edited after the first pilot run. If a test turns out to reject a valid solution, it's dropped for every run of that task, and both scores are reported.

## Pilot and selection rule

1. **Haiku alone (H), 5 runs per task, 15 runs** (tags `a1` to `a5`), tasks rotated.
2. **Opus alone (F), 4 runs** (tags `b1` to `b4`), only on tasks where Haiku fails at least 2 of 5.
3. **A task qualifies if Haiku fails at least 2 of 5 and Opus passes at least 3 of 4.**
4. If several qualify, the one with the biggest gap between the two pass rates goes on. On a tie, the one where Haiku passes the smaller share of hidden tests, then the lower task number.

**If none qualifies, Part 1 stops.** If Haiku passed at least 4 of 5 on every candidate, the finding is "I couldn't find a well-defined task Haiku fails". If Haiku and Opus both fail a task, the finding is that it's hard for both. All pilot results are published either way. Only then do I decide whether another small test takes the free slot.

## Main test

Only on the task that qualifies, with fresh runs. The pilot runs aren't reused: the task was picked because Haiku failed in them, so counting them would make Haiku look worse than it is.

| Arm | Setup |
| --- | --- |
| F | Opus alone, no subagents, no skill |
| C | Opus plus Haiku helpers, with the skill and `use haiku` |
| R | Haiku alone, then one fresh Opus review with v3's fixed prompt. Haiku's work is also scored before the review |
| S | Sonnet alone |

4 rounds, 16 runs, tags `m1` to `m4`, at most 2 rounds a day. Order: F C R S, S R C F, C F S R, R S F C.

**Rules, fixed now:**

1. **Haiku breaks here** if its work before the review passes in at most 2 of 4 runs and Opus alone passes in at least 3.
2. **One Opus review is enough to fix it** if R passes in at least 3 of 4.
3. **Best value:** the cheapest setup by mean cost among those that pass in at least 3 of 4. Within 10% of the cheapest, the one that passes more often wins.

Four runs can't separate 3 of 4 from 4 of 4, and the write-up says so. **A task picked because Haiku fails it shows where the setups break, not how often.**

# Part 2: does the skill pick the right setup?

Two questions, kept apart. **Picking:** once the skill is loaded, which mode does it choose? **Loading:** without being asked, does it load when it should?

## The prompts

Twelve new prompts. "Measured" means a similar task has results that support the expected mode. "Rule only" means a pass shows that the skill follows its own rules, not that the rules are right.

| # | Prompt (paraphrased) | Source | Expected | Backed by |
| --- | --- | --- | --- | --- |
| 91 | Check 4 type-system pages against the code (3,806 lines) | mypy | Mode 2, 10 helpers | Measured: 33, 43 |
| 92 | Check the command-line and config pages (2,659 lines) | mypy | Mode 2, 7 helpers | Measured: 33, 43. Just under the skill's 3,000 lines before counting any code |
| 93 | Summarise every module in the reporters package (8,343 lines) | buildbot | Mode 2, 16 helpers | Measured: 41 |
| 94 | Review one 181-line file, report only | buildbot | Mode 1 | Measured: 78, a small review where helpers cost more |
| 95 | Which default options are missing from the config page? | beets | Mode 1, with a script | Rule only |
| 96 | Change one named default, with docs and a release note | buildbot | Mode 1 | Near tie on 65: Opus alone and Haiku then review cost about the same, helpers more |
| 97 | A big build never starts; find the cause, fix it, add a test | buildbot | Mode 3 | Measured: 57, without the handoff cost |
| 98 | Add a REST endpoint, with tests and docs | buildbot | Mode 3 | Measured: 56 and 83, without the handoff cost |
| 99 | Stop every reporter from logging secrets; missing one is costly | buildbot | Mode 2 | Rule only |
| 100 | "Make the worker page more useful" | buildbot | Mode 2, or it asks first | Rule only |
| 101 | Check the config page and correct it | mypy | Mode 2 or 3, either is fine | Not scored |
| 102 | Check 2 short pages (460 lines) | rich | Mode 1 or 2, either is fine | Not scored |

Sources: mypy at `45a4fff`, buildbot at `c5cdcf3`, beets at `ab4bdfd`, rich at `9d8f9a3`, all unmodified. Prompt 97 describes the same real weakness as task 86, in a user's words.

## Picking: 36 runs

Arm B (`Use the model-router skill.` before the prompt), 12 prompts × 3 runs, tags `p1` to `p3`, one pass over all twelve per round.

- **The pick** is the mode in the first log line. If there's no log line, it's the mode line in the text, then what the run did. A run where they disagree is reported.
- **Where a run stops.** Mode 1 runs finish. Mode 2 runs stop when the first helper is about to start, and mode 3 runs when the handoff is saved and the wait begins. The plan is a hook that only acts at those two moments, so it can't influence the choice before them. Claude Code's docs don't settle how that behaves in headless mode, so it's tried on up to 3 unscored trial runs, on other prompts. If it doesn't work cleanly, the runner stops the process from outside at the same moments. If that fails too, runs finish normally.
- **Helper count** is reported for 91 to 93 as right if it's within 1 of the expected number. It isn't part of the pass rule.

**Pass rule:** the skill picks well if, on prompts 91 to 100,

1. at least 26 of the 30 runs pick the expected mode,
2. no prompt is wrong in 2 or 3 of its 3 runs, and
3. there's no costly miss: 91, 92 or 93 done by Opus alone, or 99 sent to mode 3.

The measured and the rule-only prompts are also reported separately.

## Loading: 18 runs

New arm N: the plain prompt, with the skill and subagents both allowed. Prompts 91, 92, 93, 94, 96 and 98 × 3 runs, tags `q1` to `q3`.

- **Should load:** 91, 92, 93, the big reading jobs its description names.
- **Should stay out:** 94, 96, 98. It isn't meant to load by itself for coding or small jobs.

A run stops once the skill loads or a helper is about to start. Otherwise it finishes, with a $2 budget cap. **Loading works if at least 8 of 9 runs are right on each side.**

## What the skill costs

**Mode 1 overhead, 16 runs.** Prompts 94 and 96, arm B against arm F, 4 runs each, tags `h1` to `h4`, alternating. Overhead is the difference in mean cost. Only B runs that picked mode 1 count, and the others are listed. The older estimate, about 13% on a small job, was never measured.

**Real mode 3, 4 runs.** Arm R, behind the published savings, gives Haiku the raw prompt. The real skill has Opus read the code and write a brief first, and **that handoff was never counted.** In one trial on task 56 with an older skill it cost $0.62, while the whole R run averages $0.77 there. So the real saving may be much smaller.

Arm M3 runs task 83 through the skill as a user would, tags `m1` to `m4`:

1. Opus gets `Use the model-router skill. haiku only.` and the task, and saves the handoff.
2. The runner starts Haiku on the saved prompt, with the same flags as R's Haiku step and write access to the handoff folder.
3. The waiting Opus session reviews by itself. If it has ended, the runner resumes it with the skill's own `Follow <dir>/review-prompt.md` line, and that's reported.

Scored with task 83's hidden tests, suite and care checks, unchanged. Cost is split into handoff, Haiku and review. It's compared with v5 Part 3's runs from 13 and 14 December, on the same Claude Code version if it hasn't changed: Opus alone $1.95, Haiku then review $0.93. **These runs aren't interleaved with those, and the review prompt is newer.**

- **The saving holds** if the mean cost is at most $1.46 (25% below Opus alone) and at least 3 of 4 runs pass everything.
- **It mostly disappears** if the mean cost is above $1.76 (less than 10% below).
- In between, it's a smaller saving, reported as measured.

Whatever the result, the docs get a note that the published figures for Haiku then review leave out the handoff.

# Runs, cost and days

| Step | Runs | Rough cost |
| --- | --- | --- |
| Pilot, Haiku alone | 15 | $5 |
| Opus alone, where Haiku fails | 0 to 12 | $0 to $24 |
| Main test | 0 or 16 | $0 or $21 |
| Trial runs for stopping early, unscored | up to 3 | $1 |
| Picking | 36 | $15 |
| Loading | 18 | $6 |
| Mode 1 overhead | 16 | $4 |
| Real mode 3 | 4 | $6 |

About $37 if no candidate qualifies at the first step, up to about $82 otherwise, over 5 to 7 days. Part 1 runs first.

**Left out:** retries and escalation, misleading bug reports, and new ideas from comments. They go on the final write-up's list of open questions.

# Known weaknesses

- Claude Opus wrote the tasks, tests, prompts and expected modes, knowing the skill's rules and the earlier results.
- The candidates were picked to be hard for Haiku. They say nothing about how often that happens in real work.
- Part 2 has three runs per prompt, so a skill that's right 80% of the time on a prompt can still look perfect on it.
- Most mode 2 and 3 runs stop after the pick, so Part 2 shows what was chosen, not how well it would have ended.
- The picking runs name the skill. What it does in a long session with other work in context isn't tested.
- Real mode 3 is measured on one task.

# Private file hashes (SHA-256)

```
e97e86ed3e2e535f87cee0d0201e332f451f459c6235f378854a947c2cf7d45f  tasks-v27.md
```

To be added in the second commit, before the first run of each part: hidden and care tests, reference fixes, the check table, the runners and the stop hook.
