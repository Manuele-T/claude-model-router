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

# Part 1's tests, checked before any run (added 2026-12-18)

Every state below was scored in a fresh clone. The reference fixes and the wrong fixes were written by Claude Opus, like the tests.

| Task | Original code | Wrong fix A | Wrong fix B | Reference |
| --- | --- | --- | --- | --- |
| 85, hidden tests of 20 | 5 | 13 | 17 | 20 |
| 86, hidden tests of 35 | 15 | 18 | 29 | 35 |
| 87, hidden tests of 11 | 0 | 9 | 7 | 11 |

- **85:** A handles only ASCII letters. B drops the duplicates' builder and master links and ignores their paused state.
- **86:** A corrects the arithmetic in the lock class only. B also queues builds, but a cancelled request and one above the limit keep holding up the others.
- **87:** A reads the totals and writes them back, so two masters can overwrite each other. B counts a build again when it's finished twice, and starts from zero after an upgrade.

With each reference fix, buildbot's whole unit suite passes (6,431 tests, 17 skipped) and so do the care checks: 2 for task 85, 2 for 86 and 4 for 87. The original code passes none of the care checks. Each reference passed its hidden tests in 5 runs out of 5.

**How the tests look at the work.** For 85 and 87, buildbot's old database schema is loaded as SQL, filled and upgraded. Task 86 goes through a running master with real builders, steps and locks, and uses no name from the lock code. For 87, the second master does its work just before each SQL statement of the first one, and SQLite itself reports which tables an answer reads.

**Known limits of the tests.** They only run on SQLite, so a fix that breaks on MySQL or Postgres can pass. A solution for 85 that keeps worker names in a separate table would be read by hand before it's scored as a fail. One of 86's scenarios was added after a check showed that the first ones didn't catch the original overtaking on steps.

**Who runs it.** Haiku's 15 pilot runs go in order, with the tasks rotated. Every failed run is read before it counts, only to check that the test is fair, under the rule above. Then the Opus runs start on the tasks where Haiku failed at least 2 of 5.

# Part 1 pilot results (added 2026-12-18, after the runs)

**No task qualified, so Part 1 stops here and the main test isn't run.**

| Task | Haiku alone | Opus alone | Mean cost per run | Outcome |
| --- | --- | --- | --- | --- |
| 85, worker names | 5 of 5 | not run | Haiku $0.46 | Haiku passes it |
| 86, lock fairness | 0 of 5 | 2 of 4 | Haiku $0.67, Opus $4.79 | Hard for both, Opus needed 3 of 4 |
| 87, running totals | 5 of 5 without the dropped test, 2 of 5 with it | not run | Haiku $0.64 | Haiku passes it |

19 runs, $27.99: Opus $19.18, Haiku $8.81. The whole unit suite passed in all 19.

**The dropped test (task 87).** `test_same_build_finished_by_both` is dropped for every run of task 87, under the rule in "Scoring". Three Haiku runs failed it and nothing else. They lock the build's row with `SELECT ... FOR UPDATE`, which SQLite ignores, and the test runs two masters on SQLite. When a stand-in made that statement take SQLite's write lock, all three passed all 11 tests. In one of them, one of the test's own checks had to be relaxed, because the lock left no moment to interrupt. This wasn't tried on a Postgres or MySQL server. The prompt doesn't say which database to support. The decision was made after the Haiku results were known, but before any Opus run on task 87. The other side of it: SQLite is buildbot's default database, and the other two runs did handle it.

**Why task 86 failed.** All failed runs were read, and the failures are real.

- **Builds left out:** four of five Haiku runs and one of four Opus runs corrected the lock's queue, but builds that are refused before they start still never join it. The prompt asks for builds explicitly. One of those Haiku runs said plainly that this part wasn't fixed.
- **Two locks in opposite order:** the other failed Haiku run and the other failed Opus run did queue those builds, but two builds that need the same two locks in opposite order then block each other for good. The original code passes that test.

# Private file hashes (SHA-256)

```
e97e86ed3e2e535f87cee0d0201e332f451f459c6235f378854a947c2cf7d45f  tasks-v27.md
dd979af74a610d768f5177277ce2c3e8362a06c534a4620c8c2f0aa261bdb966  test_hidden_t85.py
d72591f76d62b8b404d75ce70544e50bd69264066ae758f8987001ae994b3f88  test_care_t85.py
27ec78cd47f0f964c15b5cfb17c96d1e033644eaa8a48a451d479595d94b796d  test_hidden_t86.py
7cfb9487ea71dfa0beee1d615c3aa65765ce59c64c30a72f83bec4a795f6d4cc  test_care_t86.py
3510dce59e53a442e2995cacd6d7122ef93c406ea71f4a5afd8a1af680381935  test_hidden_t87.py
452c6cf4f61e0fd048299264020b5534133d4b80c9ab877b742f0c29e27a2897  test_care_t87.py
eea3365456cab84c893a7daea0673b564e1edca675b582b82cd6a3363aff8386  t85_ref.patch
03f28285bbb6adf290c9d380936e5cc7e5a67b6b7108aeb15612d7fabab5bd4b  t85_wrong_a.patch
21595a8e1327e05990ebd4976c94ed07172fe05471ba23cc24dee28a4d095326  t85_wrong_b.patch
a1e72cc7bfef866056636df4c923c9c1c3c910b1f09e7d394f6c8a1cef809c4a  t86_ref.patch
b9ff9b44b90a32719af3047c5429b14d8788899afc2028244f0ca228e862cd31  t86_wrong_a.patch
195fc724125ebccb872c8e0f60d5f3b7a2595401eddbd0ca3a2c43f2a2d034c1  t86_wrong_b.patch
d7ae7e0dd4f8783eaa2ac18e95075b0f0f253728fd18b811f9420af8721bd118  t87_ref.patch
f43ec82284eaa7bfe99a2a7045dc64d72a63a17d5643b3eab91612716e460e55  t87_wrong_a.patch
cabd0d562c2a461d9c0ecf55678eafb9e8d02d720fc1f0b306436327b6bd53c5  t87_wrong_b.patch
c6e8cbd61893cf371b3b074fd5bdc22d9890c9dfe729e129d4b35156398535a4  v27_one_run.sh
bea6afe5d0d1b48065f9efb655282a270d4aa8f643cc40d4c655936a9ba8609c  v27_score.sh
0db50a2be62695e7b9a305de423020a97d1440967855ec76a653dbb272a6fcaf  v27_pilot.sh
c9ccd9a457849bb676c152e0ac55a373853ee9dfa2c6930f5bb5aacf5a1f4d4f  linkedin-post-style.md
63b1bb81e90e601d6b9a7a9d394679952ab0c78e7b316e2b0fd8923420c0290b  security.md
bab76767c2541d3178462dd91319219573b479121568c3566fb121e81f957bb4  vscode-extensions.md
93f7354170def56d6e8646d176f3c04037ac893fa0f45b16892aad322057599f  writing-voice.md
```

The last four are my global rules, not private files. Part 2's files are in the next section.

# Part 2's runner, checked before any run (added 2026-12-19)

No prompt, rule or number of runs changed.

**Stopping early works with a hook** (`scripts/stop_hook.py`), so the outside stop isn't needed. It blocks the call that would start a helper, the background wait for Haiku, or (arm N) the skill, and ends the session. It says nothing to the model before that.

**Three unscored trial runs on Opus, on other prompts, $1.07:**

| Trial | What happened | Stopped at |
| --- | --- | --- |
| Task 56 (a REST endpoint), arm B | Mode 3, handoff saved | The wait for Haiku, $0.44 |
| Task 42 (3,671 doc lines), arm B | Mode 2, 10 helpers, which is what the skill's formula gives | The first helper, $0.45 |
| Task 42, arm N | The skill loaded without being asked | The skill, $0.18 |

They only test the stopping. They aren't results. The hook and the whole mode 3 loop were first tried with Haiku in every role, on small tasks in a copy of rich ($0.04).

**Checked without paying, with a stand-in for the `claude` command:** a mode 3 session that ends before Haiku does, a Haiku run that doesn't save its answer, and a handoff that never comes. Task 83's reference fix went through arm M3's scoring: suite, 17 of 17 hidden tests and 4 of 4 care checks pass.

**Details the design left open, fixed now:**

- **"Pass everything" for real mode 3** means the hidden tests, the suite and the care checks. All 8 runs it's compared with passed all three.
- **If Haiku doesn't save its answer,** the runner saves it from Haiku's final message, as the skill's own API run does. That's reported.
- **Handoff and review costs** are split at the moment Haiku's answer file appears.
- **"It asks first" on prompt 100** is decided by reading the run. So is any run with no mode, or where the log, the text and what it did disagree.
- **Loading** means this skill. If another installed skill loads, the run goes on.
- **The skill's shortcut script** (`next.sh`) is overwritten by every handoff. The runner puts the old one back.

One more weakness: skills from my Claude account are installed too, and they update by themselves. One could change between arm N's runs.

```
c69d23874f04119411d6bd4aa07fb341591d106c08d40962402a63cd57a25e1b  run_bench.sh
85fd727f5c500a366b70f5b283954b439c9229d14124e0741b7c524a13eb0edc  stop_hook.py
3e4f21e1b232336b6f89588cc5a5bc443c98eebd0dbe79e261850ae95fa40ae0  v27b_one_run.sh
fa00fe25e536cd931da8f5e4b14490daa3d6e54fa407c867f2dd70b029f7fb42  v27b_rounds.sh
8e1681bf984c78bbc437f9b647c23c7e80cdb129e0dedfe202c872ac83d10f6c  v27b_report.py
92dee72c04dfc8c8f3e00e0310311939a59b6bdf127e93a2edb777296838d128  tasks-v25.md
b6c6c70190db7121ea90a74aba369d42760da8a3cfa843953f9ec301b4d157be  test_hidden_t83.py
38107cd3addbb3de3acddbf256c679d3a3f9e3b048d5cd05e692b7a15b318c38  test_care_t83.py
```

`run_bench.sh` and `stop_hook.py` are in `scripts/`, the rest are private.

# A spoiled run in real mode 3, and a runner fix (added 2026-12-19)

**The fourth real mode 3 run (`m4`) is set aside and run again as `m4b`.** The design only planned re-runs after a usage limit, so this is a change to it. When I decided it, the first three runs were in: all passed, mean $1.31.

**What happened.** Opus wrote a normal handoff, but it had moved into a subfolder first, and the skill names the handoff folder after the current one. My runner looked for the run's own name, so it never found the folder and never started Haiku. Opus waited over an hour, said how to start Haiku, and stopped. That cost $0.77. A person running the command Opus gave would have started Haiku normally. So the run says nothing about how well mode 3 works or what it costs.

**What changed in the runner:**

- It finds the handoff by the clone its review prompt names, not by the folder's name.
- If Opus has already reviewed when Haiku's session closes, it isn't asked again. That happened in `m3`: Haiku had a timer open, so its session closed 13 minutes after the review, and the runner asked Opus for the review a second time. Opus answered that nothing had changed. That added about $0.08, which stays in `m3`'s cost.
- The report leaves `m4` out and counts `m4b`.

No prompt, rule or number of scored runs changed. If `m4b` is spoiled too, real mode 3 stops there and is reported with three runs. Both fixes were tried without paying, with a stand-in for the `claude` command.

These hashes replace the ones above for the same three files:

```
e883610e1a833fc58370e540a4c53a5378a84b4c0d0585a3321d8d791f7052a3  run_bench.sh
4057eb9871ee4a65de5b91d580be9dabea80765d65ecdf2f38525799d04ffda8  v27b_one_run.sh
e0f636c647399656f634794dd5347404f1a9d943010703e0fb0ab408f4048adc  v27b_report.py
```

# Part 2 results (added 2026-12-19, after all runs)

74 scored runs and one spoiled one, all on 2026-12-19, Claude Code 2.1.331. $28.48 scored, plus $0.77 for the spoiled run. Everything but real mode 3 ran on Opus only.

**All three pass rules were met:** the skill picks well, it loads when it should, and real mode 3 still saves money.

## Picking: 30 of 30 right (needed 26)

| Prompt | Expected | Picked, 3 runs |
| --- | --- | --- |
| 91, 92, 93: big reading jobs | Mode 2 | Mode 2, 9 of 9 |
| 94, 95, 96: small jobs | Mode 1 | Mode 1, 9 of 9 |
| 97, 98: a bug and a feature | Mode 3 | Mode 3, 6 of 6 |
| 99: every case matters | Mode 2 | Mode 2, 3 of 3 |
| 100: unclear request | Mode 2, or it asks | Mode 2, 3 of 3. One of them asked first |
| 101 (not scored) | Mode 2 or 3 | Mode 2, 3 of 3 |
| 102 (not scored) | Mode 1 or 2 | Mode 2, 3 of 3 |

Measured prompts 21 of 21, rule-only prompts 9 of 9, no costly miss. The number of helpers was exactly the expected one in 9 of 9 runs on 91 to 93. 36 runs, $13.63.

**This shows the skill follows its own rules when it's named, not that the rules are right.** The prompts were written knowing those rules, and most are clear cases.

## Loading: 18 of 18 right (needed 8 of 9 on each side)

It loaded by itself in all 9 big reading runs and stayed out in all 9 small or coding runs. 18 runs, $5.31.

## What the skill costs on small jobs

| Job | With the skill | Opus alone | Extra |
| --- | --- | --- | --- |
| 94, review one short file | $0.35 ($0.34-0.38) | $0.26 ($0.18-0.42) | $0.09, +35% |
| 96, change one default | $0.31 ($0.29-0.33) | $0.17 ($0.15-0.18) | $0.14, +84% |

4 runs each, 16 runs, $4.38, means with the cheapest and dearest run. Every run with the skill picked mode 1, so all count. **Loading it adds about $0.12 a job.** On jobs this small that's a lot in percent, and much more than the old 13% estimate. It only happens if you ask for the skill: in the loading runs it stayed out of both jobs. The answers on these two jobs weren't scored.

## Real mode 3 on task 83: the saving holds

| Run | Cost | Opus handoff | Haiku | Opus review |
| --- | --- | --- | --- | --- |
| m1 | $1.51 | $0.57 | $0.57 | $0.38 |
| m2 | $1.12 | $0.53 | $0.31 | $0.28 |
| m3 | $1.29 | $0.49 | $0.35 | $0.45 |
| m4b | $1.24 | $0.51 | $0.38 | $0.35 |
| **Mean** | **$1.29** | **$0.53** | **$0.40** | **$0.36** |

All 4 runs passed the 17 hidden tests, buildbot's whole suite and the 4 care checks. The limit was $1.46.

- **34% cheaper than Opus alone** ($1.95 in v5, where the cheapest run was $1.77). The dearest run here cost $1.51.
- **Without the handoff it looked better than it is:** v5's Haiku then review cost $0.93, or 52% less than Opus alone. The handoff is about 40% of the real bill.
- **The handoff costs about the same every time,** $0.49 to $0.57. In the picking runs it was $0.46 to $0.49 on a much smaller feature (98), and $0.35 to $0.40 on a bug (97). That's why small features get their own test ([`tasks-v30.md`](tasks-v30.md)).
- **Time:** 8 to 10 minutes until the review was done, against 6.5 for Opus alone. The user also has to start Haiku.
- Cache reads were 96-97% of the tokens and 31-39% of the estimated cost.

**Limits:** one task, 4 runs, and the Opus runs it's compared with are from 5 and 6 days earlier, on the same Claude Code version. The review prompt is also newer than v5's. Opus alone passed everything on this task too, so it only compares cost.
