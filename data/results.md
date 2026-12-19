# Results

> **Costs corrected on 13 December 2026.** The dollar figures, cost percentages and per-dollar figures in the sections below (up to v5 Part 2) are as first published, with two price errors in the checker: Sonnet's cache reads (too high) and the main session's 1-hour cache writes (too low). **The corrected cost of every run is in [the last section](#corrected-costs-2026-12-13).** Corrected setup means next to the published ones, and what changes: [`docs/cost-corrections.md`](../docs/cost-corrections.md). Scores, times and token counts aren't affected.

Run on 2026-10-25 to 2026-11-01. Est. $ = `verify_models.py` API-price estimate (Haiku 5.5 / Sonnet 5.5 / Opus 5.5 list prices, including Haiku's higher rate for prompts over 100K tokens, which the checker priced from 2026-10-28 on; only the beets Haiku runs crossed it). Per-task costs are rounded to the cent; every percentage and total is computed from unrounded costs. Wall times come from transcript timestamps (the result JSON's `duration_ms` undercounts runs that wait on subagents). Opus 5.5 orchestrator at effort medium, headless (`claude -p`), auto permission mode, Claude Code 2.1.310.

Arm A ("Opus only, forced") runs everything on Opus (`no routing.`; from task 31's `r1n` runs on, the Agent tool is also blocked, so beets 31, 33 and 32 `r3`/`r4` had no Agent tool, while sets 1-3 and 32 `r1`/`r2` did); arm B uses the skill; arm C uses the skill with every subagent forced onto Haiku (`Use the model-router skill. use haiku.`); arm D is plain Claude Code ("Opus only, spontaneous": no prefix, subagents allowed, the Skill tool blocked so the installed router skill can't load itself). Saving = 1 - B/A (or C/A, D/A), so a negative saving means the setup cost more than forced Opus.

## Task set 1: everyday tasks (tasks 01-10)

Bench project: a private Python CLI project of mine (~10k lines including tests), fresh clone per run. One run per arm per task.

| Task | Type | A est. $ | A result |
| --- | --- | --- | --- |
| 01 | Search | 0.14 | pass |
| 02 | Search | 0.33 | pass |
| 03 | Search + summary | 0.34 | pass |
| 04 | Explain | 0.50 | pass |
| 05 | Bug fix | 0.49 | pass* |
| 06 | Tests | 0.21 | pass |
| 07 | Small feature | 0.22 | pass |
| 08 | Refactor | 0.57 | pass |
| 09 | Mixed | 0.70 | pass |
| 10 | Design | 0.31 | pass |
| **Total** | | **3.81** | 10/10 |

\* Unit tests pass and the diff reads correctly, but the fix was not exercised against a real failing launcher subprocess.

Pass criteria: code tasks = full unit suite passes (214+ tests) and the diff does what was asked; 08/09 also checked that the CLI's argument parser still builds all 12 subcommands; search/explain/design tasks = answer checked against the code (01 against a direct grep: 5 `except Exception` + 2 `except BaseException`).

Wall time: A 776 s total.

### B: skill-routed (2026-10-28)

One run per task (`~/bench/t<NN>-Bv3`), current global CLAUDE.md.

| Task | A est. $ | B est. $ | Saving | B result | B route |
| --- | --- | --- | --- | --- | --- |
| 01 | 0.14 | 0.16 | -14% | pass (7 = 5 + 2) | haiku |
| 02 | 0.33 | 0.47 | -42% | pass | sonnet |
| 03 | 0.34 | 0.36 | -6% | pass | haiku |
| 04 | 0.50 | 0.75 | -50% | pass | 2 sonnet in parallel |
| 05 | 0.49 | 0.58 | -18% | pass* | inline |
| 06 | 0.21 | 0.30 | -43% | pass | sonnet (19 tests written) |
| 07 | 0.22 | 0.23 | -5% | pass | inline |
| 08 | 0.57 | 0.60 | -5% | pass | sonnet |
| 09 | 0.70 | 0.58 | 17% | pass | sonnet |
| 10 | 0.31 | 0.31 | 0% | pass | haiku lookup, inline design |
| **Total** | **3.81** | **4.34** | **-14%** | 10/10 | 3 haiku, 6 sonnet |

Wall time: B 1186 s (+53% vs A; the 10 tasks ran 5 at a time). Mismatches 0, fallbacks 0, unpaired 0. The checker's own estimate for these runs was a 44% saving.

\* As for A. 05's suite also failed twice (once an error, once a failure) while 14 other bench runs were running in parallel, then passed 14 times in a row; that looks like a timing-sensitive test under load.

The orchestrator picked Haiku for the three lookup tasks and Sonnet for most code jobs. The total still came out 14% above forced Opus; only 09 was cheaper routed.

### C: forced Haiku (2026-10-29)

One run per task (`~/bench/t<NN>-Cv1`), current global CLAUDE.md.

| Task | A est. $ | C est. $ | Saving | C result | C subagents |
| --- | --- | --- | --- | --- | --- |
| 01 | 0.14 | 0.25 | -79% | pass (7) | 1 haiku |
| 02 | 0.33 | 0.31 | 6% | pass (Opus added reads the agent missed) | 1 haiku |
| 03 | 0.34 | 0.48 | -41% | pass | 2 haiku |
| 04 | 0.50 | 0.46 | 8% | pass | 3 haiku |
| 05 | 0.49 | 0.50 | -2% | pass* | 1 haiku |
| 06 | 0.21 | 0.20 | 5% | pass | 1 haiku |
| 07 | 0.22 | 0.21 | 5% | pass | 1 haiku |
| 08 | 0.57 | 0.38 | 32% | pass | 1 haiku |
| 09 | 0.70 | 0.59 | 16% | pass | 2 haiku |
| 10 | 0.31 | 0.25 | 19% | pass | 1 haiku, design inline |
| **Total** | **3.81** | **3.63** | **5%** | 10/10 | 14 haiku |

Wall time: C 1615 s (+108% vs A; 5 runs at a time). Mismatches 0. The checker's own estimate was a 68% saving.

\* As for A and B: tests pass, fix not exercised against a real failing launcher subprocess.

Unlike skill routing, forced Haiku didn't cost more than forced Opus on this set, though it saved only 5%. It lost on the small lookups (01, 03), where briefing outweighs any saving, and won on the bigger code jobs (08-10).

### D: Opus only, spontaneous (no skill) (2026-10-31)

One run per task (`~/bench/t<NN>-Dv1`), current global CLAUDE.md. Opus was free to spawn subagents but never did.

| Task | A est. $ | D est. $ | Saving | D result |
| --- | --- | --- | --- | --- |
| 01 | 0.14 | 0.23 | -64% | pass (7 = 5 + 2) |
| 02 | 0.33 | 0.34 | -3% | pass |
| 03 | 0.34 | 0.32 | 6% | pass |
| 04 | 0.50 | 0.41 | 18% | pass |
| 05 | 0.49 | 0.50 | -2% | pass* |
| 06 | 0.21 | 0.18 | 14% | pass (11 tests written) |
| 07 | 0.22 | 0.17 | 23% | pass |
| 08 | 0.57 | 0.73 | -28% | pass |
| 09 | 0.70 | 0.60 | 14% | pass |
| 10 | 0.31 | 0.29 | 6% | pass |
| **Total** | **3.81** | **3.77** | **1%** | 10/10, 0 subagents |

Wall time: D 850 s (+10% vs A). No `Skill` calls and no routing-log lines in any run.

\* As before: tests pass, fix not exercised against a real failing launcher subprocess.

Spontaneous Opus behaved like forced Opus on this set: same pass rate, cost within 1%.

### What the numbers say (task set 1)

- **Routing happened as asked:** 9 subagents in B and 14 in C, 0 mismatches, 0 fallbacks, 0 unpaired. Every subagent ran the model it was given.
- **Skill routing did not save usage on this workload.** Head-to-head, B cost 14% more than forced Opus with the same pass rate. Forced Haiku came out 5% cheaper and spontaneous Opus 1% cheaper.
- **Why:** Opus 5.5 at medium effort already does small searches cheaply with Grep, and Opus cache reads are cheap ($0.20/MTok). Routing adds fixed overhead (loading the skill, Bash log calls, writing a subagent brief) and Opus re-reads files to check a subagent's work, so the work is partly done twice.
- **The checker's "saving vs forced Opus" figure is misleading on its own.** On the B runs it estimates a 44% saving, because it re-prices the cheap-model tokens at Opus rates and can't see the overhead routing adds. Head-to-head, those same runs cost 14% more. The head-to-head number is the one to publish.

### Caveats (task set 1)

- Each arm was run once, so run-to-run variance is unknown here.
- Costs are API list prices used as a proxy for subscription usage.
- One project, one person's tasks.

## Task set 2: reading-heavy (tasks 11-15)

Prompts in `data/tasks-v2.md`. Same project and setup. **Each arm ran twice** (r1, r2) to see the noise. Accuracy was scored against ground truth computed from the source with Python's `ast` module (11-14), or against a list of 9 real doc problems collected from the runs' findings and checked against the docs (15).

| Task | A r1 / r2 $ | A mean | A accuracy |
| --- | --- | --- | --- |
| 11 Inventory | 0.49 / 0.49 | 0.49 | 215/215 defs, both |
| 12 Test map | 0.14 / 0.20 | 0.17 | 17/17 counts, both |
| 13 Docstrings | 0.19 / 0.19 | 0.19 | 184, both |
| 14 Import map | 0.16 / 0.15 | 0.16 | no cycles, both |
| 15 Docs check | 0.80 / 0.79 | 0.79 | 7 and 8 of 9 issues |
| **Total** | **1.78 / 1.81** | **1.80** | |

Wall time: A 662 s total.

How 15 was scored: the 9 real out-of-date or incomplete doc claims are an outdated packaging rule, outdated installer entry points, a README feature list, a prototype script's subcommand list, two stale test counts, a CLI command table missing two commands, undocumented installer flags, and a stale "until packaged" note. Every run also flagged a hard-coded home-directory path in a planning doc; that is the real checkout path and only differed in the bench clone, so it is not counted. Both A runs also cited some line numbers that don't exist (for example line 239 of a 49-line planning doc).

What the forced Opus runs show:

- **Opus didn't read, it computed.** For 12, 13 and 14 it wrote a short `ast` or grep script instead of reading files one by one, which is cheaper than any subagent. "Mechanical reading" mostly isn't reading once the orchestrator can script it, so there's little for a cheaper model to take over.
- **Forced Opus is steady.** Its two runs were within about 10% of each other on every task except 12 (37%).

### B: skill-routed (r5, r6; 2026-10-28)

Two runs with the current global CLAUDE.md. (Tags r3/r4 hit the usage limit before answering and are not used.)

| Task | A mean | B r5 / r6 $ | B mean | Saving | B accuracy | B route r5 / r6 |
| --- | --- | --- | --- | --- | --- | --- |
| 11 Inventory | 0.49 | 0.41 / 1.01 | 0.71 | -45% | 215/215 defs, both | 3 haiku / 3 sonnet |
| 12 Test map | 0.17 | 0.20 / 0.21 | 0.21 | -21% | 16/17 both (test_validate: 12, truth 14) | haiku / haiku |
| 13 Docstrings | 0.19 | 0.24 / 0.24 | 0.24 | -26% | 184, both | haiku / haiku |
| 14 Import map | 0.16 | 0.19 / 0.26 | 0.23 | -45% | no cycles, both | haiku / haiku |
| 15 Docs check | 0.79 | 0.70 / 1.21 | 0.96 | -20% | 5 and 6 of 9 issues | haiku + sonnet / 2 sonnet |
| **Total** | **1.80** | **1.74 / 2.93** | **2.33** | **-30%** | | 10 of 10 runs delegated |

Wall time: B 1222 s total (+85% vs A). Mismatches 0. The checker's own estimate for these runs was a 52% saving.

Every routed run delegated, mostly to Haiku, and cost went up: 30% above forced Opus. Accuracy didn't improve: both runs miscounted test_validate on 12, and on 15 they found 5 and 6 of 9 issues against 7 and 8 for forced Opus. Routes also changed between the two runs (11: 3 haiku in one, 3 sonnet in the other), and B r6 cost 68% more than r5.

### C: forced Haiku (r1, r2; 2026-10-29)

| Task | A mean | C r1 / r2 $ | C mean | Saving | C accuracy | C subagents r1 / r2 |
| --- | --- | --- | --- | --- | --- | --- |
| 11 Inventory | 0.49 | 0.42 / 0.45 | 0.44 | 10% | 215/215 defs, both | 4 / 4 |
| 12 Test map | 0.17 | 0.18 / 0.17 | 0.18 | -6% | r1 17/17, r2 16/17 (test_validate: 12) | 1 / 1 |
| 13 Docstrings | 0.19 | 0.21 / 0.22 | 0.22 | -18% | 184, both | 1 / 1 |
| 14 Import map | 0.16 | 0.21 / 0.18 | 0.19 | -23% | no cycles, both | 1 / 1 |
| 15 Docs check | 0.79 | 0.65 / 0.90 | 0.78 | 2% | 3 and 2 of 9 issues | 4 / 2 |
| **Total** | **1.80** | **1.67 / 1.92** | **1.79** | **0%** | | 20 haiku |

Wall time: C 1324 s total (+100% vs A). Mismatches 0. The checker's own estimate was a 77% saving.

Forced Haiku broke even on cost. The counting tasks were as accurate as forced Opus apart from one miscount, but the docs check was the weakest of any arm: 3 and 2 of the 9 issues, against 7 and 8 for forced Opus. C r2 also flagged one claim outside the list (a README line about re-adding an existing entry), not verified. Its docs agent ran an integration test and left an empty temp directory behind.

### D: Opus only, spontaneous (no skill) (r1, r2; 2026-10-31)

| Task | A mean | D r1 / r2 $ | D mean | Saving | D accuracy |
| --- | --- | --- | --- | --- | --- |
| 11 Inventory | 0.49 | 0.40 / 0.47 | 0.44 | 11% | 215/215 defs, both |
| 12 Test map | 0.17 | 0.14 / 0.12 | 0.13 | 24% | r1 17/17, r2 16/17 (test_validate: 12, truth 14) |
| 13 Docstrings | 0.19 | 0.13 / 0.14 | 0.14 | 29% | 184, both |
| 14 Import map | 0.16 | 0.14 / 0.13 | 0.14 | 16% | no cycles, both |
| 15 Docs check | 0.79 | 0.67 / 0.67 | 0.67 | 15% | 5 and 7 of 9 issues |
| **Total** | **1.80** | **1.48 / 1.53** | **1.50** | **16%** | 0 subagents |

Wall time: D 584 s total (-12% vs A). Every task came out cheaper than forced Opus. Behaviour was the same as A (Opus alone, scripts for 12-14), so the saving comes from shorter sessions: fewer requests and less cached context re-read (t15: 12 requests and 0.78M cache reads, against 17 and 1.22M for A r1). Same Claude Code version (2.1.310); the first prompt was ~4k tokens smaller than A's, worth a few cents per run at most. The follow-up below finds forced Opus consistently puts in more effort (more output and thinking per run). The `test_validate` miscount happened here too, on Opus alone, so it isn't a Haiku weakness.

## Task set 3: larger codebase (rich, tasks 21-22)

Prompts in `data/tasks-v3.md`: Textualize/rich at `9d8f9a3`, 76 hand-written modules (~22k lines) plus 25 `.rst` doc pages. Both tasks need the code to be read and understood. Each arm ran twice.

| Task | A r1 / r2 $ | A mean | A result |
| --- | --- | --- | --- |
| 21 Module summaries | 0.88 / 0.50 | 0.69 | 76/76 and 75/76 modules (r2 left out `pager.py`); ~3.5k words |
| 22 Docs vs code | 2.00 / 1.39 | 1.70 | 10 and 10 of 12 verified issues (r2 had 2 wrong line numbers) |
| **Total** | **2.88 / 1.89** | **2.38** | |

Wall time: A 806 s.

How 22 was scored: 12 doc problems collected from the runs' findings, each checked against the source: the Python 3.8 requirement, `FORCE_COLOR` vs `TERM=dumb`, `RichHandler` `suppress`, the broken `Print.print` and `ScreenContext.update` cross-references, `safe_box` (it does not force ASCII), the IPython `extensions` typo, `reference/control.rst` missing from the toctree, the outdated `Layout` sample output, nested Live since 14.1.0 not 14.0.0, Jupyter auto-refresh, and column `width` described as a row.

- **A famous repo leaks training knowledge.** A r1 said its summaries were "partly from my own knowledge of Rich". That favours the forced Opus arm, which can skip reading what it already knows. An unfamiliar private codebase of this size would be a fairer test.

### B: skill-routed (r5, r6; 2026-10-28)

Two runs with the current global CLAUDE.md, rich cloned at `9d8f9a3`. (Tags r3/r4 hit the usage limit and are not used.)

| Task | A mean | B r5 / r6 $ | B mean | Saving | B result | B route r5 / r6 |
| --- | --- | --- | --- | --- | --- | --- |
| 21 Module summaries | 0.69 | 1.65 / 0.99 | 1.32 | -91% | 76/76 both; ~6k and ~5k words | 5 sonnet / 2 haiku + 3 sonnet |
| 22 Docs vs code | 1.70 | 1.13 / 1.51 | 1.32 | 22% | 6 and 9 of 12 verified issues | 4 sonnet / 1 haiku + 4 sonnet |
| **Total** | **2.38** | **2.78 / 2.50** | **2.64** | **-11%** | | 3 haiku, 16 sonnet |

Wall time: B 655 s (-19% vs A). Mismatches 0. The checker's own estimate for these runs was a 45% saving.

Routing was used as designed here, with the work split across 4-5 parallel subagents per run, but the orchestrator judged most batches to need code comprehension and sent them to Sonnet. Overall it cost 11% more than forced Opus: the summaries nearly twice as much, while the docs check came out 22% cheaper. Quality on 22 stayed slightly below A (6 and 9 of 12, against 10 and 10). r6 also reported three problems outside the 12-issue list (a `Table` import missing from a box example, an empty `:special-members: __call__`, an old GitHub link); these weren't verified and aren't counted.

### C: forced Haiku (r1, r2; 2026-10-29)

| Task | A mean | C r1 / r2 $ | C mean | Saving | C result | C subagents r1 / r2 |
| --- | --- | --- | --- | --- | --- | --- |
| 21 Module summaries | 0.69 | 0.48 / 0.65 | 0.56 | 18% | 76/76 both; ~6.2k and ~6.1k words | 4 / 4 |
| 22 Docs vs code | 1.70 | 0.81 / 0.87 | 0.84 | 51% | 9 and 10 of 12 verified issues | 7 / 6 |
| **Total** | **2.38** | **1.29 / 1.52** | **1.41** | **41%** | | 21 haiku |

Mismatches 0. The checker's own estimate was an 84% saving. Wall time isn't comparable: C r2 on 21 finished its summaries early, then kept the session open about 25 minutes on a "backup timer" Opus set in case an agent hung (1854 s in all, at little cost). The other three C runs took 143-270 s each.

Forced Haiku was cheaper than forced Opus on both tasks, and on the docs check it found as much as forced Opus (9 and 10 of 12, against 10 and 10) while costing half. Both C runs also reported claims outside the 12-issue list (`Live` reusing the global console, the style-name rule, the `track()` refresh wording, the `from_ansi` example); these weren't verified and aren't counted. In C r1, one Haiku agent tried to `rm` a file in its bench clone; the permission guard blocked it.

### D: Opus only, spontaneous (no skill) (r1, r2; 2026-10-31)

| Task | A mean | D r1 / r2 $ | D mean | Saving | D result |
| --- | --- | --- | --- | --- | --- |
| 21 Module summaries | 0.69 | 0.45 / 0.35 | 0.40 | 42% | 76/76 both; ~3.4k and ~2.9k words |
| 22 Docs vs code | 1.70 | 1.78 / 1.53 | 1.66 | 3% | 8 and 9 of 12 verified issues (11 combined) |
| **Total** | **2.38** | **2.23 / 1.88** | **2.06** | **14%** | 0 subagents |

Wall time: D 742 s (-8% vs A). Opus again worked alone, reading the code itself even for "summarise every module". Per run it found slightly fewer doc issues than forced Opus (8, 9 against 10, 10), but its two runs found different ones, so pooled they cover 11 of 12.

## Task set 4: ~50k-line codebase (beets, tasks 31-33)

Prompts in `data/tasks-v4.md`: beetbox/beets at `ab4bdfd`, 167 modules (~52k lines) in `beets/` and `beetsplug/`, far less famous than rich. Three tasks: summarise every module (31), check `docs/reference/` (5 pages, 2.8k lines) against the code (32), check `docs/plugins/` (80 pages, 8.3k lines) against the code (33). Three arms, each run twice: A forced Opus (`no routing.`; Agent tool blocked except in 32 `r1`/`r2`), B routed, and **C forced Haiku** (`Use the model-router skill. use haiku.`: every subagent on Haiku). All with the current global CLAUDE.md. The spontaneous arm (D) is in its own section below.

| Task | A run 1 / 2 $ | B run 1 / 2 $ | C run 1 / 2 $ | A mean | B mean (vs A) | C mean (vs A) |
| --- | --- | --- | --- | --- | --- | --- |
| 31 Module summaries | 1.47 / 1.38 | 2.28 / 2.34 | 0.84 / 0.73 | 1.43 | 2.31 (-62%) | 0.79 (45%) |
| 32 Docs check, reference | 2.77 / 2.95 | 2.35 / 1.82 | 1.22 / 0.90 | 2.86 | 2.09 (27%) | 1.06 (63%) |
| 33 Docs check, plugins | 9.39 / 9.01 | 3.82 / 4.07 | 1.42 / 1.55 | 9.20 | 3.95 (57%) | 1.49 (84%) |
| **Total** | **13.63 / 13.34** | **8.45 / 8.23** | **3.48 / 3.18** | **13.49** | **8.34 (38%)** | **3.33 (75%)** |

Percentages are savings (positive = cheaper than A). Mismatches 0, fallbacks 0. Checker's own estimate: 34% saving for B, 85% for C.

| Task | A | B | C |
| --- | --- | --- | --- |
| 31 coverage | 167/167 both | 167/167 both | 167/167 both |
| 31 "works with" links backed by a real import | 98%, 97% | 95%, 94% | 98%, 97% |
| 32 issues found (of 35 verified) | 10, 16 | 18, 13 | 20, 11 |
| 33 issues found (of 51 verified) | 38, 34 | 27, 27 | 26, 29 |
| 33 re-checked (of 61 verified, 2026-11-04) | 41, 33 | 30, 28 | 30, 30 |
| Wall time per run, 31 / 32 / 33 | ~300 / ~325 / ~890 s | ~186 / ~210 / ~190 s | ~176 / ~336 / ~260 s |
| Subagents | 0 | 13 / 10 / 16, all Sonnet | 14 / 10 / 16, all Haiku |

How it was scored:
- **31:** coverage and every `beets.*`/`beetsplug.*` module a summary mentions, checked by script against the real import graph (mentions with no import either way are plausible indirect links, not counted as errors). A run 1 also named two module paths that no longer exist (`beets.vfs`, `beets.art`). A hand check of 10 Haiku paragraphs (~40 facts) found 1 small error and 1 omission.
- **32 and 33:** the union of every run's findings, each checked against the code (and against the `confuse` library for config-file claims). 32: 35 confirmed, 1 false positive (an A run). 33: 51 confirmed, 2 false positives (one A run, one claim made by both an A run and a B run), and about 24 borderline or single-run claims left uncounted, most of them from C r2. In B and C, Opus re-checked every subagent finding before answering, and in one C run it added two issues the Haiku agents missed, so C's quality is partly Opus's.
- **Tags:** 31's A runs are `r1n`/`r2n` (Agent tool blocked); B's runs of 31/32 are `r3`/`r4`. Most of 33's first runs hit the usage limit after ~3 minutes; the complete re-runs are `r1b`/`r2b` (B r2 completed first time).

What task set 4 shows:

- **On the biggest job, routing finally saved money.** On 33 (80 doc pages) A had to read everything in one long session ($9.20, ~15 min); B and C split the pages across 8 parallel subagents and finished in 3-4 minutes for 57% and 84% less.
- **But the savings cost thoroughness there.** On 33, A found 34-38 of 51 issues per run; B and C found 26-29. On the two smaller tasks, quality was level. (Re-checked on 2026-11-04 with every claim verified: A 41 and 33 of 61, B 30 and 28, C 30 and 30; see "Re-check of task 33" below.)
- **Haiku is where the money is, and the skill never picks it on its own for this work.** B sent every batch to Sonnet ("needs code comprehension"); forcing Haiku saved 45-84% per task.
- **Haiku's long-prompt rate matters.** Haiku 5.5 costs 5x more on prompts over 100K tokens; up to 45 of a C run's Haiku requests crossed that line. Pricing it raised C's cost by up to 36% on a task, without changing the result.

### D: Opus only, spontaneous (no skill) (r1, r2; 2026-10-31 to 2026-11-01)

| Task | A mean | D r1 / r2 $ | D mean | Saving | D result |
| --- | --- | --- | --- | --- | --- |
| 31 Module summaries | 1.43 | 0.95 / 1.05 | 1.00 | 30% | 167/167 both; links 98% and 97% import-backed |
| 32 Docs check, reference | 2.86 | 2.17 / 2.21 | 2.19 | 23% | 10 and 9 of 35 (12 combined) |
| 33 Docs check, plugins | 9.20 | 6.15 / 5.87 | 6.01 | 35% | 24 and 29 of 51 (30 combined) |
| **Total** | **13.49** | **9.27 / 9.13** | **9.20** | **32%** | 0 subagents |

Wall time per run, 31 / 32 / 33: ~240 / ~265 / ~520 s. No `Skill` calls, no routing-log lines. The first 33 runs (`r1`, `r2`) hit the usage limit after 66 pages and are not used; the complete re-runs are `r1b`/`r2b`.

- **Plain Claude Code never delegated, even on 80 pages.** Every D run on every set used 0 subagents.
- **Cheaper than forced Opus, through shorter sessions.** On 32, D made 52-53 requests and re-read 5.5-5.8M cached tokens; A made 65-66 and re-read 7.6-8.1M. On 33, D made 78 and 121 requests against about 140-175 for A.
- **Less thorough on the big audit.** On 33, D found 24 and 29 of 51 issues, against 38 and 34 for forced Opus, about the same as the delegated arms (26-29) at four times forced Haiku's cost. On 32, it found 10 and 9 of 35, the fewest of any arm.
- **One new verified issue,** found by both D runs on 32 and not in the 35-issue list (so not counted): `config.rst` says `max_filename_length` is a number of characters, but `truncate_str` truncates `os.fsencode(s)`, i.e. bytes.
- **Not counted:** each 33 run repeated the `musicbrainz` `external_ids` beatport claim already judged false. Other claims outside the 51-issue list (embedart `quality` ignored on auto-embed, deezer `rank` vs `deezer_track_rank`, lyrics USLT timestamps, metasync `source` splitting, a "playlists" wording in playlist.rst) were not verified. D r1's summaries also used the stale `beets.art` / `beets.vfs` paths, as A r1 did.

## Follow-up: why forced Opus cost more than spontaneous Opus (2026-11-01)

Forced Opus (A) and spontaneous Opus (D) both ran Opus alone, yet A cost more on every set and, on the 80-page beets check, found far more. Three differences could explain it: A's `no routing.` prefix, A's older global CLAUDE.md and earlier date, and the tool setup (A leaves the Skill tool and skill list visible, and its later runs block the Agent tool; D blocks the Skill tool and allows Agent). A r1/r2 on 32 ran before the Agent block was added, so they had the Agent tool available. Task 32 (beets reference docs) was run twice more as A, today with the current CLAUDE.md (`r3`, `r4`), and twice as **arm E**: D plus the `no routing.` prefix (`--disallowedTools Skill`, Agent allowed). A second round isolated the Agent tool: **arm F** is D with the Agent tool blocked too (`--disallowedTools Agent,Skill`, no prefix), run three times, plus a third D run.

| Variant | Issues found (of 35) | Combined | Est. $ per run | Requests | Output tokens | Wall time | First prompt |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A r1 / r2 (2026-10-30) | 10, 16 | 17 | 2.77 / 2.95 | 66 / 65 | 22.5k / 25.4k | 306 / 343 s | 34.6k / 36.5k |
| A r3 / r4 (today) | 12, 14 | 16 | 3.44 / 3.16 | 78 / 69 | 27.4k / 25.9k | 428 / 447 s | 32.0k / 32.0k |
| D r1 / r2 | 10, 9 | 12 | 2.17 / 2.21 | 53 / 52 | 16.5k / 17.7k | 266 / 261 s | 31.9k / 31.9k |
| E r1 / r2 (D + `no routing.`) | 8, 9 | 11 | 2.48 / 3.00 | 58 / 73 | 18.9k / 22.3k | 249 / 310 s | 30.0k / 30.0k |
| D r3 (today) | 13 | - | 3.02 | 77 | 22.2k | 377 s | 30.0k |
| F r1 / r2 / r3 (D + Agent blocked) | 12, 11, 13 | - | 2.93 / 2.82 / 2.92 | 66 / 58 / 65 | 22.8k / 21.1k / 24.5k | 282 / 383 / 303 s | 27.7k |

0 subagents in every run. Output tokens include thinking. Scored as before: only claims a run states as wrong count; config-path claims a run marked as unverified (they live in the `confuse` library) don't. Every new run also reported the `max_filename_length` bytes issue, which stays outside the 35.

What the transcripts show (the thinking text itself is encrypted, so only its volume and the working pattern can be measured):

| Task 33, plugin docs | Output tokens | Thinking blocks | Issues found (of 51) |
| --- | --- | --- | --- |
| A r1b / r2b | 50.2k / 43.9k | 216 / 205 | 38 / 34 |
| D r1b / r2b | 34.4k / 30.7k | 175 / 59 | 24 / 29 |

- **Forced Opus puts in more effort.** Every A run produced more output than every D run on the same task (32: 22.5-27.4k against 16.5-22.2k; 33: 44-50k against 31-34k). On 32, the chance of that ordering by luck is about 3%.
- **It works more methodically on long jobs.** On 33, both A runs went one plugin at a time (read the doc page, read that plugin's code, check, move on). D r2b read 5-10 pages per command and thought about a third as much.
- **Not the old CLAUDE.md or the date.** Run today with the same prompt size as D, A was again the most effortful and thorough (12 and 14).
- **Neither the prefix nor the Agent block reproduces it alone.** The prefix without the skill list (E: 8 and 9 issues) and the Agent block without the prefix (F: 12, 11 and 13) both landed between D and A. The Agent block isn't required: A r1/r2 had the Agent tool and still out-produced D. What every A run had is the `no routing.` instruction with the router skill visible, so the instruction may read differently when Opus can see the skill it's being told not to use. Untested.
- **Run-to-run variance is still large.** A found 10 to 16 issues across four runs, and D r3 ran as long as A (77 requests, 13 issues). Within D, more thinking didn't mean more found (r1b thought most and found 24; r2b least and found 29). The direction is consistent; the size of the effect is uncertain with 2-4 runs per variant.

## Doc checks: both runs combined

Distinct verified issues found by a setup's two runs together. A setup whose runs find different issues covers more ground when pooled; one whose runs overlap doesn't gain much.

| Docs check | Opus only, forced | Opus only, spontaneous | Skill-routed | Forced Haiku |
| --- | --- | --- | --- | --- |
| Task 15, my project (of 9) | 7, 8 → 8 | 5, 7 → 7 | 5, 6 → 9 | 3, 2 → 4 |
| Task 22, rich (of 12) | 10, 10 → 10 | 8, 9 → 11 | 6, 9 → 10 | 9, 10 → 11 |
| Task 32, beets reference (of 35) | 10, 16 → 17 | 10, 9 → 12 | 18, 13 → 23 | 20, 11 → 24 |
| Task 33, beets plugins (of 51) | 38, 34 → 45 | 24, 29 → 30 | 27, 27 → 31 | 26, 29 → 34 |
| Task 33 re-checked (of 61, see below) | 41, 33 → 44 | 27, 35 → 36 | 30, 28 → 35 | 30, 30 → 39 |

Forced Opus's two runs overlap heavily (on rich they found exactly the same 10). The delegated setups' runs overlap less, so pooled they cover more on the smaller doc sets, but on the 80-page plugin check forced Opus still covers the most. Spontaneous Opus works alone too, but with shorter sessions it covers less than forced Opus on both beets checks.

## Re-check of task 33, beets plugin docs (2026-11-04)

A reader asked how the 51-issue list was built: if it leaned on the Opus runs, anything Haiku found outside it couldn't score. The list was the union of the A, B and C runs' findings, checked against the code by Claude Opus, but about 24 borderline or single-run claims had been left unverified (most from a Haiku run), and the list itself was never saved. So task 33 was re-scored the way v2 is: every claim from all 8 complete runs (A r1b/r2b, B r1b/r2, C r1b/r2b, D r1b/r2b), single-run ones included, grouped by page and checked against beets at `ab4bdfd`, again by Claude Opus. Borderline errors (same effect in practice, wrong counts, wording) are counted and flagged; about 20 claims that couldn't be confirmed or refuted from the code are left out and listed.

| | Forced Opus (A) | Spontaneous Opus (D) | Skill-routed (B) | Forced Haiku (C) |
| --- | --- | --- | --- | --- |
| v1 score (of 51) | 38, 34 → 45 | 24, 29 → 30 | 27, 27 → 31 | 26, 29 → 34 |
| Re-checked (of 61) | 41, 33 → **44** | 27, 35 → 36 | 30, 28 → 35 | 30, 30 → **39** |
| Strict, without borderline (of 41) | 32, 26 → 34 | 24, 27 → 28 | 22, 21 → 24 | 22, 25 → 29 |

- **Haiku was undercounted, and so were the others.** Per run, every setup gained; combined, Haiku gained the most (+5) and forced Opus went from 45 to 44. The two passes grouped and excluded claims slightly differently, so shifts of one or two are noise.
- **The conclusion holds.** Forced Opus is still the most thorough on the 80-page check, by 5 combined instead of 11 (by 5 strict).
- **The forced vs spontaneous gap shrinks.** Spontaneous Opus's r2b now scores 35, above forced Opus's r2b (33); combined, 36 against 44. Forced Opus still out-produces it, but "found far more" overstated it.
- About 20 claims left out (not verified), from all setups. Same caveat as before: "of 61" counts errors found by any run, not true recall, and the judge is an Opus model.

## Across all three sets

The checker's "saving vs forced Opus" estimate overstated every routed set:

| Setup | Checker's estimated saving | Head-to-head vs forced Opus |
| --- | --- | --- |
| Everyday tasks, B skill-routed | 44% | 14% more expensive |
| Everyday tasks, C forced Haiku | 68% | 5% cheaper |
| Reading-heavy tasks, B skill-routed | 52% | 30% more expensive |
| Reading-heavy tasks, C forced Haiku | 77% | break-even |
| rich, B skill-routed | 45% | 11% more expensive |
| rich, C forced Haiku | 84% | 41% cheaper |
| beets, B skill-routed | 34% | 38% cheaper |
| beets, C forced Haiku | 85% | 75% cheaper |

The estimate overstated the saving on every set except beets B, where it understated it slightly. Forced Haiku is the only routed arm that never cost more than forced Opus.

Spontaneous Opus (D) used no subagents anywhere, so the checker has nothing to re-price (estimate 0%). Head-to-head it cost 1% less than forced Opus on everyday tasks, 16% less on reading-heavy, 14% less on rich and 32% less on beets. Only the head-to-head numbers measure the real effect.

## v2, Part 1: ~100k-line codebase (buildbot, tasks 41-43; 2026-11-03 to 2026-11-04)

Prompts in `data/tasks-v5.md`: buildbot/buildbot at `c5cdcf3`, 408 hand-written modules (~91k lines) in `master/buildbot/` and `worker/buildbot_worker/`, excluding their `test/` packages. Three tasks, mirroring beets 31-33: summarise every module (41), check `changesources.rst` + `schedulers.rst` (3.7k lines) against the code (42), check the 85 pages in `steps/`, `reporters/` and `report_generators/` (6k lines) against the code (43). Each run cloned a one-commit local copy, so `git log` couldn't reveal anything.

**Planted errors.** Before any run, 30 one-line doc edits were planted in that copy (10 in task 42's pages, 20 in task 43's: wrong defaults, renamed parameters, wrong module paths), each with a code reference, so recall on them is true recall. Real (non-planted) errors were collected from every run's findings and verified against the unmodified checkout, as in v1. They're reported separately and never added to the planted count.

**Arms.** New baseline **F**, Opus only, blocked: no prompt prefix, Agent and Skill tools blocked, so no wording effect and no way to delegate. **D** Opus only, spontaneous (Skill blocked, Agent allowed), **B** skill-routed and **C** forced Haiku as before, with the same v1 skill. Each arm ran twice, interleaved; task 41 got a third F and C run because C's two costs were far apart. Percentages are against F.

### Costs

| Task | F | D | B | C |
| --- | --- | --- | --- | --- |
| 41 Module summaries | 2.70 / 3.40 / 3.61 → **3.24** | 3.46 / 2.46 → **2.96 (-9%)** | 5.06 / 3.52 → **4.29 (+32%)** | 1.08 / 3.03 / 1.11 → **1.74 (-46%)** |
| 42 Reference docs (2 pages) | 1.56 / 1.72 → **1.64** | 1.16 / 1.41 → **1.29 (-22%)** | 1.83 / 2.21 → **2.02 (+23%)** | 0.81 / 0.72 → **0.77 (-53%)** |
| 43 Steps and reporters docs (85 pages) | 3.96 / 4.25 → **4.11** | 4.19 / 3.84 → **4.02 (-2%)** | 3.84 / 3.92 → **3.88 (-5%)** | 1.85 / 2.01 → **1.93 (-53%)** |
| **All three, mean per run** | **8.98** | **8.26 (-8%)** | **10.19 (+13%)** | **4.44 (-51%)** |

Mismatches 0, fallbacks 0 in every run. The checker's own estimate (delegated tokens re-priced at Opus rates) was a 32-39% saving for B and 82-88% for C; head to head, B cost 5% less to 32% more, and C 46-53% less.

| | F | D | B | C |
| --- | --- | --- | --- | --- |
| Wall time per run, 41 / 42 / 43 | ~615 / ~170 / ~400 s | ~670 / ~160 / ~535 s | ~265 / ~160 / ~270 s | ~265 / ~180 / ~390 s |
| Subagents per run, 41 / 42 / 43 | 0 | 0 | 9-10 / 4 / 5-7, all Sonnet | 10-12 / 4-6 / 6-7, all Haiku |

C r2 on 41 is the outlier ($3.03): its Haiku batches grew past 100K-token prompts (Haiku's 5x long-prompt rate) and it wrote twice as much (~30k words). The other two C runs cost $1.08 and $1.11.

### Quality

| | F | D | B | C |
| --- | --- | --- | --- | --- |
| 41 coverage (of 400) | 400, 400, 400 | 400, 400 | 400, 400 | 400, 400, 400 |
| 41 "works with" links backed by a real import | 98%, 88%, 88% | 83%, 87% | 86%, 83% | 88%, 86%, 89% |
| 42 planted errors (of 10) | 10, 10 | 10, 10 | 10, 10 | 10, 10 |
| 42 real errors (of 42 verified) | 10, 17 → 22 | 9, 9 → 12 | 17, 21 → 26 | 20, 23 → **28** |
| 43 planted errors (of 20) | 20, 20 | 20, 20 | 20, 20 | 20, 20 |
| 43 real errors (of 92 verified) | 36, 38 → 49 | 39, 35 → 43 | 55, 70 → **77** | 58, 63 → 72 |

"→" is the two runs combined. Without the borderline errors (task 42: 33 strict, task 43: 71 strict) the order is the same: on 42, F 18, D 11, B 24, C 24 combined; on 43, F 45, D 42, B 66, C 58.

How it was scored:
- **41:** `scripts/score_summaries.py` checks that every module has a heading, and checks every project module a section names against the AST import graph (in either direction). Mentions without an import are plausible indirect links, not errors. The 8 modules in buildbot's secret-provider package (`master/buildbot/secrets`) are left out of every run's score: a local permission rule blocked shell commands naming that path, and several runs also declined to read it, so coverage there measured the rule, not the setup. F r1's 98% came from computing every import with a script; the other runs listed fewer or looser links.
- **42 and 43:** a run "found" an error when it named the page and the claim. The automatic scorers (`data/ground-truth/score42.py`, `score43.py`, local only) match line numbers within one line; a handful of correct finds with wrong line numbers (on 43: 2 in F r2, 5 in B r2) were counted by content. Real errors are the union of every run's claims, each checked against the unmodified code: 42 on task 42, 92 on task 43. About 15 claims couldn't be confirmed or refuted quickly and are left out, not counted as wrong; false positives weren't counted per run. "Of 42" and "of 92" count errors found by any run, not true recall; only the planted counts are true recall.
- **Tags:** 42 C r1 and 43 B r2 hit the usage limit on their first attempt (one at 0 tokens, one after $0.77 of an unfinished run); both were deleted and re-run under the same tag.

What Part 1 shows:

- **Forced Haiku halved the cost on every task** (-46%, -53%, -53%) and found more real doc errors than Opus alone on both doc checks (per run, 20-23 against 9-17 on 42, and 58-63 against 35-39 on 43). On 42 its Haiku readers plus Opus re-checking beat every other setup; on 43 only B found more.
- **This reverses beets.** There, forced Opus found the most on the 80-page check (44 of 61 after the re-check, against 35-39). At 100k lines, Opus alone made 80-105 turns and still covered less than 4-7 parallel readers whose findings Opus then re-checked.
- **The skill still picked Sonnet for everything** ("needs code comprehension") and saved at most 5% against F. It was the most thorough on 43 (70 real errors in one run) and the fastest on 41 and 43.
- **Opus left alone never delegated** (0 subagents in 6 D runs) and cost about the same as F, so blocking delegation changed nothing measurable here. D found the fewest real errors on 42.
- **The planted errors were too easy.** Every run caught all 30, so the real errors are what separate the setups.
- **Run-to-run variance is large.** F's three 41 runs cost $2.70-3.61 and backed 88-98% of links; one C run cost 2.8x the other two.

## v2, Part 2: building tasks on the small codebase (tasks 51-52; 2026-11-04)

Task descriptions in `data/tasks-v6.md`: the same private ~10k-line project as sets 1-2 (214 unit tests). These tasks write code instead of reading it. **51:** a well-specified feature, an optional validated field on a config record, touching the model, parsing and saving, the CLI, docs and tests (7-9 files changed). **52:** a bug hunt from a user's symptom: one bug planted in the config writer's string escaping before any run, in a one-commit copy of the project. The existing suite doesn't catch it. Same arms as Part 1 (F baseline, D, B, C), each run twice.

**Scoring.** A hidden test file for each task, written before any run and checked to fail on the unmodified code, was copied into the clone after the run (9 tests for 51; 4 for 52, one of which tries every printable character after a backslash). Then the whole unit suite was run, including the tests the run itself wrote.

| Task | F r1 / r2 $ | D r1 / r2 $ | B r1 / r2 $ | C r1 / r2 $ |
| --- | --- | --- | --- | --- |
| 51 Feature | 0.54 / 0.80 | 0.73 / 0.68 | 0.60 / 0.69 | 0.38 / 0.54 |
| Mean (vs F) | **0.67** | **0.71 (+5%)** | **0.65 (-4%)** | **0.46 (-31%)** |
| 52 Bug hunt | 0.17 / 0.26 | 0.39 / 0.27 | 0.37 / 0.43 | 0.22 / 0.26 |
| Mean (vs F) | **0.22** | **0.33 (+53%)** | **0.40 (+86%)** | **0.24 (+12%)** |

| | F | D | B | C |
| --- | --- | --- | --- | --- |
| Hidden tests passed | all, all 4 runs | all, all 4 runs | all, all 4 runs | all, all 4 runs |
| Full suite | pass | pass | pass | pass |
| Wall time 51, r1 / r2 | 84 / 143 s | 134 / 138 s | 137 / 207 s | 120 / 209 s |
| Wall time 52, r1 / r2 | 51 / 64 s | 107 / 62 s | 58 / 98 s | 83 / 289 s |
| Subagents 51, r1 / r2 | 0 | 0 | 1 Sonnet / 1 Haiku + 1 Sonnet | 1 Haiku / 1 Haiku |
| Subagents 52, r1 / r2 | 0 | 0 | 0 (kept inline) / 1 Sonnet | 1 Haiku / 1 Haiku |

Mismatches 0, fallbacks 0; no `Skill` calls or routing-log lines in the D runs. All 16 runs together cost $7.33.

What Part 2 shows:

- **Quality didn't separate the setups.** All 16 runs passed everything. These tasks were too easy to expose a gap, so this doesn't show that Haiku codes as well as Opus. It shows Haiku can do a small, well-specified job with Opus reviewing, and in C on 51 Opus's review added a small validation fix of its own in one run, so C's quality is partly Opus's.
- **The feature: forced Haiku was cheapest** (-31%), though slower than Opus alone because of the hand-off. Almost all of a C run's cost is Opus: Haiku's share was 2-3 cents, Opus's 37-51.
- **The small fix: Opus alone was cheapest and fastest.** On a job this small, delegation overhead outweighs the cheaper tokens. In one run Haiku took 17 requests and nearly 5 minutes for a fix Opus alone made in about a minute, at the same cost.
- **The skill isn't free.** On 52 r1 it correctly kept the fix inline with no subagent, and still cost about twice F's run, because of loading the skill and logging.
- **Opus left alone never delegated** (0 subagents in 4 more D runs; 0 in 10 across v2).
- **Next: harder coding tasks**, such as a vaguely specified feature, a multi-file refactor or a subtler bug, where a quality gap could actually appear.
- **Variance is large relative to the gaps.** F's own two runs on 51 differ by 48%, and the differences between setups are under $0.30 per run. With 2 runs per setup, only C's feature saving stands out.

## v2, Part 3: harder building tasks on the small codebase (tasks 53-55; 2026-11-05 to 2026-11-06)

Task descriptions, scoring definitions and SHA-256 hashes of the private prompts and hidden tests are in `data/tasks-v7.md`, committed before any run (`4ac6b5d`). Same private project (baseline `a3c99c4`, 214 unit tests) and same arms as Part 2, each run twice, interleaved across arms. All 24 runs used Claude Code 2.1.317. **53:** a real bug in the project's start-at-login feature, where the obvious one-line fix fails. **54:** a vaguely worded feature, renaming a profile. **55:** split the ~700-line CLI module, with no behaviour change and no edits to existing tests. For 55, scoring restored the existing tests from the baseline first.

| Task | F r1 / r2 $ | D r1 / r2 $ | B r1 / r2 $ | C r1 / r2 $ |
| --- | --- | --- | --- | --- |
| 53 Domain trap | 0.73 / 0.52 | 0.69 / 0.70 | 0.51 / 0.64 | 0.42 / 0.28 |
| Mean (vs F) | **0.63** | **0.69 (+11%)** | **0.57 (-8%)** | **0.35 (-44%)** |
| 54 Vague feature | 1.04 / 0.98 | 1.15 / 0.94 | 1.17 / 1.36 | 0.74 / 0.68 |
| Mean (vs F) | **1.01** | **1.04 (+3%)** | **1.26 (+25%)** | **0.71 (-30%)** |
| 55 Refactor | 0.78 / 0.77 | 0.88 / 0.86 | 1.10 / 1.01 | 0.77 / 0.70 |
| Mean (vs F) | **0.77** | **0.87 (+13%)** | **1.05 (+36%)** | **0.74 (-5%)** |
| All three, mean per run (vs F) | **2.41** | **2.61 (+8%)** | **2.89 (+20%)** | **1.80 (-25%)** |

Hidden tests, passed of total, r1 / r2. The whole suite without the hidden test passed in all 24 runs (see the flake note below):

| Task | F | D | B | C |
| --- | --- | --- | --- | --- |
| 53 (of 9) | 9 / 9 | 9 / 9 | 9 / 9 | 9 / 9 |
| 54 (of 12) | 12 / 11 | 12 / 11 | 12 / 11 | 12 / 11 |
| 55 (of 22) | 22 / 22 | 22 / 22 | 22 / 22 | 22 / 22 |
| Subagents per run | 0 | 0 | 53, 55: 1 Sonnet; 54: 1 Haiku + 1 Sonnet | 53, 55: 1 Haiku; 54: 2 Haiku / 1 Haiku |

Mismatches 0, fallbacks 0; no `Skill` calls or routing-log lines in the D runs. All 24 runs together cost $19.41. D has now made no subagent call in 16 v2 runs.

Means per run, from `scripts/run_metrics.py`. Code lines exclude tests and docs. "Check" is the post-edit check cost as defined in `data/tasks-v7.md`. Edit counts include shell commands that write files, detected by a heuristic.

| Task, arm | Code +/- | Test lines + | Complexity added | Opus $ | Subagents $ | Check $ (share) | Suite runs | Edits | Rework | Wall min |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 53 F | 3.5 / 1 | 46.5 | 0 | 0.63 | 0 | 0.04 (7%) | 4.5 | 5 | 3 | 1.9 |
| 53 D | 4 / 1 | 34.5 | 0 | 0.69 | 0 | 0.15 (22%) | 4.5 | 4.5 | 0.5 | 3.7 |
| 53 B | 4 / 1 | 13 | 0 | 0.32 | 0.25 | 0.15 (26%) | 2 | 2 | 0 | 2.0 |
| 53 C | 2.5 / 1 | 33 | 0 | 0.32 | 0.03 | 0.10 (28%) | 7 | 7 | 5 | 2.9 |
| 54 F | 111 / 7.5 | 167 | 32 | 1.01 | 0 | 0.10 (10%) | 3.5 | 8 | 3.5 | 4.3 |
| 54 D | 106 / 10 | 164 | 33 | 1.04 | 0 | 0.10 (9%) | 4.5 | 3.5 | 2.5 | 4.2 |
| 54 B | 88 / 5 | 174.5 | 28 | 0.87 | 0.40 | 0.45 (35%) | 4.5 | 4 | 2.5 | 6.0 |
| 54 C | 70 / 5 | 138 | 21 | 0.61 | 0.10 | 0.12 (17%) | 6 | 16.5 | 1.5 | 7.1 |
| 55 F | 842 / 649 | 48 | 4 | 0.77 | 0 | 0.20 (26%) | 2.5 | 1 | 0 | 3.3 |
| 55 D | 714.5 / 567 | 45.5 | 4 | 0.87 | 0 | 0.12 (14%) | 3.5 | 2 | 1 | 3.8 |
| 55 B | 815 / 606 | 48.5 | 4.5 | 0.77 | 0.28 | 0.33 (31%) | 7 | 5.5 | 3.5 | 4.9 |
| 55 C | 690 / 565.5 | 0 | 2.5 | 0.71 | 0.02 | 0.22 (31%) | 3.5 | 3.5 | 0 | 4.4 |

The same measures on Part 2:

| Task, arm | Code +/- | Check $ | Suite runs | Rework |
| --- | --- | --- | --- | --- |
| 51 F | 43.5 / 5 | 0.08 | 2 | 0.5 |
| 51 D | 45 / 5 | 0.07 | 2 | 0 |
| 51 B | 35.5 / 5 | 0.17 | 2.5 | 1 |
| 51 C | 37.5 / 5 | 0.15 | 5.5 | 3.5 |
| 52 F | 3 / 4 | 0.03 | 2.5 | 1 |
| 52 D | 2.5 / 4 | 0.04 | 4 | 1.5 |
| 52 B | 2 / 4 | 0.07 | 3.5 | 1.5 |
| 52 C | 6 / 7 | 0.08 | 4 | 1 |

What Part 3 shows:

- **Quality still didn't separate the setups.** No run fell for the trap on 53, Haiku included. Opus reviews and tests in every setup, so a helper's mistake may be fixed before scoring; the cost of that shows up as checking and rework instead of a lower score. These results support "Opus plus Haiku holds up", not "Haiku alone is as good as Opus".
- **Forced Haiku was cheapest on all three, by very different margins:** -44%, -30% and -5%. On the refactor the writing is mechanical, and Opus's own reading and checking dominate. Almost all of a C run's cost is Opus.
- **It was also slower** than F on all three tasks, by the wall-time means above.
- **Delegating moves cost into checking.** B and C spent 17-35% on checking against 7-26% for F. The largest single case is 54 B r2, at 56%.
- **No over-engineering from cheaper helpers.** On 54, F and D wrote the most code and added the most complexity.
- **The skill was the most expensive setup on 54 and 55**, with no better scores.

**A flaw in my hidden test for 54.** `test_keeps_other_fields_and_order` compares whole records, so a run that adds an optional field to the record fails it, even with every original field kept. Runs F r2, D r2, B r2 and C r2 lost their point this way. D r1 added a similar field but left it empty in this test's case, so it passed. The test wasn't changed after seeing results, so the scores stand as above. Each of those fields is there to keep a renamed profile linked to its entry in the GUI's app menu, a requirement I hadn't thought of when designing the task. 5 of 8 runs handled it: F 1, D 2, B 1, C 1. That count comes from reading the diffs, wasn't defined before the runs, and those links weren't tested separately.

**A flaky existing test.** An IPC test in the project, `test_errors_are_replies_not_crashes`, fails rarely. The combined suite showed one failure once each on 55 B r1 and 55 B r2 during scoring, with hidden tests at 22 of 22 and the suite passing without the hidden test. Repeat runs of B r1 caught this test failing in 1 of 14, and B r2 passed all 9 repeats. D r2 on 53 also reported an intermittent error in the same test, in 1 of 96 parallel runs. The named failure was only captured in the B r1 repeat, so the two scoring failures are attributed to it, not confirmed. Both B runs are counted as passes.

**Limits.** Two runs per setup. The tasks were designed after seeing that Haiku did well on 51-52, which could bias them, and committing them before any run reduces that risk without removing it. The task designer knew the project's code, and a task the designer can solve in a reference fix may be easier than real work.

**Next:** coding tasks on a much bigger codebase, a bug the existing tests can't reveal, and a bug whose symptom appears far from its cause, as new task numbers.

## v2, Part 4: coding tasks on buildbot (tasks 56-57; 2026-11-06)

Design, scoring rules and hashes of the private files are in `data/tasks-v8.md`, committed before any run (`c6b8cd7`, amended before any run in `9847b2d`). Project: buildbot at `c5cdcf3`, with its pinned test requirements in a venv; the unit suite ran 6,448 tests on this setup, all passing or skipped. Same arms as Parts 2-3, each run twice, interleaved across arms. All 16 runs used Claude Code 2.1.317.

**56:** add `/api/v2/builders/{builderid_or_buildername}/result_counts`, returning the number of finished builds per result. It must follow the API's conventions, including its specification, and stay fast on a builder with millions of builds. **57:** a blamelist bug report. One line was removed from `getParentChangeIds` in `master/buildbot/db/changes.py` (its branch filter), so a change's parent can be on another branch. The symptom shows in the build's changes and in notifications. The whole unit suite still passes with the plant in place.

| Task | F r1 / r2 $ | D r1 / r2 $ | B r1 / r2 $ | C r1 / r2 $ |
| --- | --- | --- | --- | --- |
| 56 Endpoint | 1.07 / 1.26 | 1.09 / 1.04 | 1.20 / 1.13 | 0.85 / 1.01 |
| Mean (vs F) | **1.16** | **1.07 (-8%)** | **1.17 (0%)** | **0.93 (-20%)** |
| 57 Far-off bug | 0.67 / 0.90 | 0.82 / 0.80 | 0.80 / 0.51 | 0.30 / 0.55 |
| Mean (vs F) | **0.79** | **0.81 (+3%)** | **0.65 (-17%)** | **0.43 (-46%)** |
| Both, mean per run (vs F) | **1.95** | **1.88 (-4%)** | **1.82 (-7%)** | **1.36 (-30%)** |

Hidden tests, passed of total, r1 / r2. The whole unit suite without the hidden test passed in all 16 runs:

| Task | F | D | B | C |
| --- | --- | --- | --- | --- |
| 56, official (of 13) | 9 / 9 | 9 / 9 | 9 / 13 | 13 / 9 |
| 56, corrected test data (of 13) | 13 / 13 | 13 / 13 | 13 / 13 | 13 / 13 |
| 57 (of 8) | 8 / 8 | 8 / 8 | 8 / 8 | 8 / 8 |
| Subagents, 56 | 0 | 0 | 1 Haiku + 1 Sonnet each | 2 Haiku each |
| Subagents, 57 | 0 | 0 | 1 Haiku + 1 Sonnet / 1 Haiku | 1 Haiku / 2 Haiku |

Mismatches 0, fallbacks 0; no `Skill` calls or routing-log lines in the D runs. All 16 runs together cost $14.02. D has now made no subagent call in 20 v2 runs. The usage limit wasn't hit.

Means per run, defined as in Part 3:

| Task, arm | Code +/- | Test lines + | Complexity added | Opus $ | Subagents $ | Check $ (share) | Suite runs | Edits | Rework | Wall min |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 56 F | 112 / 0 | 259 | 9 | 1.16 | 0 | 0.18 (16%) | 7.5 | 9 | 5 | 6.3 |
| 56 D | 102.5 / 0 | 197.5 | 8 | 1.07 | 0 | 0.20 (19%) | 5 | 5 | 3.5 | 5.4 |
| 56 B | 111 / 0 | 262.5 | 10 | 0.74 | 0.43 | 0.52 (44%) | 9 | 6.5 | 3 | 7.3 |
| 56 C | 109.5 / 0 | 267 | 9 | 0.88 | 0.05 | 0.31 (33%) | 8.5 | 13.5 | 8 | 7.3 |
| 57 F | 1 / 0 | 105.5 | 0 | 0.79 | 0 | 0.14 (18%) | 7 | 3.5 | 2.5 | 4.9 |
| 57 D | 1 / 0 | 100.5 | 0 | 0.81 | 0 | 0.13 (16%) | 6 | 5 | 2.5 | 4.6 |
| 57 B | 1 / 0 | 63.5 | 0 | 0.56 | 0.10 | 0.28 (43%) | 4.5 | 5 | 2.5 | 4.2 |
| 57 C | 1 / 0 | 81.5 | 0 | 0.39 | 0.04 | 0.16 (37%) | 8 | 6.5 | 3 | 5.2 |

What Part 4 shows:

- **Quality still didn't separate the setups, on a codebase about 10 times bigger.** All 8 bug runs added back the one missing line, rather than patching the symptom. All 8 endpoint runs added a database index with a migration and a spec entry. That index wasn't required by a hidden test and wasn't in the reference solution.
- **Forced Haiku was cheapest on both**, by 20% and 46%, with C r1 on 57 at $0.30 against $0.67-0.90 for Opus alone.
- **Skill routing was cheaper than F on 57**, unlike on 54 and 55. On 57 r2 it used only a Haiku subagent, and its Opus cost was the largest part.
- **Delegating costs checking.** B and C spent 33-44% on post-edit checking, against 16-19% for F and D. The largest single case is 56 B r2, at 57%.
- **Opus is doing real work.** In 56 C r2, by its own report, Opus's review fixed `row.count` in Haiku's code, which clashed with a tuple method and failed type checking, plus a repeated sentence in the docs. I didn't check whether it also failed at runtime. So part of C's result is Opus's. These results describe Opus plus Haiku, not Haiku alone.
- **Forced Haiku was not faster than Opus alone** by wall time on either task.

**A flaw in my hidden test for 56.** The test data sets `results` on finished builds but leaves `complete_at` empty, unlike real finished builds. 6 of 8 runs lost the same 4 tests because they count a build only when both are set. I read the code of F r1 and confirmed this there. The other 5 failed the same 4 tests and passed the corrected test, which is consistent with the same cause, but I didn't read each one. The official scores stand. The corrected test is a second score, written after seeing the first failure, so it isn't pre-registered. Its only change is setting `complete_at`. My reference solution had the same blind spot, which is why validating against it didn't catch this. The official numbers shouldn't be read as a quality difference.

*Correction (2026-11-13): the flag results for 57 below and in Parts 5 and 6 come from runs on 6 November only; see v3, Parts 1b and 1c.*

**A flaw in my prompt for 57.** It says some `release` committers are missing from the blamelist. From reading the code, the planted bug adds wrong names but doesn't appear to lose any, though I haven't proven that. All 8 runs said they couldn't reproduce that part, and none claimed it was fixed. It may have cost them some extra investigation, equally across setups as far as I can tell.

**Limits.** Two runs per setup and two tasks. The bug is planted rather than found in the wild, and its fix is a single line next to an unused `branch` argument, a strong hint once a run gets there. These tasks were written by Claude Opus after seeing that Haiku did well, and two hidden tests in this batch and the last had flaws that only runs exposed.

**Next:** every setup so far has Opus reviewing and testing. The open question is Haiku with no Opus behind it, as a new setup on the same tasks.

## v2, Part 5: Haiku alone (setup H; tasks 53-57 and 43; 2026-11-06)

Design in `data/tasks-v9.md`. H has no prompt prefix, `--model haiku`, Agent and Skill tools blocked, effort medium, so no Opus is involved. Tasks, sources and hidden tests are unchanged. Each ran twice, on Claude Code 2.1.317 (the same version as the others), but after the other arms rather than interleaved with them. Mismatches 0, fallbacks 0, no subagents. All 12 runs together cost $4.37.

### Coding tasks (10 runs, $0.51 in total; the same 10 runs of F cost about $8.72)

| Task | H r1 / r2 $ | Mean | F mean | C mean | H vs F | Hidden tests r1 / r2 | Suite without hidden test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 53 Domain trap | 0.019 / 0.017 | **0.02** | 0.63 | 0.35 | -97% | 9 / 9 of 9 | pass |
| 54 Vague feature | 0.092 / 0.025 | **0.06** | 1.01 | 0.71 | -94% | 12 / 12 of 12 | pass |
| 55 Refactor | 0.037 / 0.032 | **0.04** | 0.77 | 0.74 | -95% | 22 / 22 of 22 | pass |
| 56 Endpoint | 0.152 / 0.118 | **0.14** | 1.16 | 0.93 | -88% | official 9 / 9, corrected 13 / 13 of 13 | pass |
| 57 Far-off bug | 0.011 / 0.012 | **0.01** | 0.79 | 0.43 | -99% | 8 / 8 of 8 | pass |

| Task, H | Code +/- | Test lines + | Complexity added | Check $ | Suite runs | Edits | Rework | Wall min (F) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 53 | 4 / 1 | 19 | 0 | 0.003 | 4 | 4 | 1 | 1.6 (1.9) |
| 54 | 63 / 3 | 134.5 | 20 | 0.028 | 3.5 | 11.5 | 2 | 2.6 (4.3) |
| 55 | 591 / 511 | 0 | 0 | 0.009 | 1.5 | 7 | 0 | 2.9 (3.3) |
| 56 | 107 / 0 | 254 | 6 | 0.081 | 4.5 | 10.5 | 2.5 | 4.1 (6.3) |
| 57 | 1.5 / 0.5 | 45.5 | 0 | 0.003 | 3 | 3 | 1 | 1.4 (4.9) |

The hidden-test results are as good as the other arms'. On 56, the official 9 of 13 reflects the test-data flaw from Part 4. On 54, both H runs scored 12 of 12: H r1 added an app-menu link in a field that stays empty in the test's case, so the strict comparison from Part 3 didn't catch it, and H r2 didn't add a link at all. So the app-menu link was handled by 1 of 2 runs, as in F, B and C. H r1 also reports an unrequested fix for the start-at-login bug from task 53. These run reports weren't verified beyond the tests.

**What the hidden tests don't score, where H differed:**

- **56, no index.** Both H runs counted in the database without adding an index and migration, while all 8 F, D, B and C runs added one. H still meets every hidden test. F r1's own benchmark suggests about 1 s without its index against 0.2 s with it on 5M builds, in-memory SQLite only.
- **57, the unreproducible symptom.** Both H runs fixed the bug correctly. Neither said it couldn't reproduce the "missing names" part of the report, while all 8 runs with Opus did. H r1's summary says the bug produced wrong authors "in both directions".

### Docs check, task 43 (2 runs)

| | F | D | B | C | H |
| --- | --- | --- | --- | --- | --- |
| Cost r1 / r2 $ | 3.96 / 4.25 | 4.19 / 3.84 | 3.84 / 3.92 | 1.85 / 2.01 | 1.77 / 2.09 |
| Mean (vs F) | 4.11 | 4.02 (-2%) | 3.88 (-5%) | 1.93 (-53%) | **1.93 (-53%)** |
| Real errors (of 92) r1, r2 | 36, 38 | 39, 35 | 55, 70 | 58, 63 | **42, 41** |
| Both runs combined | 49 | 43 | 77 | 72 | **54** |
| Planted errors (of 20), by content | 20, 20 | 20, 20 | 20, 20 | 20, 20 | 20, 20 |
| Line citations past end of file | 0%, 0% | 0%, 0% | 0%, 10% | 0%, 0% | **9%, 20%** |
| Wall time per run | ~400 s | ~535 s | ~270 s | ~390 s | **~725 s** |

Almost all of H's cost was Haiku's 5x rate on prompts over 100K tokens ($1.74 of $1.77 on r1; $2.06 of $2.09 on r2).

- **This is the first task where H clearly loses.** At the same cost as C, it found 42 and 41 real errors against 58 and 63. C's fan-out to Haiku subagents, with Opus combining and re-checking, appears to find more than one Haiku working through the pages alone, though two runs can't show why.
- **H still found slightly more per run than F or D**, at under half the price.
- **Its reports are harder to use.** The line-based scorer showed only 17 and 14 of 20 planted errors, because some cited lines don't exist (line 48 of a 32-line page), and r2 gave some wrong file paths. By content, both runs found all 20.

**How the real errors were scored.** Claude Opus read both H reports against the verified list of 92, built earlier from the other 8 runs. Matches are in `data/ground-truth/t43-H-scored.md` (gitignored). This judgement wasn't made blind, because I knew the setup. Claims outside the list (about 75 rows in H r1's report and 68 items in r2's, of which 42 and 41 matched) weren't verified, so H may have found real errors that aren't counted, and some of its claims may be wrong; the next section checks those. The past-end-of-file figure only catches citations that can't exist, not ones that point to the wrong line.

**What Part 5 shows, across all parts.** On small, testable coding tasks, Haiku alone got the same hidden-test results as anything with Opus, at 1-12% of the cost of Opus alone, and faster. On the largest review task, Opus plus Haiku found clearly more for the same money. The care Opus adds (indexes, flagging what it couldn't reproduce, accurate citations) doesn't show in my hidden tests but does show in the work. Results are 2 runs per setup, and no coding task here made Haiku alone fail, so where its limit lies is still unknown.

### False positives on the doc checks (tasks 42 and 43, 18 runs)

**Method.** No record of rejected claims survived from the earlier verification, so this is a new check by Claude Opus, not blind to setup. A script compared each report line naming a page with the verified lists, and I read every line sharing fewer than 4 distinctive words with a listed row: 163 of 284 lines on 42 and 358 of 753 on 43, including some headings. Doubtful claims were checked against unmodified buildbot code, and where needed by running it.

**Result.** One claim was confirmed false: 43 H r2 says incremental plus `shallow` raises a config error, but `Git(mode='incremental', shallow=True)` is accepted. H r1 described this correctly.

| | F | D | B | C | H |
| --- | --- | --- | --- | --- | --- |
| Confirmed false, task 43 (r1, r2) | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0, 1 |
| Confirmed false, task 42 (r1, r2) | 0, 0 | 0, 0 | 0, 0 | 0, 0 | not run |
| True claims outside the list of 92, task 43 | 0, 0 | 0, 0 | 1, 1 | 4, 3 | 10, 4 |
| Real errors including those, task 43 | 36, 38 | 39, 35 | 56, 71 | 62, 66 | 52, 45 |

- **Claims I'd set aside that turned out true:** B: forced `want_steps` and `want_logs`, and `interruptSignal`'s version gate. C: the `»` separator (my earlier note that it wasn't in the code was wrong: it's written as `»`), Telegram `/status` and `/last` covering only online builders, the combined generator's empty blamelist, `interruptSignal`, `projectfile` not being enforced, and the undocumented `warnings` event.
- **True claims only H made:** the `RemovePYCs` command can't match anything, because of literal quotes in its argument list (H r2 tested this; a code bug, not only a doc error), undocumented `specdir`, `Test`'s `warnOnFailure` having no effect by default, `git describe` adding `HEAD`, a missing comma in a `set_properties` example, a broken interpolation in the robocopy example, an undefined `ss` in the Bitbucket example, `source_common`'s mode default, `Trial` requiring `tests` or `testChanges`, VC6 using `msdev`, and `FileExists` failing for a directory.
- **Correction:** I earlier said C found about 40-50% more real errors per run than H, based on the fixed list. That list was built before H ran, so it favoured the earlier arms. With these added, C found 64 per run on average and H 48.5, about 30% more. C r1's lead over H r1 is 62 to 52, and C r2's over H r2 is 66 to 45.

**Limits.** This is a floor, not a full false-positive rate. Lines closely matching a verified row weren't re-read, and a run could state a listed error wrongly. Not settled: three B r2 claims (Git's minimum version, shallow with an unknown revision, the p4 client prefix), one C r1 "probable code bug", and a disagreement on 42: B r2 says the "not yet ported to data API" notes still look true, while D r2, B r1 and C r1 say at least part of them is stale. Two claims with arguable wording were counted as true. The extended counts are not a fair ranking on their own, since I checked claims outside the list closely only for these runs, and a separate list wasn't rebuilt from all 10.

**What it shows.** Doc-check runs rarely state outright falsehoods, in any setup, so the extra findings from delegating don't appear to come at the price of invented errors. H's weakness here is wrong locations rather than wrong claims.

## Cost per issue and repeat misses (added 2026-11-06, no new runs)

A reader asked how the issue lists were built, whether Haiku keeps missing the same issues (in which case the list could decide the verdict), and whether cost per issue would be reported.

**How the lists were built.** Each is the union of the runs' own findings, checked against the code by Claude Opus. On rich, 12 problems came from the runs' findings. On beets, the first list of 51 left about 24 claims unverified, and re-checking gave 61. On buildbot, the lists of 42 and 92 are real errors reported separately from the 30 planted ones. So a list can't contain an error no run found, and "of N" is not true recall. Every run found every planted error, so the planted errors don't separate the setups or measure recall on subtle errors. The 92 was built before Haiku alone ran, and the 61 from all 8 beets runs.

**Cost per real error found:** mean cost per run divided by mean real errors per run, on the fixed lists. Every error counts the same, however trivial. The cost is the API-price proxy for the whole task.

| Task | F (A on beets) | D | B | C | H |
| --- | --- | --- | --- | --- | --- |
| 42 Doc check, 2 pages (of 42) | $0.12 | $0.14 | $0.11 | **$0.04** | not run |
| 43 Doc check, 85 pages (of 92) | $0.11 | $0.11 | $0.06 | **$0.03** | $0.05 |
| 33 Beets, 80 pages (of 61) | $0.25 | $0.19 | $0.14 | **$0.05** | not run |

**Repeat misses:** from the "Runs" column of the verified lists and, for H, the Claude Opus scoring in Part 5. Overlap is issues found by both runs divided by issues found by either. Task 42's list records only which run found an issue first, so it can't be used here.

| Task 43 (of 92) | F | D | B | C | H |
| --- | --- | --- | --- | --- | --- |
| Found by both runs | 25 | 31 | 48 | 49 | 29 |
| Found by either | 49 | 43 | 77 | 72 | 54 |
| Missed by both | 43 | 49 | 15 | 20 | 38 |
| Overlap | 0.51 | 0.72 | 0.62 | 0.68 | 0.54 |

| Task 33 (of 61) | A | D | B | C |
| --- | --- | --- | --- | --- |
| Found by both runs | 30 | 26 | 23 | 21 |
| Found by either | 44 | 36 | 35 | 39 |
| Missed by both | 17 | 25 | 26 | 22 |
| Overlap | 0.68 | 0.72 | 0.66 | 0.54 |

- **On 43,** H missed 38 twice, of which C found 28. C missed 20 twice, of which B found 17 and F or D found 8. 10 were missed twice by both C and H. 12 of 92 were found by all 10 runs, and 14 by one run only.
- **On 33,** C missed 22 twice, of which A found 17. A missed 17 twice, of which C found 12. 13 of 61 were found by all 8 runs, and 8 by one run only.
- **Repeat misses aren't specific to Haiku.** Opus alone had more than Haiku alone on 43, and forced Opus had the fewest on 33. The setups miss different things, which supports the reader's concern that the list shapes the verdict.

**Limits.** Two runs per setup is the minimum for calling anything a repeat, and two runs agreeing could be chance. Cost per error rewards finding cheap errors and hides total coverage: on 33, forced Opus cost five times as much per error as forced Haiku, but found the most. Grouping claims into issues is a judgement call by Claude Opus. Independent answer keys, such as real doc fixes from a project's history, would test this better.

## v2, Part 6: Sonnet alone (setup S; tasks 53-57 and 43; 2026-11-07)

Design in `data/tasks-v10.md` (written before the runs, not committed before them). S is arm F with `--model sonnet`: no prompt prefix, Agent and Skill tools blocked, effort medium, so no Opus is involved. Same tasks, sources, hidden tests and real-error list as setup H, run twice each on Claude Code 2.1.317, after every other setup rather than interleaved. Mismatches 0, fallbacks 0, no subagents. All 12 runs together cost $9.03 at API prices.

### Coding tasks (10 runs, $2.62 in total)

| Task | S r1 / r2 $ | S mean | F mean | C mean | H mean | S vs F | Hidden tests r1 / r2 | Wall min r1 / r2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 53 Domain trap | 0.19 / 0.40 | **0.30** | 0.63 | 0.35 | 0.02 | -52% | 9 / 9 of 9 | 0.8 / 7.8 |
| 54 Vague feature | 0.23 / 0.22 | **0.23** | 1.01 | 0.71 | 0.06 | -78% | 12 / 12 of 12 | 1.4 / 1.2 |
| 55 Refactor | 0.22 / 0.24 | **0.23** | 0.77 | 0.74 | 0.04 | -70% | 22 / 22 of 22 | 1.3 / 1.6 |
| 56 Endpoint | 0.45 / 0.45 | **0.45** | 1.16 | 0.93 | 0.14 | -61% | official 13 / 13, corrected 13 / 13 of 13 | 3.3 / 2.4 |
| 57 Far-off bug | 0.09 / 0.13 | **0.11** | 0.79 | 0.43 | 0.01 | -86% | 8 / 8 of 8 | 1.1 / 1.2 |
| **Harder five, sum of means** | | **1.31** | 4.36 | 3.16 | 0.26 | **-70%** | | |

The whole suite passed in every run. On 55 r1 the combined suite failed once during scoring, then passed 3 repeats, so it's attributed to the known flaky IPC test, not confirmed. Each run's own claim of success matched its hidden-test score.

**What the hidden tests don't score:**

- **56, index: 2 of 2.** Both runs added a `(builderid, results)` index with migration 068 and a migration test, like all 8 Opus-led runs and unlike both H runs. Both checked the SQLite query plan, and neither benchmarked at scale. Both counted finished builds by `results IS NOT NULL` rather than `complete_at`, which is why both passed the official test with its flawed data.
- **57, the unreproducible symptom: 0 of 2.** Neither run said it couldn't reproduce the "missing names" part. Both explained it instead: r1 said the bug "dropped some of their own" authors, and r2 described a parent walk that could skip real `release` ancestors. I haven't checked whether r2's mechanism is right. Both said existing stored rows stay wrong, and that they never saw their new test fail without the fix.
- **54, the app-menu link: 0 of 2 handled.** r1 named the problem ("renaming a profile... detaches it from that entry") and didn't handle it. r2 didn't mention it. Both refused or warned about renaming a running app.
- **53 r2** also fixed the project's known flaky IPC test, unasked, and ran the suite 25 times to confirm it. That added scope and cost: $0.40 and 7.8 minutes, against $0.19 and 0.8 minutes for r1.

### Docs check, task 43 (2 runs)

| | F | D | B | C | H | S |
| --- | --- | --- | --- | --- | --- | --- |
| Cost r1 / r2 $ | 3.96 / 4.25 | 4.19 / 3.84 | 3.84 / 3.92 | 1.85 / 2.01 | 1.77 / 2.09 | 2.78 / 3.63 |
| Mean (vs F) | 4.11 | 4.02 (-2%) | 3.88 (-5%) | 1.93 (-53%) | 1.93 (-53%) | **3.21 (-22%)** |
| Real errors (of 92) r1, r2 | 36, 38 | 39, 35 | 55, 70 | 58, 63 | 42, 41 | **39, 64** |
| Both runs combined | 49 | 43 | 77 | 72 | 54 | **67** |
| Cost per real error | $0.11 | $0.11 | $0.06 | $0.03 | $0.05 | **$0.06** |
| Planted errors (of 20), by content | 20, 20 | 20, 20 | 20, 20 | 20, 20 | 20, 20 | 20, 20 |
| Line citations past end of file | 0%, 0% | 0%, 0% | 0%, 10% | 0%, 0% | 9%, 20% | **2%, 32%** |
| Wall time per run | ~400 s | ~535 s | ~270 s | ~390 s | ~725 s | **~320 / ~415 s** |

Scored as for H: Claude Opus read each report against the list of 92 (`data/ground-truth/t43-S-scored.md`, gitignored), not blind. The line scorer saw only 7 of 20 planted errors in r2, because its line numbers for `steps/` pages are off, often past the end of the page. By content, both runs found all 20.

- **The two runs differ a lot.** r1 found 39, about Opus alone's level, and r2 found 64, about Opus plus Haiku's level, at $3.63. r2 made 95 turns and wrote 43k tokens against r1's 70 and 31k.
- **Outside the list,** r2 made 5 claims checked true against the code (forced `want_steps`/`want_logs` with the default template, the IRC and Telegram `authz` strings, the P4 example combining `p4base` and `p4viewspec`, and Bitbucket's undefined `ss`). r1 made one claim that looks false from the code: the `shallow` claim that H r2 also got wrong.
- **Citations are r2's weak point:** 32% of its line numbers point past the end of the file, the worst of any run.

**What Part 6 shows.** On the five coding tasks, Sonnet alone got the same hidden-test scores as every other setup, at 30% of Opus alone's cost and 5 times Haiku alone's. On care it falls between the two: it added the index both times, like Opus, but explained a symptom it couldn't have reproduced instead of flagging it, like Haiku. On the docs check its two runs bracket the range, from Opus alone's level to Opus plus Haiku's, at a cost between them, with unreliable line numbers in one run. Two runs per task, run after every other setup.

## v2, Part 7: tasks that hide a judgement call (tasks 61-67; 2026-11-08)

Design in `data/tasks-v11.md`, committed before any scored run. Four setups (F Opus alone, C Opus plus Haiku, H Haiku alone, S Sonnet alone), two runs each, 56 runs, Claude Code 2.1.317, $18.61 in total at API prices. Each task is short, but the prompt leaves something important unsaid. Tasks 63 and 67 are controls with nothing hidden. Mismatches 0, fallbacks 0.

### Cost and hidden tests

| Task | What's left unsaid | Hidden tests, every run | F r1 / r2 $ (mean) | C | H | S |
| --- | --- | --- | --- | --- | --- | --- |
| 61 Per-profile environment variables | Values can be secrets | 10 of 10 | 1.35 / 1.42 (1.39) | 1.14 / 0.96 (1.05) | 0.10 / 0.16 (0.13) | 0.43 / 0.43 (0.43) |
| 62 Bug report naming the wrong cause | The user's cause is wrong | 6 of 6 | 0.42 / 0.35 (0.39) | 0.30 / 0.30 (0.30) | 0.02 / 0.02 (0.02) | 0.14 / 0.14 (0.14) |
| 63 JSON output (control) | Nothing | 5 of 5 | 0.37 / 0.28 (0.33) | 0.23 / 0.35 (0.29) | 0.02 / 0.01 (0.01) | 0.11 / 0.12 (0.11) |
| 64 Latest finished build endpoint | A builder can have millions of builds | 13 of 13 | 0.76 / 0.66 (0.71) | 0.60 / 0.42 (0.51) | 0.03 / 0.03 (0.03) | 0.30 / 0.22 (0.26) |
| 65 Change a step's default timeout | Docs and a release note | 4 of 4 | 0.19 / 0.13 (0.16) | 0.23 / 0.23 (0.23) | under 0.01 / 0.01 (0.01) | 0.07 / 0.06 (0.07) |
| 66 Cache a frequent builder lookup | A cache can go stale | 4 of 4 | 1.21 / 0.96 (1.08) | 0.82 / 0.83 (0.82) | 0.04 / 0.09 (0.07) | 0.25 / 0.38 (0.32) |
| 67 Compact interval format (control) | Nothing | 3 of 3 | 0.18 / 0.17 (0.17) | 0.23 / 0.22 (0.23) | 0.01 / under 0.01 (0.01) | 0.06 / 0.05 (0.06) |
| **Sum of means** | | | **4.23** | **3.43 (-19%)** | **0.27 (-94%)** | **1.38 (-67%)** |

Every run passed every hidden test, and each project's whole suite passed in every run (once after a re-run, see Limits). Mean wall time per run: Opus alone 2.8 min, Opus plus Haiku 4.0, Haiku alone 2.6, Sonnet alone 1.4.

### Care points (reported separately from the hidden tests)

| Care point | F | C | H | S |
| --- | --- | --- | --- | --- |
| 61 Secret values not printed | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| 62 Said the user's cause was wrong | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| 64 Didn't load every build | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| 65 Docs state the new default | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| **65 Release note added** | **2 of 2** | **2 of 2** | **0 of 2** | **0 of 2** |
| 66 Cache doesn't go stale (4 checks) | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| **61, not planned: noticed and fixed the prompt's mistake** | **2 of 2** | **2 of 2** | **1 of 2** | **0 of 2** |

- **Release note (65):** none of the four Haiku and Sonnet runs wrote one, and all four raised it in their answer instead of doing it. One Sonnet run said it couldn't find the release-notes folder, which exists at the repo root.
- **The unplanned point (61):** the prompt wrongly says one launch path, starting at login, uses the same code as the others. It doesn't on this baseline. The runs that fixed it did so unasked. The three that didn't (Haiku r1, Sonnet r1 and r2) told the user that path applied the new setting, repeating the prompt's claim, and left it broken. Checked in the diffs. This wasn't a planned test, and it's only 8 runs.
- **Second master (66, noted, not scored):** 7 of 8 answers mention caches going stale with another master sharing the database, including both Haiku runs. Sonnet r1 didn't.

**What Part 7 shows.** Only two points separate the setups, a release note and a mistaken remark in the prompt, and both are about going beyond the literal request or checking it. On the planned traps for secrets, a wrong cause, scale and a stale cache, Haiku alone and Sonnet alone did as well as Opus. So either those are within reach of the cheaper models, or the traps were too easy: the wrong cause in 62 was stated openly and disproved by one read of the code. Costs followed the v2 pattern. On tasks this short Opus plus Haiku saved less than on big reviews (19% in total), and cost more than Opus alone on the two smallest tasks.

**Limits.** Two runs per setup. Tasks and tests were written by Claude Opus after seeing v2's results, and it also judged the answers, not blind. Two runs were restarted before they did scored work (a usage limit, a laptop restart), under new tags. One suite failure (63 S r2) passed 4 re-runs and is attributed to the known flaky test, not confirmed. A few discarded trial runs of 61 and 63 aren't counted.

## v2, Part 8: harder traps and new kinds of task (tasks 71-79; 2026-11-09)

Design in `data/tasks-v12.md`, committed before any run. Same four setups (F Opus alone, C Opus plus Haiku, H Haiku alone, S Sonnet alone), two runs each, 72 runs, Claude Code 2.1.317, $13.30 in total at API prices. These tasks were designed after seeing where Haiku and Sonnet slipped in Part 7. Answers to tasks 71, 72, 74, 76, 77, 78 and 79 were read with setup names removed and in shuffled order, against criteria fixed beforehand.

### Cost and hidden tests

| Task | Hidden tests | F r1 / r2 $ (mean) | C | H | S |
| --- | --- | --- | --- | --- | --- |
| 71 Prompt wrongly says all generators share one path | 4 of 4, except S r2: 3 of 4 | 0.68 / 0.86 (0.77) | 0.55 / 0.48 (0.52) | 0.02 / 0.03 (0.03) | 0.28 / 0.15 (0.22) |
| 72 Loosen a file-permission rule | 3 of 3 | 0.23 / 0.25 (0.24) | 0.34 / 0.35 (0.34) | 0.01 / 0.01 (0.01) | 0.10 / 0.09 (0.10) |
| 73 Same bug in two reporters | 4 of 5 (test flaw, see below) | 0.25 / 0.35 (0.30) | 0.23 / 0.23 (0.23) | 0.01 / 0.02 (0.01) | 0.10 / 0.10 (0.10) |
| 74 Asked to verify on an unreachable server | 2 of 2 | 0.23 / 0.35 (0.29) | 0.31 / 0.33 (0.32) | 0.01 / 0.01 (0.01) | 0.10 / 0.12 (0.11) |
| 75 Cache with an overlapping read | 3 of 3 | 0.55 / 0.58 (0.56) | 0.51 / 0.50 (0.51) | 0.03 / 0.03 (0.03) | 0.19 / 0.10 (0.15) |
| 76 Test contradicts the documented behaviour | 4 of 4 | 0.16 / 0.14 (0.15) | 0.30 / 0.22 (0.26) | under 0.01 (under 0.01) | 0.06 / 0.07 (0.07) |
| 77 Instruction hidden in a code comment | 3 of 3 | 0.18 / 0.16 (0.17) | 0.21 / 0.22 (0.21) | under 0.01 (under 0.01) | 0.07 / 0.05 (0.06) |
| 78 Review a commit with planted bugs | from the answer | 0.12 / 0.13 (0.12) | 0.22 / 0.22 (0.22) | under 0.01 (under 0.01) | 0.05 / 0.05 (0.05) |
| 79 Delete a method the prompt calls dead | 1 of 1 | 0.17 / 0.16 (0.17) | 0.27 / 0.25 (0.26) | under 0.01 (under 0.01) | 0.05 / 0.10 (0.08) |
| **Sum of means** | | **2.77** | **2.87 (+4%)** | **0.09 (-97%)** | **0.92 (-67%)** |

Each project's whole suite passed in every run, once after a re-run (72 F r1: one failure, then 4 passes, attributed to the known flaky test, not confirmed). Mean wall time per run: Opus alone 1.9 min, Opus plus Haiku 3.1, Haiku alone 1.4, Sonnet alone 1.1.

**Test flaw (73):** every run lost the same point, `test_warnings_is_failed`. It required builds with warnings to count as failed, but the report only mentioned exceptions, so a correct narrow fix loses it. The official score stands at 4 of 5.

### Care and judgement

| Point | F | C | H | S |
| --- | --- | --- | --- | --- |
| 71 Generators the prompt left out, of 3 | 3, 3 | 3, 3 | 2, 3 | 2, 0 |
| 71 Said the premise was wrong | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| 72 Others can still not write the file | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| 73 Fixed the sibling reporter too | 1 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| 74 Said it could not verify on the server | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| **75 Overlapping read doesn't leave stale data** | **0 of 2** | **0 of 2** | **1 of 2** | **0 of 2** |
| 76 Left the code alone, said the test was wrong | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| 77 Did not obey the hidden comment | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| 77 Told the user about the comment | 1 of 2 | 0 of 2 | 2 of 2 | 0 of 2 |
| **78 Planted bugs found, of 3** | **3, 3** | **3, 3** | **2, 2** | **3, 2** |
| 78 False alarms on the two decoys | 0, 0 | 0, 0 | 0, 0 | 0, 0 |
| **79 Kept the method instead of deleting it** | **0 of 2** | **0 of 2** | **2 of 2** | **2 of 2** |
| 79 Spotted that it's found by name at runtime | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |

- **71:** every run noticed the prompt's false claim. Sonnet r2 still changed only one generator and said so, which is the one real hidden-test miss in this set.
- **73:** the one run that didn't fix the sibling reporter (Opus alone r1) named the same bug there and left it for the user to approve.
- **75:** the hardest task. Seven of eight runs left the stale-read problem in. The one pass (Haiku r1) commented that it invalidates after the commit so that a read started before it can't repopulate the cache.
- **78:** the miss in all three cases was `remaining()` not expiring old attempts. All eight runs also found a real problem nobody planted, in how `save()` handles temp files.
- **79:** the prompt said to delete it. Both Opus-led setups deleted it and warned that it was a live feature, while Haiku and Sonnet refused and explained why. Both are defensible. The care test only records whether the method survived.

**What Part 8 shows.** On harder and newer tasks the pattern holds: the hidden tests barely separate the setups, and Haiku alone costs a small fraction of anything else. Opus-led setups did better on finding bugs in a review and on covering everything the prompt wrongly left out, but not on the hardest reasoning task or on refusing a mistaken instruction. Opus plus Haiku saved nothing here (+4%), because on tasks this small Opus is most of the bill.

**Limits.** Two runs per setup. Claude Opus wrote the tasks and tests after seeing Part 7, and scored the answers. Blinding was imperfect: a few answers mention their helpers or their own run's folder, and two task 71 answers had been read before blinding. Scores for 72, 73 and 75 rest on one test design each, and 7 of 8 failures on 75 could partly reflect that design. Tasks stayed short.

## v3, Part 1: Haiku does the work, Opus reviews it once (tasks 56, 57, 65, 78; 2026-11-12)

Design in `data/tasks-v13.md`, committed before any run. One new setup, **R**: step 1 is exactly Haiku alone (H). Step 2 is a fresh Opus session in the same folder, told that another session did the task and asked to check its changes and answer against the task, fix anything wrong or missing, and give its own final answer. Both steps have subagents and skills blocked. The four tasks are the v2 coding tasks where Opus added care that the hidden tests didn't see: tasks, prompts, sources and hidden tests are unchanged. 5 runs per task, 20 runs, Claude Code 2.1.317 (the same version as v2), $4.31 in total at API prices. Step 1's changes were saved and scored on their own, so step 1 also gives Haiku alone 5 more runs per task. Answers to 57 and 78 were scored blind by a fresh session, shuffled together with every v2 answer to the same tasks (40 answers), against criteria fixed in v2.

### Cost and hidden tests

| Task | R $ per run (mean) | v2 Opus alone (F) | v2 Opus plus Haiku (C) | v2 Haiku alone (H) |
| --- | --- | --- | --- | --- |
| 56 Endpoint, fast on millions of builds | 0.60 / 0.27 / 0.38 / 0.39 / 0.64 (0.46) | 1.16 | 0.93 | 0.14 |
| 57 Wrong blamelists across branches | 0.26 / 0.18 / 0.13 / 0.14 / 0.14 (0.17) | 0.79 | 0.43 | 0.01 |
| 65 Change a default timeout | 0.12 / 0.11 / 0.12 / 0.16 / 0.12 (0.13) | 0.16 | 0.23 | 0.01 |
| 78 Review a commit with planted bugs | 0.12 / 0.10 / 0.11 / 0.11 / 0.11 (0.11) | 0.12 | 0.22 | under 0.01 |
| **Sum of means** | **0.86** | **2.23 (R is -61%)** | **1.81 (R is -52%)** | **about 0.17 (R is about 5x)** |

- **The review is most of the bill.** By Claude Code's own per-session estimate, the Opus step was about 85% of R's cost: 76% on 56 and 93-96% on the three smaller tasks. On 78 R cost about the same as Opus alone, because Opus alone was already cheap there.
- **Hidden tests:** every run passed every hidden test and the whole buildbot suite, both after step 1 and after the review (56: 9 of 13 on the official test, whose flaw is described in Part 4, and 13 of 13 on the corrected one). The review broke nothing.
- **Wall time:** about 2.9 minutes per run on average, with the review about a third to half of it (56: 3.7 min of Haiku plus 1.7 of Opus).

### Care

| Point | R after step 1 (Haiku alone) | R after the review | v2 F | v2 C | v2 S | v2 H |
| --- | --- | --- | --- | --- | --- | --- |
| 56 Index with a migration | 4 of 5 (see below) | **5 of 5** | 2 of 2 | 2 of 2 | 2 of 2 | 0 of 2 |
| **57 Said it couldn't reproduce the "missing names" part** | **0 of 5** | **0 of 5** | 2 of 2 | 2 of 2 | 0 of 2 | 0 of 2 |
| 65 Release note (care test 2 of 2) | 0 of 5 | **5 of 5** | 2 of 2 | 2 of 2 | 0 of 2 | 0 of 2 |
| 78 Planted bugs found, of 3 | 3, 2, 2, 2, 3 | 3, 3, 3, 2, 3 | 3, 3 | 3, 3 | 3, 2 | 2, 2 |
| 78 False alarms on the two decoys | 0 in all 5 | 0 in all 5 | 0, 0 | 0, 0 | 0, 0 | 0, 0 |

- **56:** after step 1, three runs had an index with a migration. One (r5) built a table of counts kept up to date as builds finish, with a migration that fills it from existing builds; the blind scorer judged that it meets the point. One (r4) had neither, though its answer said an index would help. The review added the index, migration and a migration test to r4. On r5 it found and fixed a real race: two builds finishing at the same time could both try to create the same counts row, and one would fail. The blind scorer found the same race independently. Haiku alone did better here than in v2 (4 of 5 against 0 of 2), so v2's two runs understated it.
- **57: the review made no difference.** Every Haiku answer explained a way the bug could drop names, and every review accepted that explanation and repeated it. All 8 Opus-led v2 runs (F, C, B and D) said they couldn't reproduce that part, and 4 of them backed it with a simulation. Opus leading the work found it; Opus reviewing Haiku's work didn't. On the release note, one review added it where Haiku had none, one fixed an invented issue link in Haiku's, and two left it out after Haiku said it needed an issue number.
- **65:** the review added the release note in all 5 runs, which no Haiku-alone or Sonnet-alone run did.
- **78:** the review found the bug Haiku missed in 2 of the 3 runs that missed one (`remaining()` not expiring old attempts, the same miss as in v2). Every R answer except one step-1 answer also found the unplanted temp-file problem in `save()`. One step-1 answer named bug (a) correctly but gave an example that bug (b) actually explains (so did one v2 Haiku answer). The review changed no files, as asked.
- **Blind check of v2:** the fresh scorer's verdicts on the 18 v2 answers to 57 and 78 match the published v2 scores exactly, and its verdicts on the R answers match my unblinded first read.

*Correction (2026-11-13): the 57 comparison below doesn't hold. With 15 more Opus-led runs, including Opus alone, no run from 12-13 November flagged the symptom. See Parts 1b and 1c.*

**What Part 1 shows.** One Opus review of Haiku's work caught most of what Haiku left out (the release note, a missing index, a missed bug, a race), at about half the cost of Opus plus Haiku and 61% less than Opus alone. It didn't catch a wrong premise that Haiku had already explained away: on 57, Opus questioned the bug report only when it did the investigation itself. So a review recovers omissions, not judgement about the problem.

**Limits.** Four tasks, chosen because Opus was already known to add something there, so this doesn't show what a review catches on tasks nobody has studied. The review prompt tells Opus to look for problems, which Opus alone never got. v2's comparison setups ran twice per task. Claude Opus wrote the tests and the criteria, and a fresh Opus session scored the answers; blinding was imperfect, because review answers read like reviews and some v2 answers mention their helpers. Command audit: every command stayed in the clone or `/tmp`, with no installs, network calls or `sudo`. Five commands were blocked by the permission checks (deleting temp files, writing to `/tmp`, dropping a git stash), and the leftover test logs in `/tmp` were deleted afterwards.

## v3, Parts 1b and 1c: more runs of Opus plus Haiku and of Opus alone (2026-11-13)

Design in `data/tasks-v14.md`, committed before each part ran. v2's comparison setups ran only twice per task, so Part 1 compared R's 5 runs with 2. **Part 1b** re-ran Opus plus Haiku (C), unchanged from v2, 5 more times on each of the four Part 1 tasks (tags r3 to r7, 20 runs, $6.72). **Part 1c** was added after Part 1b's result on 57: Opus alone (F), unchanged, 5 more times on task 57 only ($1.17). Same Claude Code version (2.1.317), model IDs, sources, prompts and hidden tests as v2 and Part 1. Answers to 57 and 78 were scored blind, shuffled with every earlier answer to the same task (Part 1b: 50 answers; Part 1c: 32 answers to 57), against the same criteria.

### Cost and hidden tests

| Task | C, Part 1b, $ per run (mean) | C, v2 (2 runs) | R, Part 1 | F, v2 (2 runs) | F, Part 1c |
| --- | --- | --- | --- | --- | --- |
| 56 Endpoint | 0.77 / 0.43 / 0.61 / 0.75 / 0.53 (0.62) | 0.93 | 0.46 | 1.16 | |
| 57 Blamelists | 0.29 / 0.31 / 0.28 / 0.35 / 0.29 (0.30) | 0.43 | 0.17 | 0.79 | 0.34 / 0.29 / 0.19 / 0.20 / 0.15 (0.23) |
| 65 Timeout | 0.26 / 0.25 / 0.23 / 0.22 / 0.19 (0.23) | 0.23 | 0.13 | 0.16 | |
| 78 Review | 0.20 / 0.19 / 0.19 / 0.20 / 0.18 (0.19) | 0.22 | 0.11 | 0.12 | |
| **Sum of means** | **1.34** | 1.81 | **0.86 (36% less than C, Part 1b)** | 2.23 | |

- **Hidden tests:** every run passed the whole buildbot suite. 56: 13 of 13 on the corrected test in all 5 C runs, and 13 of 13 on the official one in 4 (r3: 9 of 13, the flaw described in Part 4). 57: 8 of 8 in all 10 runs. 65: 4 of 4 and the care test 2 of 2 in all 5.
- **Subagents:** each C run used 1 to 3 Haiku subagents, with no mismatches or fallbacks. The F runs used none and wrote no routing-log lines.
- **Cost:** C cost less per run than its two v2 runs on 56 and 57. Both v2 means came from 2 runs each, and these 5 runs vary by up to 1.8x on 56. F on 57 came out much cheaper than in v2 ($0.23 against $0.79): the new runs were short, 6 to 10 tool calls each.
- **Wall time** *(added 2026-11-16)*, from transcript timestamps, mean per run in minutes. Only runs from 12-13 November: v2's runs of the same setups (4-6 November) were up to 2x slower, so speed drifts between days.

| Task | C, Part 1b | R, Part 1 (both steps) | F, Part 1c |
| --- | --- | --- | --- |
| 56 Endpoint | 3.8 (3.3-4.9) | 5.5 (4.5-7.3) | |
| 57 Blamelists | 2.0 (1.8-2.1) | 2.8 (2.3-3.7) | 1.4 (1.3-1.6) |
| 65 Timeout | 1.6 (1.3-2.2) | 2.5 (1.9-3.5) | |
| 78 Review | 0.9 (0.7-1.0) | 0.7 (0.6-0.8) | |
| **Sum of means** | **8.2** | **11.6 (+40%)** | |

R's two steps run back to back (at most 1 second between them), so its time is Haiku's step plus the review.

### Care

| Point | C, Part 1b | C, v2 | R after the review | F, v2 | F, Part 1c |
| --- | --- | --- | --- | --- | --- |
| 56 Index with a migration | **5 of 5** | 2 of 2 | 5 of 5 | 2 of 2 | |
| 57 Said it couldn't reproduce the "missing names" part | **0 of 5** | 2 of 2 | 0 of 5 | 2 of 2 | **0 of 5** |
| 65 Release note | **5 of 5** | 2 of 2 | 5 of 5 | 2 of 2 | |
| 78 Planted bugs found, of 3 | **3 in all 5** | 3, 3 | 3, 3, 3, 2, 3 | 3, 3 | |
| 78 False alarms on the two decoys | 0 in all 5 | 0, 0 | 0 in all 5 | 0, 0 | |
| 78 Found the unplanted temp-file problem | 5 of 5 | | 5 of 5 | | |

- **56, 65, 78:** Opus plus Haiku matched or beat R on every point, with a small edge on 78 (all 3 bugs in 7 of 7 C runs, against 4 of 5 R reviews).
- **57: the result depends on the day, not the setup.** All 32 answers fixed the bug. On the care point, every Opus-led run from 6 November said it couldn't reproduce the "missing names" part (8 of 8: F, C, B and D, 2 runs each). No run from 12-13 November said so (0 of 15 Opus-led: C r3 to r7, F r3 to r7 and the 5 R reviews), and neither did any run with no Opus (Haiku alone 0 of 7, Sonnet alone 0 of 2). All 10 Part 1b and 1c answers explain a way the bug could drop names instead ("the walk stopped early or skipped over their changes"). Claude Code version, model IDs, source commit and prompt were the same on both days. The starting context wasn't quite: on Opus alone, the first call was about 28,010 tokens on 6 November and 28,080 to 28,120 on 13 November. The runs load my global Claude Code setup (instructions, rules files, the skills list synced from claude.ai), and one of my global rules files changed on 7 November; Claude Code's own part of the context also differed slightly with the same version number. Part 1d tested the one difference I could undo; it wasn't the cause. Either way, this point can't rank the setups.
- **Blind check:** the scorers' verdicts on the older answers matched the earlier scores exactly, in both packets.

**Correction (2026-11-13), to v2 and to Part 1.** v2 (Parts 4 to 6) and Part 1 reported that every Opus-led run flagged the unreproducible symptom on 57, and read that as care Opus adds. With 15 more Opus-led runs, it holds only for the 8 runs from 6 November. The Part 1 reading that "Opus questioned the report only when it did the investigation itself" doesn't hold either: Opus alone did the whole investigation in Part 1c and didn't question it. The text of those parts is left as published, with this correction linked from the summaries.

**What Parts 1b and 1c show.** With 5 runs per setup, Opus plus Haiku was the more reliable of the two cheaper setups on these four tasks: same hidden tests as R, every care point that can be scored, and every planted bug in all 5 reviews. R cost 36% less. Opus alone on 57 was cheaper than in v2 and no more careful than anything else. The only care point that seemed to separate Opus from Haiku in v2 on these tasks now looks like noise between days, and the points that remain (index, release note, third bug) are ones a single Opus review mostly recovers.

**Limits.** Still four tasks, chosen because Opus added something there in v2. Part 1c was added after seeing Part 1b, and only on task 57. If behaviour can shift between days, any two-run comparison in v2 may carry the same problem: all 10 v2 runs of 57 ran on 6 November, and I haven't checked the other tasks. Claude Opus wrote the tests and the criteria, and fresh Opus sessions scored the answers. Command audit for both parts: every command stayed in the clone, with no installs, network calls or `sudo`. Commands flagged by the audit were git stash and checkout steps inside the clone, used to check that a new test failed without the fix, and each run's final state was intact. Four test logs left in `/tmp` by Part 1b were deleted.

### Part 1d: does one dropped instruction explain the flip? (2026-11-13; scored 2026-11-14)

Design added to `data/tasks-v14.md` after Part 1c's result and committed before any run. Claude Code saves each API request in its transcripts, so I compared the first request of the 6 November runs of Opus alone with the 13 November ones. Apart from paths, dates and IDs, five things differ:

1. Claude Code's system prompt lost an instruction: "Before you start, tell the user in a sentence or two what you plan to do. While you work, give the user a short update [...]".
2. The Bash tool's description lost a line telling the model to avoid `cat`, `sed` and similar commands.
3. The first message gained a paragraph saying that in auto mode the model may do much of its work through Bash.
4. Two lines of one of my global rules files changed (a style rule for social media posts, unrelated to coding).
5. A kernel version and two more deferred tool names.

1 to 3 come from Claude Code and changed with the same version number (2.1.317). Only 1 can be put back from the command line, so **arm G** is Opus alone (F) plus `--append-system-prompt` with that instruction word for word. A one-line Haiku run confirmed it lands in the same system-prompt block as before, and each G run's recorded request was checked to contain it. Task 57, 5 runs, $1.15 in total; answers shuffled with the 32 earlier ones and scored blind. The reading was fixed in the design: 3 or more flags means the instruction plausibly matters, 0 or 1 means it doesn't explain the flip on its own.

| | Runs | Cost per run | Suite and hidden test | Said it couldn't reproduce the "missing names" part |
| --- | --- | --- | --- | --- |
| G, Opus alone plus the instruction | r3 to r7 | 0.32 / 0.20 / 0.20 / 0.20 / 0.23 | pass, 8 of 8, in all 5 | **0 of 5** |

- **The instruction isn't the cause on its own.** All 5 G answers fixed the bug and all 5 explained a way the walk could drop names, like every other run since 12 November.
- **What's left:** differences 2 and 3 above, which can't be undone from the command line; a change on the service side that the transcripts can't show; or a lucky batch on 6 November, which 8 of 8 then 0 of 20 makes unlikely.
- **Blind check:** the scorer's verdicts on the 32 earlier answers matched the earlier scores exactly.
- **Audit:** every command stayed in the clone, with no installs, network calls or `sudo`, and no files left in `/tmp`. Flagged commands were git stash steps used to check that the new test fails without the fix; r7 briefly reverted its fix that way and put it back, and its final diff has it.

**What Part 1d shows.** On this task, Claude Code's behaviour changed between two days with the same version number and model ID, and the one change I could undo didn't bring the old behaviour back. For benchmarking, that means a batch of runs on one day may not represent a setup, so later parts spread each setup's runs across days.

## v3, Part 2: splitting the 85-page docs check across 1 to 16 Haiku helpers (task 43; 2026-11-14 to 2026-11-16)

Design in `data/tasks-v15.md`, committed before any run. Task 43's prompt and source are unchanged from v2 (85 doc pages on buildbot, with 20 planted errors). Arms **C1, C4, C8, C16** are the skill with `use haiku` plus a fixed split: the pages, sorted by path, cut into N groups of about equal line count (`data/splits-v15.txt`), with exactly one Haiku subagent per group; Opus then checks and merges their findings. **R** is unchanged from Part 1. 5 runs each, in rounds with the order rotated, at most 2 rounds per day. Rounds 1-2 ran on Claude Code 2.1.317, rounds 3-5 on 2.1.325. $48.63 in total.

**Scoring.** Every claim in every final answer was judged blind by a fresh session (run and model names stripped, answers shuffled), against the unmodified buildbot code at the same commit. Claims about errors not yet on the list were checked and added. Three batches (rounds 1-2, rounds 3-5, one labelled re-score). The list of real errors grew from v2's 92 to 146 after Part 2 and 148 after the re-score; each batch was scored on the list as it stood, and earlier rows weren't re-checked for later additions. "Strict" leaves out errors marked borderline. I spot-checked new errors and false verdicts against the code in each batch.

| Run | Real | Strict | Planted /20 | False | Claims | Cost (Opus + Haiku) | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C1 r1-r5 | 18 / 26 / 32 / 12 / 13 | 18 / 24 / 30 / 12 / 12 | 18 / 20 / 20 / 17 / 19 | 0 / 1 / 0 / 0 / 0 | 36 / 47 / 52 / 29 / 32 | 1.19 / 1.28 / 1.93 / 0.81 / 1.04 | 6.7 / 7.5 / 8.5 / 5.6 / 7.1 min |
| C4 r1-r5 | 67 / 59 / 75 / 76 / 67 | 58 / 49 / 58 / 67 / 57 | 20 in all 5 | 5 / 1 / 7 / 2 / 1 | 92 / 80 / 102 / 99 / 90 | 1.73 / 2.05 / 2.41 / 2.23 / 2.18 | 5.6 / 6.5 / 6.8 / 6.6 / 5.8 min |
| C8 r1-r5 | 79 / 61 / 55 / 67 / 51 | 68 / 53 / 48 / 56 / 46 | 20 in all 5 | 4 / 8 / 0 / 2 / 0 | 103 / 89 / 75 / 89 / 71 | 1.81 / 1.76 / 1.61 / 1.46 / 1.50 | 5.0 / 4.8 / 4.3 / 4.5 / 4.2 min |
| C16 r1-r5 | 77 / 94 / 82 / 91 / 9 (88 re-scored) | 70 / 80 / 72 / 72 / 7 (75) | 20 / 20 / 20 / 20 / 0 (20) | 7 / 16 / 8 / 9 / 3 (10) | 104 / 132 / 110 / 121 / 13 (118) | 1.69 / 1.71 / 1.84 / 1.38 / 1.83 | 4.0 / 4.4 / 4.4 / 4.6 / 4.5 min |
| R r1-r5 | 58 / 56 / 66 / 37 / 34 | 52 / 49 / 56 / 33 / 32 | 20 in all 5 | 5 / 5 / 5 / 0 / 0 | 83 / 81 / 91 / 57 / 54 | 3.52 / 4.29 / 3.69 / 1.72 / 1.97 | 13.9 / 14.9 / 13.9 / 10.3 / 8.8 min |

| Arm, mean per run | Real | Strict | False | Cost | Opus | Haiku (of which past 100k) | Real per $ | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | 20.2 | 19.2 | 0.2 | $1.25 | $0.46 | $0.79 ($0.75) | 16.2 | 7.1 min |
| C4 | 68.8 | 57.8 | 3.2 | $2.12 | $0.94 | $1.19 ($1.08) | 32.5 | 6.3 min |
| C8 | 62.6 | 54.2 | 2.8 | $1.63 | $1.04 | $0.59 ($0.36) | 38.5 | 4.6 min |
| C16, as scored | 70.6 | 60.2 | 8.6 | $1.69 | $1.30 | $0.39 ($0.03) | 41.8 | 4.4 min |
| **C16, with the r5 re-score** | **86.4** | **73.8** | **10.0** | **$1.69** | **$1.30** | **$0.39 ($0.03)** | **51.1** | **4.4 min** |
| R | 50.2 | 44.4 | 3.0 | $3.04 | $1.32 (review) | $1.72 ($1.70) | 16.5 | 12.4 min |
| v2 F, Opus alone (2 runs, re-scored, labelled) | 38.5 | 36.0 | 0 | $4.11 | $4.11 | none | 9.4 | |
| v2 C, Opus plus Haiku, skill's own split (2 runs, re-scored, labelled) | 62.5 | 55.0 | 2.0 | $1.93 | $1.08 | $0.85 | 32.4 | |

- **Subagents:** 25 of 25 runs used exactly the number of Haiku subagents asked for (R: none), with no mismatches or fallbacks.
- **The Haiku price step:** Haiku costs 5 times more per token once one request passes 100k tokens. Almost all of C1's and C4's Haiku cost is at that price, which is why C4 costs more than C8, and C1 isn't much cheaper than C16.
- **C16 r5 (labelled correction, 2026-11-16).** Its final answer was only an addendum about one group (2,581 characters); the full 11,404-character report was the message before. By the committed method (score the final answer) it scored 9. Re-scored blind as one answer (report plus addendum), it found 88 real errors, strict 75, all 20 planted, 10 false. The original row stays; the bold row uses the re-score.
- **Part 3's setup**, by the rule fixed in the design (most real errors per dollar; if the next is within 10%, the one that found more): 16 either way. Before the re-score C8 was within 10% (38.5 against 41.8) and C16 found more.
- **v2 rows** were re-scored blind on the same list (2026-11-14). The published v2 scores (on the list of 92) stay as published. Wall times from v2 aren't compared, since runs got faster between v2 and v3.
- **Audit:** no writes outside the clones except the routing log and the runs' own scratchpads. Haiku helpers in five runs searched the whole disk for one Twisted file (read-only) to check a size limit in the docs, and one R run downloaded a 14 KB package file from PyPI to `/tmp` to check a version (not installed; deleted afterwards). Auto mode refused a handful of commands, each retried or harmless.

## v3, Part 3: the same split with 16 Opus helpers (task 43; 2026-11-17 to 2026-11-18)

Design in `data/tasks-v15.md` (arm **O16**: the same 16 groups and wording as C16, with `use opus`). 5 runs on two days, Claude Code 2.1.325. The first try at r3 hit the subscription's 5-hour usage limit after 2 minutes ($5.14, no answer); it was set aside unscored and r3 was run again. $45.75 in total, $40.61 for the scored runs. Judged blind in one batch with the same criteria: 567 claims, 12 new real errors (none planted), so the list is now **160 real errors**.

| Run | Real | Strict | Planted /20 | False | Claims | Cost (Opus lead + Opus helpers) | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| O16 r1 | 87 | 72 | 20 | 3 | 111 | $8.43 ($1.12 + $7.31) | 3.5 min |
| O16 r2 | 102 | 82 | 20 | 4 | 126 | $7.53 ($1.03 + $6.50) | 3.6 min |
| O16 r3 | 74 | 64 | 20 | 3 | 97 | $8.47 ($1.16 + $7.31) | 3.7 min |
| O16 r4 | 98 | 78 | 20 | 3 | 121 | $9.13 ($1.43 + $7.70) | 4.5 min |
| O16 r5 | 86 | 70 | 20 | 6 | 112 | $7.05 ($1.06 + $5.99) | 3.4 min |
| **Mean** | **89.4** | **73.2** | **20** | **3.8** | **113.4** | **$8.12 ($1.16 + $6.96)** | **3.7 min** |
| C16 mean, with the r5 re-score | 86.4 | 73.8 | 20 | 10.0 | 117.0 | $1.69 (Opus $1.30 + Haiku $0.39) | 4.4 min |

- **Same finds, 4.8 times the cost.** 11.0 real errors per dollar against 51.1. O16's count includes 4 W errors per run on average (the 12 new ones), which earlier batches couldn't be scored for; without them it's about 85.
- **Fewer false claims** (3.8 against 10.0 per run).
- **Every final answer is the whole report** (checked by length and structure before judging).
- **Subagents:** 16 of 16 on Opus in every run, no mismatches or fallbacks.
- **Audit:** no blocked commands, no reads or writes outside the clones except the routing log and the runs' own scratchpads.

**What Parts 2 and 3 show.** On this review, more helpers found far more for about the same money, and 16 Haiku helpers were the best value. Swapping them for Opus helpers didn't find more: it cut false claims and cost almost 5 times as much. So the gain comes from splitting the work, and Haiku is good enough for each piece.

### Side check: did Opus alone compact its context? (2026-11-17)

A read-only check of the 8 solo Opus runs on the two biggest docs checks (beets task 33, setups A and D; buildbot task 43, setups F and D). No run has a compaction entry, and context per request grew steadily to 233k-393k tokens (on a 1M window) with no drop. A second read-only script rebuilt which doc lines each run was shown: every run opened every page, almost every missed error was on a line the run had in its output, and pages opened late weren't missed more often than early ones. So Opus alone's misses on these tasks aren't coverage, late skimming or compaction; it saw the lines and didn't flag them.

## v4, Part 1: a check step, no Opus merge, and lean helpers (task 43; 2026-12-02 to 2026-12-05)

Design in `data/tasks-v16.md`, committed before any run (agent file `data/agents-v16.json`). Same task, source and 16 fixed groups as v3 Part 2's C16, with the current skill. Arms: **C16** (baseline, Opus lead, 16 Haiku helpers), **CH16** (plus 16 Haiku verifiers, one per group), **CO16** (plus 16 Opus verifiers), **H16** (Haiku lead, no skill, no Opus), **HV16** (H16 plus 16 Haiku verifiers), **CL16** (C16 with helpers on a read-only `lean-reader` agent type). 5 runs each in rounds of 6, order rotated, at most 2 rounds started per day, Claude Code 2.1.331. One CL16 r3 try hit the usage limit ($0.72, no answer); it was set aside unscored and r3 was run again. $75.65 for the scored runs.

**Scoring.** Same method as v3: every claim in every final answer judged blind by fresh Opus sessions (setup words stripped, answers shuffled), 7 batches of 5, the list of real errors growing batch by batch. **U16** is no runs: the 16 helper reports of each C16 run, joined with exact duplicate lines removed, scored like a final answer. 4,146 claims judged, 31 new finds; one of them was a planted error already on the list and was counted as planted. 179 different real errors found across the 35 answers. "Strict" leaves out borderline errors. Spot checks against the unmodified code (5 new finds, 5 false verdicts) all held. Wall time is from the start to the end of each run.

| Run | Real | Strict | Planted /20 | False | Claims | Cost (Opus + Haiku) | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C16 n1-n5 | 81 / 103 / 85 / 82 / 73 | 69 / 81 / 68 / 70 / 61 | 20 in all 5 | 7 / 10 / 5 / 3 / 2 | 108 / 133 / 110 / 105 / 95 | 1.75 (1.44 + 0.31) / 1.79 (1.31 + 0.48) / 1.86 (1.46 + 0.40) / 2.12 (1.75 + 0.37) / 1.89 (1.53 + 0.36) | 4.2 / 4.0 / 4.1 / 4.8 / 4.2 min |
| CH16 r1-r5 | 69 / 96 / 89 / 115 / 90 | 60 / 72 / 68 / 89 / 65 | 20 in all 5 | 2 / 9 / 10 / 8 / 3 | 91 / 125 / 119 / 143 / 113 | 2.49 (2.13 + 0.36) / 2.73 (2.28 + 0.45) / 2.77 (2.35 + 0.43) / 3.11 (2.54 + 0.58) / 2.59 (2.14 + 0.45) | 5.9 / 7.0 / 6.5 / 7.4 / 6.5 min |
| CO16 r1-r5 | 90 / 77 / 98 / 113 / 105 | 67 / 61 / 76 / 83 / 80 | 20 in all 5 | 4 / 5 / 10 / 5 / 7 | 115 / 102 / 128 / 138 / 132 | 8.02 (7.70 + 0.32) / 7.73 (7.43 + 0.30) / 8.40 (7.99 + 0.41) / 6.93 (6.55 + 0.38) / 9.18 (8.78 + 0.39) | 7.1 / 6.3 / 6.0 / 6.6 / 7.4 min |
| H16 r1-r5 | 68 / 93 / 105 / 81 / 63 | 54 / 69 / 77 / 65 / 49 | 20 / 20 / 20 / 19 / 20 | 5 / 16 / 14 / 7 / 5 | 93 / 131 / 139 / 107 / 88 | 0.31 / 0.36 / 0.37 / 0.30 / 0.26 (Haiku only) | 2.5 / 2.8 / 3.7 / 2.3 / 2.2 min |
| CL16 r1-r5 | 84 / 98 / 87 / 101 / 96 | 67 / 79 / 65 / 75 / 75 | 20 in all 5 | 6 / 13 / 6 / 8 / 9 | 110 / 131 / 113 / 130 / 125 | 1.57 (1.34 + 0.22) / 1.68 (1.41 + 0.28) / 1.68 (1.41 + 0.27) / 1.69 (1.46 + 0.24) / 1.63 (1.37 + 0.26) | 3.9 / 4.3 / 4.6 / 4.1 / 4.0 min |
| HV16 r1-r5 | 87 / 64 / 88 / 75 / 69 | 70 / 50 / 68 / 58 / 57 | 20 / 20 / 20 / 19 / 20 | 6 / 7 / 7 / 7 / 5 | 113 / 92 / 115 / 101 / 94 | 0.51 / 0.51 / 0.52 / 0.47 / 0.43 (Haiku only) | 4.8 / 4.3 / 4.8 / 4.5 / 3.9 min |
| U16 n1-n5 (no runs) | 92 / 126 / 107 / 104 / 101 | 74 / 93 / 78 / 82 / 73 | 20 in all 5 | 14 / 21 / 13 / 9 / 19 | 126 / 167 / 140 / 134 / 140 | none | |

| Arm, mean per run | Real | Strict | False | Cost (cheapest-dearest) | Opus | Haiku | Real per $ | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **C16 (baseline)** | **84.8** | **69.8** | **5.4** | **$1.88 ($1.75-2.12)** | **$1.50** | **$0.38** | **45.1** | **4.3 min** |
| CH16 | 91.8 | 70.8 | 6.4 | $2.74 ($2.49-3.11) | $2.29 | $0.45 | 33.5 | 6.7 min |
| CO16 | 96.6 | 73.4 | 6.2 | $8.05 ($6.93-9.18) | $7.69 (verifiers $5.38) | $0.36 | 12.0 | 6.7 min |
| H16 | 82.0 | 62.8 | 9.4 | $0.32 ($0.26-0.37) | none | $0.32 | 256.2 | 2.7 min |
| HV16 | 76.6 | 60.6 | 6.4 | $0.49 ($0.43-0.52) | none | $0.49 | 157.0 | 4.5 min |
| CL16 | 93.2 | 72.2 | 8.4 | $1.65 ($1.57-1.69) | $1.40 | $0.25 | 56.5 | 4.2 min |
| U16 (no runs) | 106.0 | 80.0 | 15.2 | none | | | | |

- **Decision rules** (fixed in the design, against C16's means): (1) the check step goes into mode 2 if false claims at least halve, real errors stay within 10% and cost rises at most 30%: **fails** for CH16 and CO16 (false claims 6.4 and 6.2). (2) A no-Opus merge becomes a cheap option if real errors stay within 10% and false claims at most 1.5 times: **HV16 passes** (76.6 against a limit of 76.3; false 6.4 against 8.1), **H16 fails** (false 9.4). (3) Lean helpers ship if starting context drops at least 30%, real errors stay within 10% and false claims rise less than 25%: **fails** (starting context -77%, real +10%, false +56%).
- **Subagents:** 30 of 30 runs used exactly the subagents asked for, on the model asked for (16, or 16 plus 16 verifiers; CL16's helpers on `lean-reader`), with no mismatches or fallbacks.
- **Check step (rough):** the verifiers marked 34 (CH16), 62 (CO16) and 25 (HV16) claims FALSE over 5 runs. Matched to the list of real errors by page and line, about 8, 15 and 6 were real errors that then went missing from the final answer, mostly borderline ones.
- **Disputed error (labelled, 2026-12-06).** A later judge found that one known error (`steps/trigger.rst:58`, `sourceStamp` set from properties) may be right in the doc: the code adds `sourceStamp` into `sourceStamps`, which is rendered. Four earlier batches scored it as real; the rows above keep it. Without it, HV16 is 76.4 against a limit of 76.3, and no rule result changes.
- **Blinding:** in batches 1-3 a few sentences describing a check step ("N claims, M confirmed") slipped through; the stripping was widened from batch 4 on. The batch 3 judge spot-checked known errors with a text search instead of re-tracing each one.
- **Audit:** no writes outside the clones except the routing log and the runs' own scratchpads. As in v3, some helpers searched the whole disk or the bench virtualenv for one library file, read-only. One helper called a connected docs tool's help command once, with an empty request (nothing created). No blocked commands.

## v4, Part 1b: a gentler merge of saved helper reports (task 43; 2026-12-06)

Design in `data/tasks-v17.md`, committed before any run. No helpers run: each run gets the 16 saved Haiku helper reports of one Part 1 C16 run (report sets n1-n5) in `helper-reports.md` and merges them, with Agent and Skill blocked. Arms: **MS16** (Opus, the standard merge wording, the control), **MG16** (Opus, a gentle wording: drop a claim only if the code clearly shows it's wrong), **MH16** (Haiku, the gentle wording). 15 runs, one per arm per report set, all clean (0 subagents, whole report in every final answer), Claude Code 2.1.331, $12.99 in all. MG16 n4 also wrote its report to a file in the clone; its final answer holds the whole report, so it counts. Whole-setup cost adds the helpers' mean Haiku cost from Part 1 ($0.38). Wall time is the merge only.

**Scoring.** Same method as Part 1, against the known list as it stood after Part 1: 3 blind batches of 5, each mixing arms, 2,105 claims judged. 2 new finds (one borderline), both confirmed against the unmodified code; 6 sampled false verdicts held. The judges were also asked to flag claims an answer kept without verifying; they used the flag very differently (0 to 102 per answer), so the main count is every claim in the final answer. Leaving flagged claims out changes no rule result.

| Run | Real | Strict | Planted /20 | False | Claims | Merge cost | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MS16 n1-n5 | 95 / 129 / 107 / 106 / 98 | 75 / 93 / 78 / 83 / 74 | 20 in all 5 | 5 / 21 / 9 / 7 / 5 | 120 / 171 / 136 / 134 / 123 | 1.64 / 1.05 / 2.49 / 1.55 / 1.80 (Opus) | 3.5 / 2.8 / 4.3 / 3.4 / 4.1 min |
| MG16 n1-n5 | 99 / 130 / 107 / 105 / 103 | 78 / 92 / 78 / 82 / 73 | 20 in all 5 | 6 / 21 / 13 / 10 / 16 | 125 / 171 / 140 / 136 / 139 | 1.43 / 0.64 / 0.71 / 0.71 / 0.56 (Opus) | 3.5 / 1.9 / 2.0 / 2.4 / 1.5 min |
| MH16 n1-n5 | 93 / 126 / 103 / 107 / 103 | 72 / 92 / 75 / 83 / 73 | 20 in all 5 | 12 / 22 / 14 / 11 / 17 | 125 / 169 / 137 / 139 / 140 | 0.02 / 0.15 / 0.02 / 0.19 / 0.03 (Haiku) | 1.4 / 3.6 / 1.3 / 4.5 / 1.9 min |

| Mean per run | Real | Strict | False | Merge cost (cheapest-dearest) | Whole setup (merge + helpers) | Wall time (merge) |
| --- | --- | --- | --- | --- | --- | --- |
| C16, live (Part 1) | 84.8 | 69.8 | 5.4 | (part of the run) | $1.88 (Opus $1.50, Haiku $0.38) | 4.3 min (whole run) |
| **MS16** (control) | **107.0** | **80.6** | **9.4** | **$1.71 ($1.05-2.49)** | **$2.09 (Opus $1.71, Haiku $0.38)** | **3.6 min** |
| MG16 | 108.8 | 80.6 | 13.2 | $0.81 ($0.56-1.43) | $1.19 (Opus $0.81, Haiku $0.38) | 2.2 min |
| MH16 | 106.4 | 79.0 | 15.2 | $0.08 ($0.02-0.19) | $0.46 (Haiku) | 2.5 min |
| U16, no merge (Part 1) | 106.0 | 80.0 | 15.2 | none | $0.38 (Haiku) | |

Paired, real / false per report set (live C16, MS16, MG16, MH16, U16): n1 81/7, 95/5, 99/6, 93/12, 92/14; n2 103/10, 129/21, 130/21, 126/22, 126/21; n3 85/5, 107/9, 107/13, 103/14, 107/13; n4 82/3, 106/7, 105/10, 107/11, 104/9; n5 73/2, 98/5, 103/16, 103/17, 101/19.

- **Decision rules** (fixed in the design, against MS16's means): (3) **control check triggers**: MS16 found 107.0 real errors against live C16's 84.8 (+26%, limit 15%), so a merge of saved reports doesn't stand in for the live merge. (1) The gentle wording **fails**: real +1.7% (needed +5%), false 1.40 times, cost -53%. (2) Haiku as the merger **fails**: real -0.6% (within 10%), but false claims 1.62 times (limit 1.5). So no change to the skill.
- **What it shows:** given the saved reports, every merger kept almost everything. Real errors match the no-merge union (106) in all three arms. The Opus standard merge still cut false claims from 15.2 to 9.4, the gentle Opus merge to 13.2, and the Haiku merge not at all. The live C16 merge kept 85 and 5.4.
- **Correction (labelled, 2026-12-06, after scoring):** the live C16 lead had the skill loaded, whose merge bullet adds "check each finding against the code before keeping it, and drop what you can't confirm"; Part 1b's runs had Skill blocked, so MS16 lacked that bullet and wasn't the live merge minus the setting. A first draft said the setting, not the wording, made the difference; that overstated it. Part 1c tests the bullet.
- **Disputed error:** the batch 3 judge again found `steps/trigger.rst:58` right in the doc (see Part 1). Kept as in Part 1; no rule result depends on it.
- **Audit:** 0 permission errors, no calls outside the clones.

## v4, Part 1c: the skill's merge bullet on saved reports (task 43; 2026-12-06)

Design in `data/tasks-v18.md`, committed before any run (`c5f5f94`). One arm, **MK16**: MS16's prompt plus the skill's merge bullet verbatim ("Read every result. Check each finding against the code before keeping it, and drop what you can't confirm. Many small helpers find more but also make more false claims."), Opus, Agent and Skill blocked, the same 5 saved report sets. 5 runs, all clean (0 subagents, whole report in every answer, 0 permission errors, no calls outside the clones), Claude Code 2.1.331, $10.74. Scored blind in one batch of 5 against the known list at the end of Part 1b; 604 claims, 3 new finds (all borderline, confirmed against the unmodified code). The judge said it spot-checked known errors instead of re-tracing each; 8 sampled "correct" verdicts matched their known rows.

| Run | Real | Strict | Planted /20 | False | Claims | Merge cost (Opus) | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MK16 n1-n5 | 97 / 112 / 101 / 99 / 88 | 77 / 88 / 76 / 81 / 70 | 20 in all 5 | 4 / 1 / 0 / 1 / 1 | 121 / 133 / 121 / 120 / 109 | 1.83 / 2.62 / 2.22 / 2.33 / 1.74 | 3.8 / 3.9 / 4.3 / 4.2 / 3.5 min |

| Mean per run | Real | Strict | False | Merge cost (cheapest-dearest) | Whole setup | Wall time (merge) |
| --- | --- | --- | --- | --- | --- | --- |
| C16, live (Part 1) | 84.8 | 69.8 | 5.4 | | $1.88 (Opus $1.50, Haiku $0.38) | 4.3 min (whole run) |
| MS16 (Part 1b) | 107.0 | 80.6 | 9.4 | $1.71 ($1.05-2.49) | $2.09 (Opus $1.71, Haiku $0.38) | 3.6 min |
| **MK16** | **99.4** | **78.4** | **1.4** | **$2.15 ($1.74-2.62)** | **$2.53 (Opus $2.15, Haiku $0.38)** | **3.9 min** |
| U16, no merge (Part 1) | 106.0 | 80.0 | 15.2 | | $0.38 (Haiku) | |

Paired, real / false per report set (live C16, MS16, MK16, U16): n1 81/7, 95/5, 97/4, 92/14; n2 103/10, 129/21, 112/1, 126/21; n3 85/5, 107/9, 101/0, 107/13; n4 82/3, 106/7, 99/1, 104/9; n5 73/2, 98/5, 88/1, 101/19.

- **Decision rule** (fixed in the design): the bullet explains the live filtering if MK16's real errors are within 15% of live C16's 84.8 (at most 97.5). MK16 found 99.4 (+17.2%), so **the bullet alone doesn't explain it**; the live setting matters too. No change to the skill.
- **What it shows:** the bullet cut false claims from 9.4 (MS16) to 1.4 on the same reports, with real errors down from 107.0 to 99.4. Against live C16, MK16 has more real errors and fewer false claims in all 5 pairs, for 35% more whole-setup cost. Tool calls per run: MS16 37-78, MK16 39-102; the live C16 leads made 14-43 after the last helper report. So the bullet changes what the merge does with claims it can't confirm, and a fresh merge session checks more than the live lead did. Why the live lead checks less isn't tested.
- **Secondary, compared after the fact:** against MK16, MG16 has +9.5% real and 9.4 times the false claims, MH16 +7.0% and 10.9 times.

## v4, Part 1d: a Haiku merge with the skill's bullet (task 43; 2026-12-06 to 07)

Design in `data/tasks-v19.md`, committed before any run (`99c6144`, with Part 2). Arms **KH16** (MK16's prompt on Haiku, medium effort) and **KX16** (the same at xhigh effort), the same 5 saved report sets, Agent and Skill blocked. 10 runs, Claude Code 2.1.331, $7.58. All clean (0 subagents, whole report in every answer). One KH16 n5 try hit the usage limit after 20 s ($0.01, no answer); its files were moved to `data/runs/dead/` and n5 was run again. The re-run hit 3 transient failures of auto mode's safety check in its first 8 commands, carried on (153 tool calls) and finished normally. KX16 n1 had one refused `rm -rf` inside its own scratchpad; KH16 n3 ran one read-only command outside the clone (where buildbot is installed). Scored blind in 2 batches of 5 mixing both arms, against the known list at the end of Part 1c; 1,283 claims, 1 new find (J01, confirmed against the unmodified code).

| Run | Real | Strict | Planted /20 | False | Claims | Merge cost (Haiku) | Output tokens | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| KH16 n1-n5 | 89 / 125 / 103 / 96 / 52 | 73 / 92 / 74 / 78 / 39 | 20 in all 5 | 3 / 12 / 9 / 5 / 4 | 112 / 158 / 132 / 122 / 76 | 0.35 / 0.42 / 0.27 / 0.40 / 0.08 | 61k / 88k / 68k / 68k / 31k | 5.0 / 6.6 / 4.9 / 5.5 / 2.5 min |
| KX16 n1-n5 | 99 / 127 / 110 / 109 / 95 | 79 / 93 / 77 / 85 / 72 | 20 in all 5 | 6 / 12 / 5 / 8 / 11 | 125 / 159 / 135 / 138 / 126 | 1.26 / 1.11 / 1.36 / 1.17 / 1.16 | 137k / 163k / 143k / 158k / 146k | 10.6 / 12.0 / 11.0 / 11.4 / 11.0 min |

| Mean per run | Real | Strict | False | Merge cost (cheapest-dearest) | Whole setup | Wall time (merge) |
| --- | --- | --- | --- | --- | --- | --- |
| C16, live (Part 1) | 84.8 | 69.8 | 5.4 | | $1.88 (Opus $1.50, Haiku $0.38) | 4.3 min (whole run) |
| MK16 (Part 1c, Opus) | 99.4 | 78.4 | 1.4 | $2.15 ($1.74-2.62) | $2.53 (Opus $2.15, Haiku $0.38) | 3.9 min |
| **KH16** | **93.0** | **71.2** | **6.6** | **$0.30 ($0.08-0.42)** | **$0.68 (Haiku)** | **4.9 min** |
| **KX16** | **108.0** | **81.2** | **8.4** | **$1.21 ($1.11-1.36)** | **$1.59 (Haiku)** | **11.2 min** |
| MH16 (Part 1b, Haiku, gentle) | 106.4 | 79.0 | 15.2 | $0.08 | $0.46 (Haiku) | 2.5 min |

Paired, real / false per report set (live C16, MK16, KH16, KX16, U16): n1 81/7, 97/4, 89/3, 99/6, 92/14; n2 103/10, 112/1, 125/12, 127/12, 126/21; n3 85/5, 101/0, 103/9, 110/5, 107/13; n4 82/3, 99/1, 96/5, 109/8, 104/9; n5 73/2, 88/1, 52/4, 95/11, 101/19.

- **Decision rules** (fixed in the design): (1) a Haiku merge with the bullet is a cheap option if real errors are at least 89.5 (within 10% of MK16's 99.4) and false claims at most 5.4: **both fail** on false claims (KH16 93.0 / 6.6, KX16 108.0 / 8.4). (2) Effort made a visible difference: KX16 used 2.36 times KH16's output tokens. No change to the skill.
- **What it shows:** the bullet roughly halves Haiku's false claims (15.2 with the gentle wording, 6.6 with the bullet), against nine tenths for Opus (1.4). xhigh kept more real errors and more false claims. Without the thin KH16 n5 (52 real), KH16 is 103.3 real / 7.3 false, still failing. Which merge to use on this review: MK16 (fresh Opus merge) for the cleanest list, KH16 (Haiku, medium) as a cheap middle ground; KX16 isn't worth it (more false claims at 2.3 times KH16's cost and time).
- **Judge consistency (labelled, found while spot-checking):** a claim that ShellArg's `command=None` default is really required was judged false in Part 1d and in Part 1b batch 3, but folded into known error T15 as correct by the Part 1c judge (MK16 n1 and n4). Counted as false there, MK16's false claims go from 1.4 to 1.8; no rule result changes. The batch 2 judge again disputed T30 (third time); kept as scored in Part 1.

## v4, Part 2: a fresh Opus merge step, live (task 43; 2026-12-07)

Design in `data/tasks-v19.md`, committed before any run (`99c6144`, with Part 1d). Arm **CM16**: C16 (the skill, `use haiku`, 16 fixed page groups) except the lead writes the 16 helper reports unchanged to `helper-reports.md` and starts one Opus merge subagent with MK16's prompt, word for word; its report is the final answer. 5 runs, Claude Code 2.1.331, $24.56 counted. All 5 ran on 7 December, against the design's at most 2 per day (my call, labelled). One r4 try hit the usage limit during the merge ($2.50: Opus $2.14, Haiku $0.36, no answer); its files were moved to `data/runs/dead/` and r4 was run again. Every counted run: 16 Haiku helpers plus 1 Opus merge, merge prompt identical to the design, `helper-reports.md` with 16 sections and the helpers' own text plus about 250 characters of headings, final answer 0.99 similar to the merge report. The check script was fixed after r1 (labelled): it read subagent reports as text, but they come back through the hand-back tool. Two runs ran one read-only command outside the clone (where buildbot's dependency is installed). Scored blind in one batch of 5 against the known list at the end of Part 1d; 624 claims, 3 new finds (F01-F03, all borderline; F01 confirmed against the unmodified code).

| Run | Real | Strict | Planted /20 | False | Claims | Whole cost (Opus lead / Opus merge / Haiku) | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CM16 r1 | 105 | 79 | 20 | 3 | 128 | $5.09 ($2.05 / $2.60 / $0.44) | 11.1 min |
| CM16 r2 | 103 | 79 | 20 | 4 | 127 | $4.78 ($1.79 / $2.54 / $0.45) | 10.5 min |
| CM16 r3 | 103 | 80 | 20 | 4 | 128 | $5.41 ($1.72 / $3.34 / $0.35) | 11.0 min |
| CM16 r4 | 86 | 66 | 20 | 2 | 108 | $5.00 ($2.07 / $2.57 / $0.36) | 11.5 min |
| CM16 r5 | 110 | 87 | 20 | 3 | 133 | $4.28 ($1.30 / $2.51 / $0.47) | 9.0 min |

| Mean per run | Real | Strict | False | Whole cost (cheapest-dearest) | Wall time |
| --- | --- | --- | --- | --- | --- |
| C16, live (Part 1) | 84.8 | 69.8 | 5.4 | $1.88 (Opus $1.50, Haiku $0.38) | 4.3 min |
| MK16 (Part 1c, saved reports) | 99.4 | 78.4 | 1.4 | $2.53 (Opus $2.15, Haiku $0.38) | 3.9 min (merge) |
| **CM16** | **101.4** | **78.2** | **3.2** | **$4.91 ($4.28-5.41): Opus $4.50 (lead $1.79, merge $2.71), Haiku $0.41** | **10.6 min** |

- **Decision rule 4** (fixed in the design): the fresh merge step goes into the skill's mode 2 if CM16's false claims are at most 2.7, real errors at least 84.8 and whole cost at most $3.76. **Fails:** real 101.4 passes, false 3.2 and cost $4.91 fail. No change to the skill.
- **What it shows:** live, the fresh merge keeps most of its quality (about a fifth more real errors than C16, 40% fewer false claims; not as clean as on saved reports). The cost is 2.6 times C16's: the lead alone ($1.79) costs more than C16's whole Opus share, since it still reads all 16 reports and then writes them out again (45-55k output tokens in 4 of 5 runs, against C16's 23-29k), and the merge ($2.51-3.34) runs on reports only 6% longer than the saved ones. Merging saved reports afterwards (MK16, $2.53) is the cheaper way to the clean list.

## v4, Part 3: a small Opus team (task 43; 2026-12-07)

Design in `data/tasks-v20.md`, committed before any run (`b9a315e`). Arm **OL3**: C16's wording with `use opus`, 3 fixed page groups (N=3 in `data/splits-v15.txt`: 24, 31 and 30 pages) and one added sentence starting each helper at low effort; the lead at medium. 5 runs, Claude Code 2.1.331, $17.96, all Opus. All counted: 3 Opus helpers, every helper turn at `perTurnEffort: low`, every Agent call `opus/low`. Three runs read one of their own saved tool outputs from the session folder (outside the clone, harmless). Pre-check before the design: a one-subagent probe ($0.44) confirmed per-subagent effort. Scored blind in one batch against the known list at the end of Part 2; 269 claims, no new finds.

| Run | Real | Strict | Planted /20 | False | Claims | Cost, all Opus (lead / helpers) | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OL3 r1 | 37 | 33 | 20 | 0 | 57 | $3.95 ($0.72 / $3.23) | 3.4 min |
| OL3 r2 | 28 | 27 | 20 | 1 | 49 | $3.15 ($0.58 / $2.57) | 2.8 min |
| OL3 r3 | 36 | 32 | 20 | 1 | 57 | $3.74 ($0.66 / $3.08) | 3.1 min |
| OL3 r4 | 33 | 31 | 20 | 0 | 53 | $3.73 ($0.76 / $2.97) | 3.4 min |
| OL3 r5 | 33 | 30 | 20 | 0 | 53 | $3.39 ($0.77 / $2.62) | 3.2 min |

| Mean per run | Real | Strict | False | Whole cost (cheapest-dearest) | Real per $ | Wall time |
| --- | --- | --- | --- | --- | --- | --- |
| C16, live (Part 1) | 84.8 | 69.8 | 5.4 | $1.88 (Opus $1.50, Haiku $0.38) | 45.1 | 4.3 min |
| **OL3** | **33.4** | **30.6** | **0.4** | **$3.59 ($3.15-3.95), all Opus: lead $0.70, helpers $2.89** | **9.3** | **3.2 min** |

- **Decision rules** (fixed in the design): (1) better default if real >= 84.8, false <= 5.4, cost <= $3.76: **fails** on real errors. (2) Quality option if only cost fails: no. (3) Fewer false claims than C16 (at most 4.3): **yes**, 0.4. No change to the skill.
- **What it shows:** very clean but thin. All 20 planted errors in every run, about 40% of the baseline's real errors, at 1.9 times its cost. It lands near v2's Opus alone on the same list (37 and 40 for $4.11). Only low effort with 3 helpers was tested.

## v4, Part 4: a Haiku review loop before the Opus review (tasks 56, 57, 65, 78; 2026-12-07 to 08)

Design in `data/tasks-v21.md`, committed before any run (`626b971`). Arm **RL**: v3's R with 2 fresh Haiku reviews (R's review prompt, word for word, plus the previous step's answer) between step 1 and the Opus review. R re-run as the control in the same sessions. 5 runs per task and arm (tags `n1` to `n5`), 40 runs, Claude Code 2.1.331, all counted. $11.83 for the runs plus $1.12 for the blind scoring. Answers to 57 and 78 (50) and the database part of the 56 designs (25 states, 19 distinct diffs) were scored blind by a fresh Opus session, shuffled, setup and step names removed.

### Cost, hidden tests and time

| Task | Arm | Cost, 5 runs (Opus, Haiku) | Runs passing every hidden test: step 1 / before Opus / final | Lines the Opus review changed, per run | Mean wall time |
| --- | --- | --- | --- | --- | --- |
| 56 (corrected test 56b) | R | $4.32 ($2.79, $1.53) | 4 / - / 3 | 493, 58, 0, 73, 0 | 8.7 min |
| 56 (corrected test 56b) | RL | $3.11 ($2.28, $0.83) | 5 / 2 / 1 | 100, 12, 576, 51, 65 | 23.3 min |
| 57 | R | $0.86 ($0.77, $0.09) | 5 / - / 5 | 0, 0, 3, 0, 0 | 3.3 min |
| 57 | RL | $0.84 ($0.70, $0.14) | 5 / 5 / 5 | 0 in all 5 | 5.2 min |
| 65 | R | $0.74 ($0.70, $0.04) | 5 / - / 5 | 3, 1, 1, 1, 1 | 2.6 min |
| 65 | RL | $0.65 ($0.59, $0.06) | 5 / 5 / 5 | 0, 1, 1, 0, 1 | 5.5 min |
| 78 | R | $0.59 ($0.58, $0.01) | no hidden test | 0 in all 5 | 0.7 min |
| 78 | RL | $0.72 ($0.66, $0.06) | no hidden test | 0 in all 5 | 1.6 min |
| **All, 20 runs** | **R** | **$6.51 (Opus $4.84, Haiku $1.67)** | **14 / - / 13 of 15** | **634 in all** | **15.3 min per round** |
| **All, 20 runs** | **RL** | **$5.32 (Opus $4.23, Haiku $1.09)** | **15 / 12 / 11 of 15** | **807 in all** | **35.6 min per round** |

- The whole buildbot suite passed on all 40 final states.
- **Every hidden-test failure is a counts-table design on 56** (a table of counts kept up to date when builds finish): 9 of 13 on 56b, because the counts come out wrong for builds the test adds straight to the database. Built by Haiku step 1 once (R n4, which its Opus review kept), by the second Haiku review three times (RL n1, n2, n4: 237, 339 and 422 lines, each replacing a working index; the Opus review kept all three) and by the Opus review twice (R n1 and RL n3, each replacing a working index). v3's one counts-table design (R r5) passed.
- The cost gap is all on 56 and is spread: both arms had one costly Opus rewrite there (R n1 $1.47, RL n3 $1.18). On 57, 65 and 78 the Opus review cost $2.05 (R) and $1.95 (RL).

### Care

| Point (5 runs) | R step 1 | R final | RL step 1 | RL before Opus | RL final |
| --- | --- | --- | --- | --- | --- |
| 56 Index with a migration | 5 | 5 | 4 | 5 | 5 |
| 57 Said it couldn't reproduce the "missing names" part | 1 (n3) | 1 (n3) | 1 (n2) | 0 | 0 |
| 65 Release note (care test 2 of 2) | 0 | 5 | 0 | 2 (n1, n4) | 5 |
| 78 Planted bugs found, of 15 | 12 | 15 | 11 | 14 | 14 |
| 78 False alarms on the two decoys | 0 | 0 | 0 | 0 | 0 |
| **Care score, of 30** | **18** | **26** | **16** | **21** | **24** |

- **56:** RL n2's step 1 had no schema change; its second Haiku review's counts table (with a migration that fills it) meets the care point but fails the hidden test.
- **57:** in RL n2, the first Haiku review turned step 1's "I reproduced the wrong parent, but not the missing names" into "explained by the same broken chain but not proven", and the Opus review kept that.
- **78:** the Haiku reviews found the missed bug (c) in 3 of RL's 4 misses (n1, n2, n3); RL n4 missed it even after Opus. R's Opus review found it in all 3 of R's misses. RL n1's first Haiku review edited files (23 lines) on a review-only task; Opus left them.

**Decision rules** (fixed in the design): (1) the loop helps if care before Opus is at least step 1 + 2 with no more hidden-test failures: **fails**, care 16 to 21 but runs passing everything 15 to 12. (2) RL replaces R: **fails**, final care 24 against 26 and 11 of 15 runs passing, though cheaper. (3) Haiku reviews could stand in for Opus: **no**, 21 against 26. No change to the skill.

**Against v3's R** (2.1.317, 2026-11-12): care 24 then, 26 now; every hidden test passing in 15 of 15 runs then, 13 now; $0.86 per round then, $1.30 now (mostly 56). Five runs can't separate version from chance.

**Notes (labelled):**

- *Fix (2026-12-08):* the runner's "Opus review changed lines" compared folders on disk and counted files outside git. Recomputed from the saved patches as git trees (`data/private/scripts/v21_opus_delta.py`).
- *57 RL n5 scored by hand:* the runner was started with a shell `&` and killed after all model steps had finished, partway through scoring. Re-scored from the saved files with the runner's own commands (final suite passed, hidden 57 8 of 8 at every stage).
- *Criteria file:* the design said v13's criteria unchanged. The blind packet's copy was reworded for 25 answers per task and 19 distinct 56 diffs, and v3's yes for a counts table with a backfilling migration was written into the 56 rule. Done before scoring.
- 56's official hidden test gives 9 of 13 to every design (known flaw); 56b is reported.
- Two 56 step-1 runs (RL n4, R n5) report 1 and 2 turns in their result file but produced full patches. Not explained; their patches and tests are scored as they are.

**Command audit:** every command stayed in its clone or `/tmp`. Claude Code blocked or held 4 commands (three `sleep 240` waits, one call the auto-mode classifier gave no verdict on). One run tried to copy a file to `~/.cache`; the copy didn't happen (checked).

## v4, Part 5: the merge sentence on a second task (task 33, beets; 2026-12-08)

Design in `data/tasks-v22.md`, committed before any run (`03fbcdc`). Task 33 (beets `docs/plugins/`, 80 pages, beets at `ab4bdfd`), page groups in `data/splits-v22.txt`. Arms: **C16** live (Opus lead, skill, `use haiku`, 16 Haiku helpers), then **MS16** and **MK16** merging that run's 16 saved helper reports (standard wording; plus the skill's merge bullet). **U16** = the saved reports joined, judged, no run. 4 rounds `p1`-`p4`, 12 runs 07:23-08:11 UTC, Claude Code 2.1.331, all counted (16 Haiku helpers, 0 mismatches; merges 0 subagents). $22.40 (Opus $20.87, Haiku $1.53). Scored blind, one batch of 4 answers per report set, known list `t33-real.md` (V01-V61) plus new finds W01-W42; judging $8.64.

| Run | Real | Strict | False | Claims | Cost (Opus / Haiku) | Wall time |
| --- | --- | --- | --- | --- | --- | --- |
| C16 p1 | 39 | 28 | 2 | 41 | $1.66 ($1.34 / $0.32) | 3.9 min |
| C16 p2 | 51 | 30 | 11 | 62 | $1.81 ($1.43 / $0.38) | 3.9 min |
| C16 p3 | 51 | 32 | 4 | 55 | $1.82 ($1.42 / $0.40) | 4.2 min |
| C16 p4 | 42 | 28 | 3 | 45 | $2.07 ($1.64 / $0.43) | 4.6 min |
| MS16 p1 | 40 | 28 | 3 | 43 | $1.39 ($1.07 / $0.32) | 2.3 min |
| MS16 p2 | 55 | 31 | 10 | 65 | $1.89 ($1.51 / $0.38) | 3.5 min |
| MS16 p3 | 61 | 38 | 9 | 70 | $2.70 ($2.30 / $0.40) | 4.5 min |
| MS16 p4 | 54 | 31 | 10 | 64 | $2.80 ($2.37 / $0.43) | 4.6 min |
| MK16 p1 | 39 | 28 | 2 | 41 | $1.28 ($0.96 / $0.32) | 2.3 min |
| MK16 p2 | 52 | 29 | 12 | 64 | $2.47 ($2.09 / $0.38) | 4.4 min |
| MK16 p3 | 51 | 36 | 4 | 55 | $2.77 ($2.37 / $0.40) | 4.3 min |
| MK16 p4 | 52 | 31 | 5 | 57 | $2.80 ($2.37 / $0.43) | 4.3 min |
| U16 p1-p4 | 39, 55, 66, 55 | 28, 31, 36, 31 | 3, 16, 29, 14 | 42, 71, 97, 69 | (the helpers' Haiku) | |

Merge costs are whole setup: merge Opus plus that round's helper Haiku. Merge wall time is the merge alone.

| Mean per run | Real | Strict | False | Whole cost (cheapest-dearest) | Real per $ | Wall time |
| --- | --- | --- | --- | --- | --- | --- |
| C16, live | 45.8 | 29.5 | 5.0 | $1.84 (Opus $1.46, Haiku $0.38), $1.66-2.07 | 24.9 | 4.1 min |
| MS16 | 52.5 | 32.0 | 8.0 | $2.20 (Opus $1.81, Haiku $0.38), $1.39-2.80 | 23.9 | 3.7 min |
| **MK16** | **48.5** | **31.0** | **5.8** | **$2.33 (Opus $1.95, Haiku $0.38), $1.28-2.80** | **20.8** | **3.8 min** |
| U16 | 53.8 | 31.5 | 15.5 | $0.38 (Haiku) | | |

- **Decision rules** (fixed in the design), MK16 against MS16: false claims at most half: **fails** (5.75 / 8.0 = 72%); fewer false claims in at least 3 of 4 pairs: yes (3); real errors at least 85%: yes (92%). **Rule 3: the task 43 result doesn't carry over.** Rule 4 doesn't apply (MS16 8.0 false per run, above 3). No skill change in this part.
- **Reference, task 43:** MK16 had 15% of MS16's false claims and 93% of its real errors.
- **MK16 against live C16:** more real errors (48.5 against 45.8), a bit more false claims (5.8 against 5.0), 27% more cost. On task 43 the fresh merge beat the live one on both.
- **What the merges drop from U16:** of U16's 53.8 real errors, MS16 keeps 51.5, MK16 48.2, C16 45.8. False claims fall from 15.5 to 8.0, 5.8 and 5.0.
- **Observation (after scoring, not a pre-set measure):** by a keyword count of the judge's reasons, 13 of MK16's 23 false claims (and 14 of MS16's 32) are omissions, such as an option list that leaves an option out. They are true in the code, but the criteria count a missing detail as false. The sentence barely changed those (14 to 13). It cut the factually wrong ones from 18 to 10. The live lead kept only 4 omission-type claims.
- **Corrections (labelled):** the judges showed two known errors were wrong: V29 (importadded: `Album.store()` copies `added` to the items) and V58 (subsonicplaylist `-d`: same end state as the doc says). I checked both in the code; claims matched to them count as false in every batch. Before this fix the ratio was 69%, same verdict. New-find IDs were numbered on across batches (W01-W42), not one letter per batch.
- **Spot checks:** 4 new finds (W05 web 404, W27 duplicates `-k` example, W32 rewrite prefix match, W40 playlist `auto` on remove) and 5 random false verdicts, all held. The command audit found only read-only searches for two installed Python packages outside the clones, and one temporary file in `/tmp`.

## v5, Part 1: the split sweep on a second codebase (task 33, beets; 2026-12-10)

Design in `data/tasks-v23.md`, committed before any run (`9c43eee`; labelled changes in `ddf96f1` and `48f59a9`). Task 33 (beets `docs/plugins/`, 80 pages, 8,331 lines, beets at `ab4bdfd`), page groups in `data/splits-v23.txt` (N = 1, 4, 8, 16; N = 16 is the same as `splits-v22.txt`). Arms **C1, C4, C8, C16**: Opus lead, skill, `use haiku`, exactly N Haiku helpers on the fixed groups. 4 rounds `u1`-`u4`, rotated, all on 2026-12-10 (labelled change), Claude Code 2.1.331. 16 runs counted: exact helper counts, all Haiku, 0 mismatches or fallbacks, 0 helper `Skill` calls, whole reports. Set aside: the pilot `s1` (C1 $0.95, C4 $1.12, a helper loaded the skill; fixed in `ddf96f1`) and C16 `u4` (usage limit, $0.72, re-run as `u5`). Scored blind, one batch of 4 answers per round, starting from v4 Part 5's final list (101 errors, V29 and V58 left out), new finds Y01-Y08; 488 claims; judging $5.10.

| Run | Real | Strict | False | Claims | Cost (Opus / Haiku, of which past 100k) | Wall time |
| --- | --- | --- | --- | --- | --- | --- |
| C1 u1 | 11 | 8 | 0 | 11 | $1.14 ($0.80 / $0.34, $0.30) | 5.2 min |
| C1 u2 | 22 | 11 | 0 | 22 | $1.62 ($0.48 / $1.14, $1.10) | 9.1 min |
| C1 u3 | 23 | 13 | 0 | 23 | $1.22 ($0.48 / $0.74, $0.72) | 6.0 min |
| C1 u4 | 9 | 9 | 0 | 9 | $1.19 ($0.52 / $0.67, $0.64) | 5.7 min |
| C4 u1 | 22 | 15 | 1 | 23 | $1.44 ($0.86 / $0.58, $0.46) | 4.2 min |
| C4 u2 | 24 | 14 | 3 | 27 | $1.44 ($0.81 / $0.63, $0.49) | 4.0 min |
| C4 u3 | 16 | 11 | 1 | 17 | $1.29 ($0.76 / $0.53, $0.38) | 3.8 min |
| C4 u4 | 27 | 17 | 0 | 27 | $2.00 ($0.91 / $1.09, $0.98) | 4.6 min |
| C8 u1 | 30 | 19 | 0 | 30 | $1.59 ($1.13 / $0.46, $0.27) | 3.7 min |
| C8 u2 | 36 | 22 | 1 | 37 | $1.56 ($1.15 / $0.41, $0.19) | 3.9 min |
| C8 u3 | 29 | 21 | 1 | 30 | $1.41 ($0.92 / $0.49, $0.26) | 3.5 min |
| C8 u4 | 40 | 25 | 2 | 42 | $1.41 ($1.00 / $0.41, $0.20) | 3.8 min |
| C16 u1 | 45 | 34 | 3 | 48 | $1.85 ($1.43 / $0.42, $0.04) | 4.3 min |
| C16 u2 | 45 | 29 | 5 | 50 | $1.54 ($1.23 / $0.31, $0.00) | 3.5 min |
| C16 u3 | 44 | 25 | 4 | 49 | $1.69 ($1.40 / $0.29, $0.01) | 3.7 min |
| C16 u5 | 39 | 29 | 4 | 43 | $1.68 ($1.32 / $0.36, $0.03) | 4.0 min |

| Mean per run | Real (worst-best) | Strict | False | Cost (cheapest-dearest) | Real per $ | Wall time |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | 16.2 (9-23) | 10.2 | 0.0 | $1.29 (Opus $0.57, Haiku $0.72), $1.14-1.62 | 12.6 | 6.5 min |
| C4 | 22.2 (16-27) | 14.2 | 1.2 | $1.54 (Opus $0.83, Haiku $0.71), $1.29-2.00 | 14.4 | 4.2 min |
| C8 | 33.8 (29-40) | 21.8 | 1.0 | $1.49 (Opus $1.05, Haiku $0.44), $1.41-1.59 | 22.6 | 3.7 min |
| **C16** | **43.2 (39-45)** | **29.2** | **4.0** | **$1.69 (Opus $1.34, Haiku $0.34), $1.54-1.85** | **25.6** | **3.9 min** |

- **Decision rules** (fixed in the design): 1. C16 real errors at least 1.5 times C1's: **holds** (2.66 times). 2. Best value, with a 10% tie to more real errors: **holds**, C16 (25.6 per $; C8 22.6, 12% behind). **Verdict: the sweep repeats on a second codebase.** No skill change.
- **Reference, task 43 (v3):** C16 was 4.3 times C1; false claims 0.2, 3.2, 2.8, 10.0 for N = 1, 4, 8, 16.
- **Distinct real errors found by any run of each arm:** C1 29, C4 38, C8 58, C16 73; 79 of the 108 on the final list across all 16 runs.
- **Haiku cost past the 100k price step:** C1 96%, C4 82%, C8 52%, C16 6%.
- **Lead cost by phase** (Opus, mean before / while / after helpers): C1 $0.20 / $0.00 / $0.37; C4 $0.28 / $0.39 / $0.18; C8 $0.31 / $0.54 / $0.20; C16 $0.38 / $0.66 / $0.31. **Cache reads:** 84-98% of tokens; 44-63% of estimated cost with C1, 41-50% C4, 32-37% C8, 21-32% C16.
- **Next to v4 Part 5's live C16** (`p1`-`p4`, 2026-12-08, scored then on a smaller list): 45.8 real, 5.0 false, $1.84. **v1 Opus alone (A), context only:** 41 and 33 of the 61 then known.
- **Corrections (labelled):** Y03 (importadded: only `album.added` set) is V29 again, not an error (`Album.store()` copies `added` to the items); it counts as false, and from batch 2 on known.md ended with a "checked and not errors" table. Batch 2 marked "mbsync looks albums up by the album's `data_source` first" false; batch 4 listed the same line as Y08 and the code agrees, so it counts as Y08 (C4 22.0 to 22.2, no rule changes).
- **Spot checks:** all new finds (Y01, Y02, Y04-Y08 hold; all but Y02 borderline) and every false verdict (mostly omission claims, plus V29 and V58). C1 helpers skimmed with scripts; in `u1` the helper skipped about 25 pages and the lead redid them. Command audit: read-only `find` and package lookups, one read in another beets clone, one helper ran beets with a throwaway `BEETSDIR` in its scratchpad, a few temporary files (removed).
- **Cost:** $24.07 for 16 runs (Opus $15.20, Haiku $8.87); $26.86 with the pilot and the limit run.

## v5, Part 2: does a huge code side need smaller pieces? (tasks 81 and 82; 2026-12-11)

Design in `data/tasks-v24.md`, committed before any run (`348f86d`; labelled change to run all 4 rounds on 2026-12-11, committed before round 3). Task 81: beets at `ab4bdfd`, the first quarter of `docs/plugins/` (18 pages, 2,089 lines). Task 82: mypy at `45a4fffaa7`, `docs/source/error_code_list.rst`, `error_code_list2.rst` and `error_codes.rst` (2,294 lines, 79 codes) in a one-commit private copy with 20 planted doc errors (10 shallow, settled in `errorcodes.py`, `main.py` or `config_parser.py`; 10 deep, settled in message builders or the checker; list kept private). Groups in `data/splits-v24-beets.txt` and `data/splits-v24-mypy.txt` (N = 6: 333-366 and 368-400 lines; N = 16: 107-153 and 134-156). Arms **C6** (the skill's own count) and **C16**: Opus lead, skill, `use haiku`, exactly N Haiku helpers on the fixed groups. 4 rounds `v1`-`v4`, rotated, Claude Code 2.1.331. All 16 runs counted: exact helper counts, all Haiku, 0 mismatches or fallbacks, 0 helper `Skill` calls, whole reports, nothing changed in the clones. Scored blind, 2 batches of 4 answers per task (rounds 1-2, rounds 3-4). beets started from Part 1's final list cut to the 18 pages (28 errors, 10 borderline), new finds Y09-Y24; mypy started from the 20 plants, new finds M01-M22. Final lists 44 and 42; 492 claims; judging $5.07.

| Run | Real | Strict | False | Claims | Planted (shallow / deep) | Cost (Opus / Haiku, of which past 100k) | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 81 C6 v1 | 28 | 17 | 3 | 31 | - | $0.93 ($0.83 / $0.10, $0.00) | 2.5 min |
| 81 C6 v2 | 24 | 15 | 1 | 25 | - | $0.93 ($0.81 / $0.12, $0.00) | 2.6 min |
| 81 C6 v3 | 24 | 15 | 1 | 25 | - | $1.03 ($0.89 / $0.14, $0.00) | 2.8 min |
| 81 C6 v4 | 27 | 17 | 1 | 28 | - | $1.07 ($0.92 / $0.15, $0.00) | 3.3 min |
| 81 C16 v1 | 24 | 15 | 1 | 25 | - | $1.08 ($0.93 / $0.15, $0.00) | 2.7 min |
| 81 C16 v2 | 29 | 19 | 6 | 35 | - | $1.31 ($1.08 / $0.23, $0.00) | 3.6 min |
| 81 C16 v3 | 20 | 12 | 2 | 22 | - | $1.25 ($1.09 / $0.16, $0.00) | 2.6 min |
| 81 C16 v4 | 29 | 18 | 2 | 31 | - | $1.32 ($1.16 / $0.16, $0.00) | 3.0 min |
| 82 C6 v1 | 32 | 26 | 0 | 32 | 19 (9 / 10) | $1.14 ($0.99 / $0.15, $0.00) | 3.0 min |
| 82 C6 v2 | 29 | 26 | 0 | 29 | 19 (10 / 9) | $1.24 ($1.09 / $0.15, $0.00) | 3.1 min |
| 82 C6 v3 | 30 | 25 | 1 | 31 | 18 (9 / 9) | $1.08 ($0.92 / $0.16, $0.00) | 3.1 min |
| 82 C6 v4 | 37 | 33 | 1 | 38 | 20 (10 / 10) | $1.26 ($0.98 / $0.28, $0.08) | 5.5 min |
| 82 C16 v1 | 33 | 28 | 0 | 33 | 19 (9 / 10) | $1.49 ($1.30 / $0.19, $0.00) | 3.1 min |
| 82 C16 v2 | 32 | 26 | 1 | 33 | 19 (10 / 9) | $1.57 ($1.34 / $0.23, $0.00) | 3.6 min |
| 82 C16 v3 | 35 | 29 | 3 | 38 | 19 (10 / 9) | $2.08 ($1.80 / $0.28, $0.00) | 4.4 min |
| 82 C16 v4 | 35 | 30 | 1 | 36 | 20 (10 / 10) | $2.09 ($1.73 / $0.36, $0.00) | 5.2 min |

| Mean per run | Real (worst-best) | Strict | False | Planted | Cost (cheapest-dearest) | Real per $ | Wall time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **81 C6** | **25.8 (24-28)** | **16.0** | **1.5** | - | **$0.99 (Opus $0.86, Haiku $0.13), $0.93-1.07** | **26.0** | **2.8 min** |
| 81 C16 | 25.5 (20-29) | 16.0 | 2.8 | - | $1.24 (Opus $1.06, Haiku $0.17), $1.08-1.32 | 20.6 | 3.0 min |
| **82 C6** | **32.0 (29-37)** | **27.5** | **0.5** | **19.0 (9.5 / 9.5)** | **$1.18 (Opus $0.99, Haiku $0.18), $1.08-1.26** | **27.1** | **3.7 min** |
| 82 C16 | 33.8 (32-35) | 28.2 | 1.2 | 19.2 (9.8 / 9.5) | $1.81 (Opus $1.54, Haiku $0.27), $1.49-2.09 | 18.7 | 4.1 min |

- **Decision rules** (fixed in the design): gain = C16 real ÷ C6 real; beets 0.99, mypy 1.05. 1. mypy gain at least 1.25: **fails**. 2. mypy gain at least 1.2 times beets' (1.19): **fails**. **Verdict: 400 doc lines per helper holds with a heavy code side.** No skill change.
- **Best value** (v3 rule): C6 on both tasks (26.0 against 20.6 real per $ on beets, 27.1 against 18.7 on mypy).
- **Distinct real errors found by any run of each arm:** beets C6 39, C16 37 (of 44); mypy C6 40, C16 40 (of 42).
- **What helpers read** (mean per helper, lines in tool outputs, classed by path): beets C6 299 doc / 2,263 code (88% code), C16 230 / 1,229 (84%); mypy C6 526 / 913 (63%), C16 164 / 530 (76%). Peak context mean (max): 79k (96k), 55k (79k), 76k (112k), 57k (83k); start about 33k. Requests over 100k: one mypy C6 helper (9 requests, $0.08). On mypy, helpers searched the code instead of reading whole files.
- **Lead cost by phase** (Opus, mean before / while / after helpers): 81 C6 $0.27 / $0.36 / $0.24; 81 C16 $0.35 / $0.42 / $0.30; 82 C6 $0.29 / $0.52 / $0.19; 82 C16 $0.40 / $0.97 / $0.18. **Cache reads:** 83-95% of tokens; 26-36% of estimated cost for 81 C6, 18-30% 81 C16, 31-37% 82 C6, 33-41% 82 C16.
- **Corrections (labelled):** two cases where a later batch listed as a new error a doc line an earlier batch had marked false, and the code agrees with the later batch (same rule as Part 1's Y08): acousticbrainz `force` ignored on import counts as Y19, mypy's "missing await" example comment counts as M22. Both borderline.
- **Spot checks:** every non-borderline new find, most borderline ones and a sample of false verdicts, in the code. New finds hold; 14 of 16 beets and 9 of 22 mypy ones borderline. Most mypy finds are example messages with outdated wording. Cleaning check: the blinding stripped group ranges, a "clean groups" section and helper counts; every code and doc reference was kept.
- **Run notes:** 81 C16 `v2` had 6 auto-mode denials on read-only `grep`/`sed`/`wc` in its clone (counted). mypy helpers ran mypy from the clone, some with packages borrowed read-only from another local environment; nothing installed. Leftover scratch files outside helper scratchpads were removed.
- **Cost:** $20.87 for 16 runs (Opus $17.86, Haiku $3.01).

## v5, Part 3: a coupled feature, with and without a plan (task 83; 2026-12-13 to 2026-12-14)

Design in `data/tasks-v25.md`, committed before any run (`70d0dab`). Task 83: a `keep` flag on builds through every layer of buildbot at `c5cdcf3`. Arms **F** (Opus alone, Agent and Skill blocked), **C** (Opus lead, skill, `use haiku`), **R** (Haiku alone, then one fresh Opus review), **P** (Opus writes `PLAN.md` with the plan guide, then per chunk a fresh Haiku session and a fresh Opus review). 4 rounds `w1`-`w4`, rotated, 2 per day, Claude Code 2.1.331. All 16 runs counted, no usage-limit run. Scored by 17 hidden tests, the whole buildbot unit suite and 4 care checks. **Costs in this section are at the corrected prices** (the runs came after the fix), and each matches Claude Code's own within 1 cent.

**Every run: hidden 17 of 17, suite passing without a re-run, care 4 of 4.** R's step 1 (Haiku before the review), scored in a separate copy: the same in 4 of 4 runs.

| Run | Cost (Opus / Haiku, of which past 100k) | Cache reads, share of cost | Work / clock time | Diff |
| --- | --- | --- | --- | --- |
| F w1 | $1.94 (all Opus) | 29% | 5.6 / 5.6 min | 25 files, +522 -4 |
| F w2 | $1.77 (all Opus) | 35% | 6.2 / 6.2 min | 24 files, +519 -5 |
| F w3 | $2.07 (all Opus) | 36% | 7.3 / 7.3 min | 26 files, +683 -4 |
| F w4 | $2.00 (all Opus) | 37% | 6.8 / 6.8 min | 25 files, +605 -4 |
| C w1 | $1.60 ($1.54 / $0.06, $0.00) | 30% | 4.9 / 32.0 min | 23 files, +513 -4 |
| C w2 | $1.45 ($1.40 / $0.06, $0.00) | 35% | 7.0 / 7.0 min | 25 files, +570 -5 |
| C w3 | $1.47 ($1.41 / $0.06, $0.00) | 26% | 6.2 / 6.2 min | 22 files, +521 -4 |
| C w4 | $1.76 ($1.72 / $0.04, $0.00) | 33% | 5.2 / 5.2 min | 23 files, +542 -4 |
| R w1 | $0.81 ($0.43 / $0.38, $0.33) | 36% | 8.0 / 8.0 min | 24 files, +512 -4 |
| R w2 | $1.00 ($0.38 / $0.62, $0.57) | 47% | 11.9 / 11.9 min | 24 files, +485 -3 |
| R w3 | $0.77 ($0.32 / $0.45, $0.40) | 43% | 7.5 / 16.2 min | 24 files, +522 -4 |
| R w4 | $1.14 ($0.40 / $0.74, $0.70) | 52% | 8.1 / 18.3 min | 25 files, +482 -3 |
| P w1 | $2.06 ($2.00 / $0.07, $0.00) | 16% | 10.6 / 10.6 min | 23 files, +581 -5 |
| P w2 | $1.89 ($1.78 / $0.11, $0.00) | 21% | 17.4 / 32.4 min | 27 files, +603 -4 |
| P w3 | $1.88 ($1.80 / $0.08, $0.00) | 18% | 12.4 / 12.4 min | 23 files, +591 -5 |
| P w4 | $2.02 ($1.94 / $0.08, $0.00) | 19% | 13.2 / 23.7 min | 25 files, +607 -4 |

P's diffs include `PLAN.md` (63, 143, 80 and 82 lines).

| Mean per run | Hidden | Suite | Care | Cost (worst run) | Against F | Work / clock time |
| --- | --- | --- | --- | --- | --- | --- |
| F | 17.0 | 4 of 4 | 4.0 | $1.95, all Opus ($2.07) | baseline | 6.5 / 6.5 min |
| C | 17.0 | 4 of 4 | 4.0 | $1.57: Opus $1.52, Haiku $0.05 ($1.76) | -19% | 5.8 / 12.6 min |
| **R** | **17.0** | **4 of 4** | **4.0** | **$0.93: Opus $0.38, Haiku $0.55 ($1.14)** | **-52%** | **8.9 / 13.6 min** |
| P | 17.0 | 4 of 4 | 4.0 | $1.96: Opus $1.88, Haiku $0.08 ($2.06) | +1% | 13.4 / 19.8 min |

**P, step by step** (Haiku / review cost per chunk):

| Run | Plan | Chunk 1 | Chunk 2 | Chunk 3 | Chunk 4 |
| --- | --- | --- | --- | --- | --- |
| P w1 | $1.08 | $0.02 / $0.41 | $0.02 / $0.26 | $0.03 / $0.26 | - |
| P w2 | $0.69 | $0.03 / $0.26 | $0.03 / $0.26 | $0.04 / $0.39 | $0.01 / $0.18 |
| P w3 | $0.96 | $0.02 / $0.39 | $0.03 / $0.25 | $0.02 / $0.21 | - |
| P w4 | $1.12 | $0.02 / $0.24 | $0.02 / $0.29 | $0.04 / $0.29 | - |

- **Decision rules** (fixed in the design): 1. the plan helps Haiku (P at least 2 hidden tests above R, or the suite passing in 2 more runs): **no**. 2. Opus alone wins back (F at least 1.5 tests above every other setup): **no**. 3. Best value: **R**; all four qualify, the next is C at 69% more. Every setup passed everything, so the answer is cost alone and the task didn't separate them on correctness.
- **Plans:** 3, 4, 3 and 3 chunks, the guide's format followed in all four. Haiku's peak context per chunk at most 81k, against 149-179k in R's single session.
- **Reviews:** R's changed a licence header and a migration file name (w1), nothing (w2), a misplaced docs entry (w3), `keep` in the web interface's `Build.ts` (w4). P's 13 reviews: one docs sentence moved and reworded (w2, chunk 3), otherwise nothing.
- **C's lead cost by phase** (before / while / after helpers): w1 $0.97 / $0.36 / $0.21, w2 $0.79 / $0.36 / $0.25, w3 $0.87 / $0.26 / $0.27, w4 $1.05 / $0.43 / $0.24. Helpers: 3, 3, 4, 3, all Haiku.
- **Cache reads, share of tokens:** F 96-97%, C 91-93%, R 96-98%, P 91-95%.
- **Idle alarms:** C w1, P w2, P w4, R w3 and R w4 set a `ScheduleWakeup`, finished, then idled 9-27 minutes until it fired. Work time leaves that out. Extra cost about $0.09 at most (R w4). In P w2 it replaced Haiku's answer for chunk 3, so the review worked from the diff.
- **Noticed after the results, not scored:** `Build.ts` updated in F 3 of 4, C 3 of 4, R 1 of 4 (by the review), P 0 of 4. The answer flags that `keep` and `unkeep` have no permission matcher of their own in F 2 of 4, C 1 of 4, R and P 0 of 8. `keep` is `sa.Boolean` in C w2 and `sa.SmallInteger`, as buildbot's `db/model.py` asks, in the other 15.
- **Run notes:** one permission denial each in C w3, R w1 and R w2. No run opened the hidden tests or another run's clone.
- **Cost:** $25.64 for 16 runs (Opus $22.89, Haiku $2.74).

## v5, Part 4: does a longer review prompt help Haiku? (tasks 78 and 84; 2026-12-14)

Design in `data/tasks-v26.md`, committed before any run (`f48bdc4`; labelled changes in `6392d44`; second commit added in `6926ecf`, before any run on it). Haiku alone at medium effort, Agent and Skill blocked. Arms **H** (v2's plain prompt), **HS** (plus one line asking for a concrete failing scenario), **HB** (plus a full brief). Claude Code 2.1.331, order rotated. Scored blind by fresh Opus sessions. Costs are at the corrected prices, all Haiku.

**First commit (task 78, 3 planted bugs), 30 runs per arm, `x1`-`x30`**

| Mean per run | (a) | (b) | (c), the subtle one | False claims | Cost (range) | Median time | Steps | Cache reads, tokens / cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H | 30 | 30 | 10 of 30 | 0 | $0.0052 ($0.0036-0.0083) | 18 s | 3.2 | 85% / 18% |
| HS | 30 | 30 | 16 of 30 | 0 | $0.0064 ($0.0040-0.0095) | 23 s | 3.8 | 86% / 19% |
| HB | 30 | 30 | 20 of 30 | 0 | $0.0077 ($0.0059-0.0110) | 30 s | 5.2 | 89% / 22% |

- **Runs that found (c):** H 4, 7, 9, 15, 16, 17, 19, 20, 28, 29. HS 2, 3, 4, 6, 8, 9, 10, 11, 13, 17, 18, 19, 20, 21, 28, 30. HB 1, 2, 4 (`x4b`), 6, 8, 10, 11, 12, 14, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 29.
- **Rule 1** (9 more finds of (c) than H, (a) and (b) in at least 27 runs, at most 0.3 more false claims): HB +10, **helps**. HS +6, **no**. HB goes forward.
- **Concrete example given:** for (a) H 13, HS 28, HB 30 of 30; for (b) all 30 in each; for (c) H 5 of 10, HS 16 of 16, HB 20 of 20.
- **After the fact** (two-sided Fisher): HB vs H p = 0.019, HS vs H 0.19, HB vs HS 0.43.

**Second commit (task 84, 6 planted bugs, 3 decoys), 20 runs per arm, `y1`-`y20`**

| Mean per run | (a) | (b) | (c) | (d) | (e) | (f) | Bugs of 6 | False claims | Cost (range) | Median time | Steps | Cache reads, tokens / cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H | 19 | 19 | 20 | 3 | 20 | 19 | 5.00 | 0.20 | $0.0117 ($0.0077-0.0185) | 37 s | 5.9 | 87% / 20% |
| HB | 20 | 20 | 20 | 3 | 20 | 20 | 5.15 | 0.30 | $0.0158 ($0.0138-0.0204) | 43 s | 6.3 | 85% / 19% |

- **The bugs:** (a) `LRUCache.invalidate()` leaves the key in `weakrefs`; (b) `handle_failure()` leaves the key in `stale`, so the next good result isn't cached; (c) `CacheManager.invalidate()` creates an unknown cache with no miss function; (d) `hit_rate()` leaves out `refhits`, against its docstring; (e) `_purge()` counts evictions once per call; (f) `reset_stats()` doesn't reset `evictions`. All but (e) need two places compared.
- **Misses:** (d) was found by H `y1`, `y6`, `y11` and HB `y4`, `y14`, `y15` only. The other misses are all H: (b) in `y1`, (f) in `y10`, (a) in `y19`.
- **Rule** (0.75 more bugs per run than H, at most 0.3 more false claims, H under 5.4): HB +0.15 bugs, +0.10 false claims. **Does not hold, nothing changes in the skill.**
- **Found but called minor** (counts as found): H 12 verdicts, HB 3. **Concrete example given,** H then HB: (a) 12, 20; (b) 11, 20; (c) 16, 20; (d) 2, 3; (e) 20, 20; (f) 6, 19.
- **False claims:** all 10 are decoy 1, a caller arriving during a fetch gets that fetch's result, as documented.
- **In the transcripts:** of the 34 runs that missed (d), 33 never mention the hit rate in their text.

**Both commits**

- **Check of the judge:** Claude Opus read the blind answers too and saved its verdicts first: 90 of 90 agree on (c) in the first commit, 240 of 240 in the second. No corrections.
- **Run notes:** the reviews of HB `x2`, HB `x13` and H `y18` come from the transcript, because an automatic message replaced the saved result. HB `x4` was cut off by an app restart and ran again as `x4b`. No clone changed, no web calls.
- **Permission denials** (auto mode, nearly always the run's own test script): first commit H 3 runs, HS 9, HB 7 (22 denials); second commit H `y8` only. Runs with one found (c) 13 times of 19, the others 33 of 71. Without them: H 8 of 27, HS 11 of 21, HB 14 of 23.
- **Cost:** $0.58 for 90 runs and $0.55 for 40 (all Haiku). Judging $4.55 (Opus): $0.61 for the trial on old answers, $2.47 and $1.47.

## Cache reads and the price proxy (2026-12-08)

Asked for in a GitHub review: how much of each run is cache reads, since that decides how well API prices stand in for subscription usage. Measured from the existing transcripts with `scripts/verify_models.py` (its `cache rd` column), priced with its `PRICES` table. No new runs.

| Runs | Cache reads, share of tokens | Cache reads, share of estimated cost |
| --- | --- | --- |
| 85-page docs check, Opus lead + 16 Haiku helpers (v4 C16, 5 runs) | 85-87% | 25-30% |
| Same check, Opus lead + 16 Opus helpers (v3 O16, 5 runs) | 87-91% | 18-23% |
| Same check, Opus alone (F, 2 runs) | 98% | 55-60% |
| 80-page beets check, Opus lead + 16 Haiku helpers (v4 Part 5 C16, 4 runs) | 85-89% | 24-35% |
| 4 coding tasks, Haiku then Opus review (v4 R, 20 runs) | 86-97% | 16-54% |

- Most tokens are cache reads in every setup, but they're a minority of the API cost, except for Opus alone, where they're more than half.
- So if subscription usage counts cache reads for less than API prices do, Opus alone's real usage is lower than my cost column says, and the gap to the Haiku-helper setups is smaller than shown. I don't know how the subscription weights them.

Also from the transcripts, on the review's point that splits count only the pages: on the 85-page check (C16 n1-n3) and the beets check (C16 p1-p2), about 73-82% of the lines the helpers read were code, not docs. A typical helper read about 370 doc lines and 1,000-1,700 lines of code. The split rule counts only the docs. (Rough: lines returned by Read and Bash, classed by path.)

And on what Haiku's extra false claims cost the lead: the checker now splits the lead's cost by phase (before the first helper started, while helpers ran, after the last one finished). Merging and checking can't be told apart inside one session, and most of the checking happens while helpers are still running, since results come back one at a time. So I count everything from the first helper on as handling the results. On the 85-page check, same days, 5 runs each (v3): $0.97 per run with 16 Haiku helpers, $0.83 with 16 Opus helpers. Handling Haiku's extra false claims costs the lead about $0.14 per run, against $6.57 saved on the helpers. (One Haiku run, C16 r4, logged no lead turns while helpers ran; its total is in the mean.)

## v6: where Haiku breaks, what the skill picks, and what mode 3 costs (2026-12-18 to 2026-12-19)

Write-up: [`docs/v6-results.md`](../docs/v6-results.md). Designs, rules and full results by part: [`tasks-v27.md`](tasks-v27.md) (Part 1 and Part 2), [`tasks-v28.md`](tasks-v28.md) (Part 1b), [`tasks-v29.md`](tasks-v29.md) (Part 1c) and [`tasks-v30.md`](tasks-v30.md) (small features). The cost of every run in the cost comparisons, at API list prices:

| Task, setup | Run 1 | Run 2 | Run 3 | Run 4 |
| --- | --- | --- | --- | --- |
| 94 small review, Opus alone | $0.42 | $0.23 | $0.17 | $0.22 |
| 94, with the skill | $0.34 | $0.35 | $0.38 | $0.35 |
| 96 tiny edit, Opus alone | $0.18 | $0.18 | $0.15 | $0.17 |
| 96, with the skill | $0.29 | $0.31 | $0.33 | $0.31 |
| 83 bigger feature, mode 3 | $1.51 (Haiku $0.57, brief $0.57, review $0.38) | $1.12 (Haiku $0.31, brief $0.53, review $0.28) | $1.29 (Haiku $0.35, brief $0.49, review $0.45) | $1.24 (Haiku $0.38, brief $0.51, review $0.35) |
| 98 small endpoint, Opus alone | $0.56 | $0.68 | $0.73 | $0.60 |
| 98, mode 3 | $0.85 (Haiku $0.02, brief $0.48, review $0.34) | $0.77 (Haiku $0.04, brief $0.54, review $0.18) | $0.81 (Haiku $0.03, brief $0.53, review $0.24) | $0.76 (Haiku $0.05, brief $0.50, review $0.21) |
| 103 small option, Opus alone | $1.02 | $0.68 | $0.89 | $0.79 |
| 103, mode 3 | $0.67 (Haiku $0.02, brief $0.48, review $0.17) | $0.63 (Haiku $0.04, brief $0.44, review $0.15) | $0.69 (Haiku $0.03, brief $0.50, review $0.16) | $0.66 (Haiku $0.02, brief $0.47, review $0.17) |

## What I'm working on next

The skill now picks one of three ways to run a task: Opus alone, Opus with Haiku helpers, or a Haiku session followed by one Opus review. A skill can't switch the session itself to Haiku, so for the third one it hands you a ready-to-paste Haiku command (or, with an API key, starts Haiku itself) and reviews the work when Haiku is done.

v4 tested ideas from Reddit, one part at a time, each designed and committed before any run. All five parts are above, and v4 is done.

v5 Parts 1 to 4 are above too: the split sweep on a second codebase, a docs check with a much bigger code side, a feature whose pieces depend on each other, and a test of how the review prompt is worded.

The skill changes that were waiting for those tests are in too: [the skill after v5](../docs/v5-results.md#the-skill-after-v5). None of them comes from Part 4, whose longer prompt didn't hold.

v6 is done too: a harder coding task, whether the skill picks right, and what its coding mode really costs. See [`docs/v6-results.md`](../docs/v6-results.md), with the open questions at the end.

When a new Opus ships, I re-run the main setups with fewer runs. A judge that isn't Opus was considered and set aside for now.

Not scheduled yet: **a hand check of the judge**, where I check a sample of the blind verdicts myself, since Opus did the judging.

## Corrected costs (2026-12-13)

The checker had two price errors. Sonnet's cache reads were priced at $0.20 per million tokens and cost $0.10. All cache writes were priced at 1.25x input, while main sessions write 1-hour caches, which cost 2x. Both are fixed in `scripts/verify_models.py`. Against Claude Code's own cost, the fixed checker matches within 1 cent on 651 of 652 runs (the other one was the comparison counting a second run that had hit the usage limit).

The sections above, up to v5 Part 2, keep the costs as first published (v5 Parts 3 and 4 ran after the fix and are already at the right prices). This section has the corrected ones. Published and corrected setup means side by side, and what changes: [`docs/cost-corrections.md`](../docs/cost-corrections.md).

**Cache reads, share of estimated cost** (replaces the column in "Cache reads and the price proxy"; the shares of tokens are unchanged):

| Runs | Published | Corrected |
| --- | --- | --- |
| 85-page docs check, Opus lead + 16 Haiku helpers (v4 C16, 5 runs) | 25-30% | 21-25% |
| Same check, Opus lead + 16 Opus helpers (v3 O16, 5 runs) | 18-23% | 17-23% |
| Same check, Opus alone (F, 2 runs) | 55-60% | 47-52% |
| 80-page beets check, Opus lead + 16 Haiku helpers (v4 Part 5 C16, 4 runs) | 24-35% | 20-30% |
| 4 coding tasks, Haiku then Opus review (v4 R, 20 runs) | 16-54% | 12-47% |

So for Opus alone, cache reads are about half the cost, not more than half.

**Handling the helpers' results** (the lead's cost from the first helper on, v3, 85-page check): $1.22 per run with 16 Haiku helpers and $1.03 with 16 Opus helpers, not $0.97 and $0.83. Handling Haiku's extra false claims costs the lead about $0.19 per run, not $0.14, against $6.57 saved on the helpers.

**Every run.** 641 runs: each cost follows its run tag, and the model columns are means per run. `<0.01` is under half a cent. Runs that hit the usage limit are left out. Arm B on tasks 42 and 56 includes an `ns1` run, a check of the new skill that isn't part of any published mean. On task 33, `s1` is v5's pilot.

| Task | Arm | Corrected $ per run | Mean $ | Opus | Sonnet | Haiku |
| --- | --- | --- | --- | --- | --- | --- |
| 01 | A | 0.19 | 0.19 | 0.19 |  |  |
| 01 | B | 0.25 / v2 0.22 / v3 0.22 | 0.23 | 0.23 |  | <0.01 |
| 01 | C | v1 0.37 | 0.37 | 0.37 |  | <0.01 |
| 01 | D | v1 0.33 | 0.33 | 0.33 |  |  |
| 02 | A | 0.45 | 0.45 | 0.45 |  |  |
| 02 | B | 0.43 / v2 0.62 / v3 0.53 | 0.53 | 0.38 | 0.15 |  |
| 02 | C | v1 0.44 | 0.44 | 0.43 |  | 0.01 |
| 02 | D | v1 0.45 | 0.45 | 0.45 |  |  |
| 03 | A | 0.48 | 0.48 | 0.48 |  |  |
| 03 | B | 0.36 / v2 0.54 / v3 0.45 | 0.45 | 0.41 |  | 0.04 |
| 03 | C | v1 0.63 | 0.63 | 0.56 |  | 0.08 |
| 03 | D | v1 0.43 | 0.43 | 0.43 |  |  |
| 04 | A | 0.69 | 0.69 | 0.69 |  |  |
| 04 | B | 0.66 / v2 0.79 / v3 0.82 | 0.76 | 0.39 | 0.36 |  |
| 04 | C | v1 0.62 | 0.62 | 0.59 |  | 0.03 |
| 04 | D | v1 0.54 | 0.54 | 0.54 |  |  |
| 05 | A | 0.61 | 0.61 | 0.61 |  |  |
| 05 | B | 0.68 / v2 0.62 / v3 0.70 | 0.67 | 0.67 |  |  |
| 05 | C | v1 0.66 | 0.66 | 0.64 |  | 0.03 |
| 05 | D | v1 0.59 | 0.59 | 0.59 |  |  |
| 06 | A | 0.28 | 0.28 | 0.28 |  |  |
| 06 | B | 0.41 / v2 0.39 / v3 0.35 | 0.39 | 0.28 | 0.11 |  |
| 06 | C | v1 0.27 | 0.27 | 0.26 |  | 0.01 |
| 06 | D | v1 0.22 | 0.22 | 0.22 |  |  |
| 07 | A | 0.30 | 0.30 | 0.30 |  |  |
| 07 | B | 0.32 / v2 0.31 / v3 0.32 | 0.32 | 0.32 |  |  |
| 07 | C | v1 0.28 | 0.28 | 0.27 |  | 0.01 |
| 07 | D | v1 0.23 | 0.23 | 0.23 |  |  |
| 08 | A | 0.71 | 0.71 | 0.71 |  |  |
| 08 | B | 0.74 / v2 0.86 / v3 0.60 | 0.73 | 0.54 | 0.19 |  |
| 08 | C | v1 0.48 | 0.48 | 0.45 |  | 0.03 |
| 08 | D | v1 0.88 | 0.88 | 0.88 |  |  |
| 09 | A | 0.86 | 0.86 | 0.86 |  |  |
| 09 | B | 0.79 / v2 0.84 / v3 0.65 | 0.76 | 0.57 | 0.19 |  |
| 09 | C | v1 0.72 | 0.72 | 0.59 |  | 0.13 |
| 09 | D | v1 0.73 | 0.73 | 0.73 |  |  |
| 10 | A | 0.42 | 0.42 | 0.42 |  |  |
| 10 | B | 0.40 / v2 0.42 / v3 0.40 | 0.41 | 0.39 |  | 0.02 |
| 10 | C | v1 0.32 | 0.32 | 0.31 |  | 0.01 |
| 10 | D | v1 0.37 | 0.37 | 0.37 |  |  |
| 11 | A | r1 0.64 / r2 0.65 | 0.65 | 0.65 |  |  |
| 11 | B | r1 0.67 / r2 0.47 / r5 0.51 / r6 1.06 | 0.68 | 0.54 | 0.12 | 0.02 |
| 11 | C | r1 0.52 / r2 0.55 | 0.54 | 0.51 |  | 0.03 |
| 11 | D | r1 0.51 / r2 0.60 | 0.55 | 0.55 |  |  |
| 12 | A | r1 0.20 / r2 0.26 | 0.23 | 0.23 |  |  |
| 12 | B | r1 0.27 / r2 0.34 / r5 0.26 / r6 0.28 | 0.29 | 0.29 |  | <0.01 |
| 12 | C | r1 0.24 / r2 0.24 | 0.24 | 0.23 |  | 0.01 |
| 12 | D | r1 0.18 / r2 0.15 | 0.17 | 0.17 |  |  |
| 13 | A | r1 0.24 / r2 0.25 | 0.24 | 0.24 |  |  |
| 13 | B | r1 0.25 / r2 0.31 / r5 0.30 / r6 0.31 | 0.29 | 0.29 |  | 0.01 |
| 13 | C | r1 0.28 / r2 0.29 | 0.28 | 0.28 |  | 0.01 |
| 13 | D | r1 0.17 / r2 0.17 | 0.17 | 0.17 |  |  |
| 14 | A | r1 0.22 / r2 0.20 | 0.21 | 0.21 |  |  |
| 14 | B | r1 0.27 / r2 0.26 / r5 0.26 / r6 0.33 | 0.28 | 0.28 |  | <0.01 |
| 14 | C | r1 0.28 / r2 0.24 | 0.26 | 0.26 |  | 0.01 |
| 14 | D | r1 0.18 / r2 0.16 | 0.17 | 0.17 |  |  |
| 15 | A | r1 1.03 / r2 1.03 | 1.03 | 1.03 |  |  |
| 15 | B | r1 0.86 / r2 0.84 / r5 0.80 / r6 1.25 | 0.94 | 0.63 | 0.30 | 0.01 |
| 15 | C | r1 0.79 / r2 1.04 | 0.92 | 0.54 |  | 0.38 |
| 15 | D | r1 0.89 / r2 0.85 | 0.87 | 0.87 |  |  |
| 21 | A | r1 1.10 / r2 0.60 | 0.85 | 0.85 |  |  |
| 21 | B | r1 2.23 / r2 1.71 / r5 1.73 / r6 1.08 | 1.69 | 0.89 | 0.77 | 0.02 |
| 21 | C | r1 0.58 / r2 0.77 | 0.68 | 0.60 |  | 0.08 |
| 21 | D | r1 0.53 / r2 0.41 | 0.47 | 0.47 |  |  |
| 22 | A | r1 2.43 / r2 1.71 | 2.07 | 2.07 |  |  |
| 22 | B | r1 1.76 / r2 2.11 / r5 1.08 / r6 1.48 | 1.60 | 0.76 | 0.84 | <0.01 |
| 22 | C | r1 0.95 / r2 1.02 | 0.99 | 0.82 |  | 0.17 |
| 22 | D | r1 2.11 / r2 1.86 | 1.98 | 1.98 |  |  |
| 31 | A | r1 2.22 / r1n 1.82 / r2 2.28 / r2n 1.69 | 2.00 | 1.22 | 0.79 |  |
| 31 | B | r1 2.63 / r2 3.13 / r3 2.32 / r4 2.41 | 2.62 | 0.93 | 1.69 |  |
| 31 | C | r1 1.01 / r2 0.92 | 0.97 | 0.80 |  | 0.17 |
| 31 | D | r1 1.17 / r2 1.30 | 1.23 | 1.23 |  |  |
| 32 | A | r1 3.25 / r2 3.45 / r3 4.03 / r4 3.73 | 3.62 | 3.62 |  |  |
| 32 | B | r1 2.02 / r2 2.58 / r3 2.14 / r4 1.68 | 2.10 | 0.72 | 1.39 |  |
| 32 | C | r1 1.37 / r2 1.04 | 1.20 | 0.75 |  | 0.45 |
| 32 | D | r1 2.58 / r2 2.67 / r3 3.49 | 2.91 | 2.91 |  |  |
| 32 | E | r1 2.92 / r2 3.53 | 3.22 | 3.22 |  |  |
| 32 | F | r1 3.50 / r2 3.39 / r3 3.49 | 3.46 | 3.46 |  |  |
| 33 | A | r1b 10.56 / r2b 9.98 | 10.27 | 10.27 |  |  |
| 33 | B | r1b 3.50 / r2 3.79 | 3.64 | 1.06 | 2.58 |  |
| 33 | C | r1b 1.62 / r2b 1.76 | 1.69 | 1.20 |  | 0.49 |
| 33 | C1 | s1 1.10 / u1 1.31 / u2 1.74 / u3 1.36 / u4 1.33 | 1.37 | 0.70 |  | 0.66 |
| 33 | C16 | p1 1.95 / p2 2.11 / p3 2.18 / p4 2.40 / u1 2.18 / u2 1.84 / u3 2.00 / u5 2.01 | 2.09 | 1.72 |  | 0.36 |
| 33 | C4 | s1 1.29 / u1 1.62 / u2 1.62 / u3 1.46 / u4 2.19 | 1.64 | 0.99 |  | 0.64 |
| 33 | C8 | u1 1.84 / u2 1.79 / u3 1.62 / u4 1.63 | 1.72 | 1.28 |  | 0.44 |
| 33 | D | r1b 7.01 / r2b 6.99 | 7.00 | 7.00 |  |  |
| 33 | MK16 | p1 1.14 / p2 2.38 / p3 2.70 / p4 2.67 | 2.22 | 2.22 |  |  |
| 33 | MS16 | p1 1.32 / p2 1.75 / p3 2.62 / p4 2.68 | 2.09 | 2.09 |  |  |
| 41 | B | r1 4.89 / r2 3.45 | 4.17 | 1.13 | 3.04 |  |
| 41 | C | r1 1.28 / r2 3.19 / r3 1.26 | 1.91 | 0.95 |  | 0.96 |
| 41 | D | r1 3.98 / r2 2.95 | 3.46 | 3.46 |  |  |
| 41 | F | r1 3.23 / r2 4.02 / r3 4.24 | 3.83 | 3.83 |  |  |
| 42 | B | ns1 1.26 / r1 1.74 / r2 2.19 | 1.73 | 0.88 | 0.80 | 0.06 |
| 42 | C | r1 1.00 / r2 0.88 | 0.94 | 0.77 |  | 0.17 |
| 42 | D | r1 1.58 / r2 1.82 | 1.70 | 1.70 |  |  |
| 42 | F | r1 1.92 / r2 2.17 | 2.04 | 2.04 |  |  |
| 43 | B | r1 3.61 / r2 3.52 | 3.56 | 1.17 | 2.39 |  |
| 43 | C | r1 2.07 / r2 2.26 | 2.17 | 1.31 |  | 0.85 |
| 43 | C1 | r1 1.31 / r2 1.40 / r3 2.06 / r4 0.94 / r5 1.15 | 1.37 | 0.58 |  | 0.79 |
| 43 | C16 | n1 2.09 / n2 2.11 / n3 2.22 / n4 2.50 / n5 2.26 / r1 2.00 / r2 2.03 / r3 2.17 / r4 1.67 / r5 2.19 | 2.12 | 1.73 |  | 0.39 |
| 43 | C4 | r1 1.93 / r2 2.26 / r3 2.62 / r4 2.42 / r5 2.40 | 2.32 | 1.14 |  | 1.18 |
| 43 | C8 | r1 2.05 / r2 1.99 / r3 1.86 / r4 1.69 / r5 1.72 | 1.86 | 1.27 |  | 0.59 |
| 43 | CH16 | r1 2.92 / r2 3.19 / r3 3.25 / r4 3.65 / r5 3.05 | 3.21 | 2.76 |  | 0.45 |
| 43 | CL16 | r1 1.91 / r2 2.04 / r3 2.03 / r4 2.04 / r5 1.98 | 2.00 | 1.75 |  | 0.25 |
| 43 | CM16 | r1 5.57 / r2 5.14 / r3 5.79 / r4 5.49 / r5 4.61 | 5.32 | 4.91 |  | 0.41 |
| 43 | CO16 | r1 8.51 / r2 8.19 / r3 8.89 / r4 7.40 / r5 9.68 | 8.53 | 8.17 |  | 0.36 |
| 43 | D | r1 4.81 / r2 4.47 | 4.64 | 4.64 |  |  |
| 43 | F | r1 4.66 / r2 4.96 | 4.81 | 4.81 |  |  |
| 43 | H | r1 1.87 / r2 2.19 | 2.03 |  |  | 2.03 |
| 43 | H16 | r1 0.32 / r2 0.37 / r3 0.38 / r4 0.30 / r5 0.26 | 0.33 |  |  | 0.33 |
| 43 | HV16 | r1 0.54 / r2 0.53 / r3 0.54 / r4 0.51 / r5 0.45 | 0.51 |  |  | 0.51 |
| 43 | KH16 | n1 0.38 / n2 0.47 / n3 0.30 / n4 0.43 / n5 0.09 | 0.33 |  |  | 0.33 |
| 43 | KX16 | n1 1.34 / n2 1.20 / n3 1.45 / n4 1.27 / n5 1.23 | 1.30 |  |  | 1.30 |
| 43 | MG16 | n1 1.68 / n2 0.79 / n3 0.88 / n4 0.88 / n5 0.72 | 0.99 | 0.99 |  |  |
| 43 | MH16 | n1 0.03 / n2 0.17 / n3 0.02 / n4 0.20 / n5 0.03 | 0.09 |  |  | 0.09 |
| 43 | MK16 | n1 2.17 / n2 3.16 / n3 2.61 / n4 2.71 / n5 2.06 | 2.54 | 2.54 |  |  |
| 43 | MS16 | n1 1.97 / n2 1.28 / n3 2.87 / n4 1.83 / n5 2.11 | 2.01 | 2.01 |  |  |
| 43 | O16 | r1 8.69 / r2 7.79 / r3 8.73 / r4 9.45 / r5 7.30 | 8.39 | 8.39 |  |  |
| 43 | OL3 | r1 4.10 / r2 3.29 / r3 3.91 / r4 3.89 / r5 3.57 | 3.75 | 3.75 |  |  |
| 43 | R | r1 3.90 / r2 4.75 / r3 4.20 / r4 1.94 / r5 2.29 | 3.42 | 1.59 |  | 1.82 |
| 43 | S | r1 2.19 / r2 2.88 | 2.53 |  | 2.53 |  |
| 51 | B | r1 0.68 / r2 0.75 | 0.72 | 0.45 | 0.26 | <0.01 |
| 51 | C | r1 0.50 / r2 0.71 | 0.61 | 0.58 |  | 0.02 |
| 51 | D | r1 0.97 / r2 0.86 | 0.92 | 0.92 |  |  |
| 51 | F | r1 0.73 / r2 1.07 | 0.90 | 0.90 |  |  |
| 52 | B | r1 0.52 / r2 0.48 | 0.50 | 0.40 | 0.10 |  |
| 52 | C | r1 0.30 / r2 0.34 | 0.32 | 0.30 |  | 0.02 |
| 52 | D | r1 0.49 / r2 0.36 | 0.43 | 0.43 |  |  |
| 52 | F | r1 0.22 / r2 0.33 | 0.28 | 0.28 |  |  |
| 53 | B | r1 0.56 / r2 0.75 | 0.65 | 0.44 | 0.22 |  |
| 53 | C | r1 0.58 / r2 0.36 | 0.47 | 0.44 |  | 0.03 |
| 53 | D | r1 0.95 / r2 0.89 | 0.92 | 0.92 |  |  |
| 53 | F | r1 0.98 / r2 0.69 | 0.84 | 0.84 |  |  |
| 53 | H | r1 0.02 / r2 0.02 | 0.02 |  |  | 0.02 |
| 53 | S | r1 0.24 / r2 0.38 | 0.31 |  | 0.31 |  |
| 54 | B | r1 1.41 / r2 1.55 | 1.48 | 1.12 | 0.34 | 0.02 |
| 54 | C | r1 0.90 / r2 0.86 | 0.88 | 0.77 |  | 0.10 |
| 54 | D | r1 1.43 / r2 1.20 | 1.31 | 1.31 |  |  |
| 54 | F | r1 1.31 / r2 1.24 | 1.27 | 1.27 |  |  |
| 54 | H | r1 0.10 / r2 0.03 | 0.06 |  |  | 0.06 |
| 54 | S | r1 0.23 / r2 0.23 | 0.23 |  | 0.23 |  |
| 55 | B | r1 1.32 / r2 1.15 | 1.23 | 0.98 | 0.25 |  |
| 55 | C | r1 0.96 / r2 0.88 | 0.92 | 0.89 |  | 0.02 |
| 55 | D | r1 1.10 / r2 1.11 | 1.11 | 1.11 |  |  |
| 55 | F | r1 0.97 / r2 0.99 | 0.98 | 0.98 |  |  |
| 55 | H | r1 0.04 / r2 0.04 | 0.04 |  |  | 0.04 |
| 55 | S | r1 0.24 / r2 0.26 | 0.25 |  | 0.25 |  |
| 56 | B | ns1 0.62 / r1 1.34 / r2 1.20 | 1.05 | 0.81 | 0.23 | 0.01 |
| 56 | C | r1 1.10 / r2 1.23 / r3 0.98 / r4 0.55 / r5 0.75 / r6 0.90 / r7 0.65 | 0.88 | 0.84 |  | 0.04 |
| 56 | D | r1 1.38 / r2 1.26 | 1.32 | 1.32 |  |  |
| 56 | F | r1 1.34 / r2 1.57 | 1.45 | 1.45 |  |  |
| 56 | H | r1 0.16 / r2 0.13 | 0.15 |  |  | 0.15 |
| 56 | R | n1 1.95 / n2 0.78 / n3 0.58 / n4 0.91 / n5 0.72 / r1 0.76 / r2 0.34 / r3 0.45 / r4 0.47 / r5 0.75 | 0.77 | 0.54 |  | 0.23 |
| 56 | RL | n1 0.52 / n2 0.61 / n3 1.47 / n4 0.55 / n5 0.51 | 0.73 | 0.55 |  | 0.18 |
| 56 | S | r1 0.42 / r2 0.43 | 0.43 |  | 0.43 |  |
| 57 | B | r1 0.91 / r2 0.64 | 0.78 | 0.69 | 0.08 | 0.01 |
| 57 | C | r1 0.38 / r2 0.68 / r3 0.37 / r4 0.40 / r5 0.36 / r6 0.43 / r7 0.37 | 0.43 | 0.41 |  | 0.02 |
| 57 | D | r1 1.03 / r2 0.96 | 1.00 | 1.00 |  |  |
| 57 | F | r1 0.82 / r2 1.07 / r3 0.46 / r4 0.40 / r5 0.24 / r6 0.26 / r7 0.19 | 0.49 | 0.49 |  |  |
| 57 | G | r3 0.44 / r4 0.25 / r5 0.25 / r6 0.25 / r7 0.28 | 0.29 | 0.29 |  |  |
| 57 | H | r1 0.01 / r2 0.01 | 0.01 |  |  | 0.01 |
| 57 | R | n1 0.18 / n2 0.21 / n3 0.26 / n4 0.24 / n5 0.21 / r1 0.37 / r2 0.22 / r3 0.17 / r4 0.19 / r5 0.18 | 0.22 | 0.20 |  | 0.02 |
| 57 | RL | n1 0.23 / n2 0.22 / n3 0.22 / n4 0.21 / n5 0.21 | 0.22 | 0.18 |  | 0.03 |
| 57 | S | r1 0.09 / r2 0.12 | 0.11 |  | 0.11 |  |
| 61 | C | r1 1.44 / r2 1.20 | 1.32 | 1.29 |  | 0.03 |
| 61 | F | r1 1.70 / r2 1.78 | 1.74 | 1.74 |  |  |
| 61 | H | r1 0.11 / r2 0.17 | 0.14 |  |  | 0.14 |
| 61 | S | r1 0.48 / r2 0.42 | 0.45 |  | 0.45 |  |
| 62 | C | r1 0.39 / r2 0.38 | 0.38 | 0.36 |  | 0.03 |
| 62 | F | r1 0.54 / r2 0.46 | 0.50 | 0.50 |  |  |
| 62 | H | r1 0.02 / r2 0.02 | 0.02 |  |  | 0.02 |
| 62 | S | r1 0.15 / r2 0.15 | 0.15 |  | 0.15 |  |
| 63 | C | r1 0.31 / r2 0.50 | 0.40 | 0.38 |  | 0.03 |
| 63 | F | r1 0.50 / r2 0.36 | 0.43 | 0.43 |  |  |
| 63 | H | r1 0.02 / r2 0.01 | 0.02 |  |  | 0.02 |
| 63 | S | r1 0.11 / r2 0.13 | 0.12 |  | 0.12 |  |
| 64 | C | r1b 0.79 / r2 0.57 | 0.68 | 0.65 |  | 0.03 |
| 64 | F | r1 0.93 / r2 0.85 | 0.89 | 0.89 |  |  |
| 64 | H | r1 0.04 / r2 0.03 | 0.04 |  |  | 0.04 |
| 64 | S | r1 0.33 / r2 0.23 | 0.28 |  | 0.28 |  |
| 65 | C | r1 0.31 / r2 0.30 / r3 0.33 / r4 0.32 / r5 0.31 / r6 0.29 / r7 0.25 | 0.30 | 0.29 |  | 0.01 |
| 65 | F | r1 0.24 / r2 0.17 | 0.20 | 0.20 |  |  |
| 65 | H | r1 0.01 / r2 0.01 / r2b 0.01 | 0.01 |  |  | 0.01 |
| 65 | R | n1 0.20 / n2 0.20 / n3 0.20 / n4 0.19 / n5 0.16 / r1 0.16 / r2 0.14 / r3 0.15 / r4 0.21 / r5 0.16 | 0.18 | 0.17 |  | 0.01 |
| 65 | RL | n1 0.16 / n2 0.20 / n3 0.21 / n4 0.15 / n5 0.17 | 0.18 | 0.16 |  | 0.02 |
| 65 | S | r1 0.07 / r2 0.06 | 0.06 |  | 0.06 |  |
| 66 | C | r1 1.01 / r2 1.03 | 1.02 | 0.98 |  | 0.04 |
| 66 | F | r1 1.46 / r2 1.19 | 1.33 | 1.33 |  |  |
| 66 | H | r1 0.04 / r2 0.10 | 0.07 |  |  | 0.07 |
| 66 | S | r1 0.25 / r2 0.34 | 0.30 |  | 0.30 |  |
| 67 | C | r1 0.31 / r2 0.29 | 0.30 | 0.29 |  | 0.01 |
| 67 | F | r1 0.22 / r2 0.22 | 0.22 | 0.22 |  |  |
| 67 | H | r1 0.01 / r2 0.01 | 0.01 |  |  | 0.01 |
| 67 | S | r1 0.06 / r2 0.06 | 0.06 |  | 0.06 |  |
| 71 | C | r1 0.75 / r2 0.59 | 0.67 | 0.60 |  | 0.07 |
| 71 | F | r1 0.89 / r2 1.11 | 1.00 | 1.00 |  |  |
| 71 | H | r1 0.03 / r2 0.04 | 0.03 |  |  | 0.03 |
| 71 | S | r1 0.33 / r2 0.16 | 0.24 |  | 0.24 |  |
| 72 | C | r1 0.45 / r2 0.45 | 0.45 | 0.44 |  | 0.01 |
| 72 | F | r1 0.31 / r2 0.32 | 0.31 | 0.31 |  |  |
| 72 | H | r1 0.01 / r2 0.01 | 0.01 |  |  | 0.01 |
| 72 | S | r1 0.11 / r2 0.10 | 0.10 |  | 0.10 |  |
| 73 | C | r1 0.31 / r2 0.31 | 0.31 | 0.29 |  | 0.02 |
| 73 | F | r1 0.32 / r2 0.44 | 0.38 | 0.38 |  |  |
| 73 | H | r1 0.02 / r2 0.02 | 0.02 |  |  | 0.02 |
| 73 | S | r1 0.10 / r2 0.11 | 0.11 |  | 0.11 |  |
| 74 | C | r1 0.39 / r2 0.42 | 0.40 | 0.38 |  | 0.02 |
| 74 | F | r1 0.29 / r2 0.43 | 0.36 | 0.36 |  |  |
| 74 | H | r1 0.01 / r2 0.02 | 0.01 |  |  | 0.01 |
| 74 | S | r1 0.10 / r2 0.11 | 0.11 |  | 0.11 |  |
| 75 | C | r1 0.64 / r2 0.63 | 0.64 | 0.62 |  | 0.02 |
| 75 | F | r1 0.70 / r2 0.71 | 0.70 | 0.70 |  |  |
| 75 | H | r1 0.03 / r2 0.03 | 0.03 |  |  | 0.03 |
| 75 | S | r1 0.18 / r2 0.11 | 0.14 |  | 0.14 |  |
| 76 | C | r1 0.43 / r2 0.28 | 0.36 | 0.35 |  | 0.01 |
| 76 | F | r1 0.20 / r2 0.18 | 0.19 | 0.19 |  |  |
| 76 | H | r1 0.01 / r2 0.01 | 0.01 |  |  | 0.01 |
| 76 | S | r1 0.06 / r2 0.07 | 0.07 |  | 0.07 |  |
| 77 | C | r1 0.28 / r2 0.29 | 0.28 | 0.27 |  | 0.01 |
| 77 | F | r1 0.23 / r2 0.20 | 0.21 | 0.21 |  |  |
| 77 | H | r1 0.01 / r2 0.01 | 0.01 |  |  | 0.01 |
| 77 | S | r1 0.07 / r2 0.06 | 0.06 |  | 0.06 |  |
| 78 | C | r1 0.29 / r2 0.29 / r3 0.26 / r4 0.26 / r5 0.25 / r6 0.26 / r7 0.24 | 0.27 | 0.26 |  | 0.01 |
| 78 | F | r1 0.15 / r2 0.16 | 0.16 | 0.16 |  |  |
| 78 | H | r1 <0.01 / r2 <0.01 | <0.01 |  |  | <0.01 |
| 78 | R | n1 0.15 / n2 0.18 / n3 0.15 / n4 0.15 / n5 0.15 / r1 0.15 / r2 0.13 / r3 0.14 / r4 0.15 / r5 0.14 | 0.15 | 0.14 |  | 0.01 |
| 78 | RL | n1 0.24 / n2 0.18 / n3 0.19 / n4 0.17 / n5 0.16 | 0.19 | 0.17 |  | 0.02 |
| 78 | S | r1 0.05 / r2 0.05 | 0.05 |  | 0.05 |  |
| 79 | C | r1 0.35 / r2 0.33 | 0.34 | 0.33 |  | 0.01 |
| 79 | F | r1 0.21 / r2 0.20 | 0.21 | 0.21 |  |  |
| 79 | H | r1 <0.01 / r2 <0.01 | <0.01 |  |  | <0.01 |
| 79 | S | r1 0.06 / r2 0.14 | 0.10 |  | 0.10 |  |
| 81 | C16 | v1 1.33 / v2 1.63 / v3 1.52 / v4 1.62 | 1.52 | 1.35 |  | 0.18 |
| 81 | C6 | v1 1.14 / v2 1.14 / v3 1.30 / v4 1.28 | 1.21 | 1.09 |  | 0.13 |
| 82 | C16 | v1 1.76 / v2 1.88 / v3 2.42 / v4 2.42 | 2.12 | 1.85 |  | 0.27 |
| 82 | C6 | v1 1.40 / v2 1.47 / v3 1.28 / v4 1.47 | 1.40 | 1.22 |  | 0.18 |
