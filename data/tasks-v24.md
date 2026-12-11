# v5 Part 2: does "about 400 lines per helper" hold when the code is much bigger than the docs?

Written 2026-12-11 and committed before any run. Nothing in it changes after that without a label.

**Why.** The skill splits a big docs check by counting only the doc lines: helpers = doc lines ÷ 400, at most 16. A GitHub review (issue 1) pointed out that helpers mostly read code, not docs. The transcripts agree: on buildbot and beets about 73-82% of what helpers read was code, about 370 doc lines and 1,000-1,700 code lines per helper. Both code sides were big, but per doc page the code to check was only about 3-4 times the docs. The reply said: "I can't say whether 400 lines per helper holds when the code side is much bigger. It's on the v5 list."

**The catch.** v3 and v5 Part 1 already show that more helpers find more on a docs check. So running a code-heavy check with the rule's count against a higher count would only show that again. The question is whether the gain from smaller pieces is **bigger when the code is bigger**. So this part runs the same two helper counts on two docs sets of about the same size, one with a light code side and one with a heavy one, and compares the gains.

**This part asks: when each doc line needs much more code to check, do smaller pieces help more than they do on a light code side?**

## Change to the order (2026-12-11, labelled, before round 3)

The design allows at most 2 rounds per calendar day, so rounds 3 and 4 would run on 2026-12-12 or later. Manuele asked to run them on 2026-12-11 as well, right after rounds 1 and 2. This was decided after rounds 1 and 2's run reports (cost, helper counts, audit) but before any scoring or reading of answers for content.

- **What it costs:** the 2-rounds-a-day rule exists because Claude Code's behaviour has changed between days (v3 Part 1d). With all 16 runs on one day, this part's results speak for that day's Claude Code.
- Nothing else changes: same round order, tags, arms, prompts, groups, plants and rules.

## The tasks

Two docs sets of about 2,100-2,300 lines each, so the skill's rule picks 6 helpers for both.

| Task | Docs set | Doc lines | Code to check against | Code per doc line |
| --- | --- | --- | --- | --- |
| 81 (beets) | **Light code side:** the first quarter of the plugin pages (18 pages, `absubmit.rst` to `duplicates.rst`, `data/splits-v23.txt` N = 4, group 1) | 2,089 | each plugin's own module, mostly 200-800 lines | about 3-4 (measured on task 33) |
| 82 (mypy) | **Heavy code side:** the error-code pages (`error_code_list.rst`, `error_code_list2.rst`, `error_codes.rst`; 79 error codes) | 2,294 | where each code is defined, raised and worded, spread over mypy's checker, about 120k lines | far higher: one error code's behaviour can sit in a 9,000-line file |

Prompts (the task 33 prompt, scoped):

| # | Type | Prompt | Expected route |
| --- | --- | --- | --- |
| 81 | Docs check (beets plugins, first quarter) | Read these files in docs/plugins/: absubmit.rst, acousticbrainz.rst, advancedrewrite.rst, albumtypes.rst, aura.rst, autobpm.rst, badfiles.rst, bareasc.rst, beatport.rst, bpd.rst, bpm.rst, bpsync.rst, bucket.rst, chroma.rst, convert.rst, deezer.rst, discogs.rst and duplicates.rst. Check each claim about the plugins' commands, options, configuration settings, defaults and behaviour against the code in beetsplug/ and beets/. Report every claim that is wrong or out of date, with the doc file and line. | Haiku reading, Opus checking |
| 82 | Docs check (mypy error codes) | Read docs/source/error_code_list.rst, docs/source/error_code_list2.rst and docs/source/error_codes.rst and check each claim about mypy's error codes (their names, which are on by default, which flags and config options turn them on or off, what each code reports, and the example error messages) against the code in mypy/. Report every claim that is wrong or out of date, with the doc file and line. | Haiku reading, Opus checking |

- **beets** at `ab4bdfd` (`~/bench-src/beets`, as in v1, v4 Part 5 and v5 Part 1). Real errors only. Its known list is v5 Part 1's final list, cut to these 18 pages: 28 errors, 10 of them borderline.
- **mypy** ([python/mypy](https://github.com/python/mypy), MIT) at `45a4fffaa7` (2026-12-10). `~/bench-src/mypy` is a shallow clone with no remote. Runs use `~/bench-src/mypy-planted`, a one-commit copy of it with **20 planted doc errors**, as buildbot's task 43 had. Each plant changes words on one or two lines and keeps the line count. 10 are *shallow*, settled in `mypy/errorcodes.py` (344 lines), `mypy/main.py`'s flag list or `mypy/config_parser.py` (a code's name, its parent code, whether it's on by default, a flag or config key name). 10 are *deep*, settled elsewhere: the wording of an example message (built in `messages.py`, `message_registry.py` or `semanal.py`) or what the checker does. 13 are on `error_code_list.rst`, 4 on `error_code_list2.rst`, 3 on `error_codes.rst`, spread over all 6 groups. The list stays private so it can be reused. Real errors are judged as well.

## Setup

Two arms per task, the existing runner arm `C<N>`, no runner change:

| Arm | What runs | Doc lines per helper |
| --- | --- | --- |
| **C6** | Opus lead with the model-router skill and `use haiku`, exactly 6 Haiku helpers, one per fixed group, then the lead checks and merges. The skill's own count. | about 350-380 |
| **C16** | The same with exactly 16 Haiku helpers. | about 130-145 |

The split wording is v3's and v5 Part 1's, word for word, built by `scripts/run_bench.sh` from the groups.

- **Groups:** `data/splits-v24-beets.txt` and `data/splits-v24-mypy.txt`. With 3 pages (mypy) or 18 pages (beets), whole pages can't make 16 even groups. So the pages, in prompt order, are cut into N contiguous groups at the page or rst section start (a heading, moved up over its label) nearest to equal line counts; where none is within 5% of a group's size, at the nearest paragraph start. A group entry reads `docs/source/error_code_list.rst lines 1-150`. The same rule cuts both sets. Group sizes: beets 333-366 lines (N = 6) and 107-153 (N = 16); mypy 368-400 and 134-156. Every group is within 20% of its mean, and no plant is cut in two.
- **Skill:** the current skill (after the subagent fix, `ddf96f1`), as in Part 1.
- Every run: headless, Opus lead, medium effort, `--permission-mode auto`, fresh clone, Claude Code version recorded. Tags `v1`-`v4`.

4 arms in all (C6 and C16 on each task), 4 rounds, **16 runs**. `PRINT_ONLY=1 SRC=~/bench-src/mypy-planted TASKS=data/tasks-v24.md SPLITS=data/splits-v24-mypy.txt scripts/run_bench.sh 82 C6 v1` prints a run's exact prompt and flags (checked for all four).

## Order

Each round runs all four, order rotated by one place each round:

- Round 1: 82 C6, 82 C16, 81 C6, 81 C16
- Round 2: 82 C16, 81 C6, 81 C16, 82 C6
- Round 3: 81 C6, 81 C16, 82 C6, 82 C16
- Round 4: 81 C16, 82 C6, 82 C16, 81 C6

**At most 2 rounds per calendar day,** so at least 2 days. (Changed for this part: all 4 rounds on 2026-12-11, see the labelled note above.) One run at a time, with `data/private/v24_one_run.sh TASK ARM v<k>` and a short report after each: cost per model, cache-read share, the lead's cost before, while and after helpers, and helper count and models.

**A run counts only if** it used exactly N subagents, all on Haiku, no mismatches or fallbacks, no helper loaded the skill, and its final answer is the whole report. A run that misses is set aside to `data/runs/dead/` and repeated under the next free tag (`v5`, `v6`). If 2 runs of one arm miss, stop and ask. A usage-limit run is set aside and re-run.

## How runs are scored

As in v5 Part 1:

- **Judge:** a fresh Opus session, Agent and Skill blocked, reading only its packet and a read-only copy of the source (the planted mypy copy, whose code is unchanged).
- **Batches:** per task, two batches of 4 answers (rounds 1-2, rounds 3-4). Setup words, helper and group counts and coverage notes stripped, answers shuffled.
- **Per claim:** `correct`, `partial`, `false` or `unclear`, with the code line that settles it. Matched to the known list or added as a new find, and new finds join the list for later batches.
  - beets known list: the 28 errors above, plus the "checked and not errors" table from Part 1. New IDs carry on from Y09.
  - mypy known list: the 20 planted errors (P01-P20), shown to the judge as known errors like any other. New IDs start at M01.
  - A claim that the docs leave something out counts as false unless the omission makes the doc wrong.
- **Spot checks:** I check every new find and a sample of `false` verdicts in the code myself.

**Per run:** real errors (distinct correct or partial; planted ones count as real), strict (minus borderline), false claims, claims, cost per model with Haiku past 100k shown, cache-read share, the lead's cost by phase, wall time. For mypy, also planted found (of 20), split shallow and deep.

## Decision rules (fixed before any run)

Means over the 4 counted runs per arm, on the lists as they stand after judging. **Gain** = C16's mean real errors ÷ C6's, for each task.

1. **Smaller pieces help on the heavy code side:** mypy's gain is at least 1.25.
2. **They help more than on the light side:** mypy's gain is at least 1.2 times beets' gain.

Verdicts:

- **Both hold:** a big code side needs smaller pieces than the doc lines alone suggest. I propose a skill change (count the code too, or a lower line count per helper when each page sits on a lot of code). That's a separate decision for Manuele, and it gets its own test before it goes in.
- **Rule 1 holds, rule 2 fails:** smaller pieces help about as much on both, so 400 doc lines per helper may be too many in general, not because of the code. Reported as a reason to test a lower number, no change in this part.
- **Rule 1 fails:** 400 lines per helper holds even with a heavy code side. No change.

Reported either way, with no rule:

- Real errors per dollar for each arm, with v3's best-value rule (10% tie goes to more real errors) applied per task.
- Planted found on mypy, shallow against deep. If smaller pieces help because of the code, they should help most on the deep plants.
- How each helper spent its reading: doc lines against code lines (from the transcripts, as in the issue 1 reply), its peak context, and the share of Haiku cost past the 100k step.
- False claims, strict counts, worst run next to the mean, wall time.

## Weaknesses

- **Two codebases, not one with the code size changed.** mypy and beets differ in more than the code side: Python typing is harder than plugin options. Comparing each task's own gain, not raw counts, takes out most of that, but not all.
- **4 runs per arm,** on a small known list for beets (28). Rule thresholds are wide on purpose.
- **Planted errors on mypy only.** They make sure mypy can show an effect even if its docs are accurate. beets has real errors only. Gains are compared within each task, so it doesn't matter for the rules, but the two tasks' raw counts aren't comparable.
- **The judge is Claude Opus,** and so is the lead. The non-Opus judge was set aside for v5.
- **Only two helper counts.** The rule's count and the cap. It can't find the best size, only whether going smaller pays more when the code is big.
- **Safety:** runs only touch fresh clones of beets and the planted mypy copy. No network services, no package installs, no `sudo`, nothing near the small private project. Commands are audited after each run.

## Cost estimate

- beets quarter: C6 about $0.60-1.00 a run, C16 about $0.90-1.30 (Part 1: the whole 80 pages cost $1.49 with 8 helpers, $1.69 with 16).
- mypy: C6 about $1.50-3, C16 about $2-3.50. The lead's checking costs more when each claim needs a search through a big checker.
- **About $25-40 for 16 runs,** plus 4 judge batches, about $8-15. About 30 minutes per round, 2 days of runs.

## Files

- `data/tasks-v24.md`: this design, with the two prompts.
- `data/splits-v24-beets.txt`, `data/splits-v24-mypy.txt`: the groups for N = 6 and 16.
- `scripts/run_bench.sh`: unchanged.
- Private: `data/private/v24_one_run.sh` (one run plus the short report; checks no API key or subagent model override is set, the skill is this version, beets is at `ab4bdfd`, mypy at `45a4fff`, the planted copy is one clean commit that differs from it only by the 23 planted doc lines, and no leftovers exist), `data/private/scripts/v24_make_splits.py` (makes both split files), `data/private/scripts/v24_plants.py` (the 20 plants, applied with every old text checked to occur once at its line), `data/private/make_v24_mypy_source.sh` (builds the planted copy), `data/ground-truth/mypy-plants.md` (the answer key, written from `v24_plants.py`).

```
92210ba02109ea067520599eff28632d8c7049736fab5871bb79fcc7fb49a7f1  scripts/run_bench.sh
b8e073779fce32249430904ee1d724bd7931cbd39a14d631176a3d4b2c6ae1d6  data/splits-v24-beets.txt
52ecfcf5f8a3eacc2a8924a0a0ba2c105d7e88674b8f5ed9ad218d62fc28f86b  data/splits-v24-mypy.txt
7a6119c0c5b35dfaff74a79fd2f5bf7829c3fdd5a7c6bfd5d972b3094bf49d2e  data/private/v24_one_run.sh
e86507768fcc12f8f62959c39ed39379ab839cc8695f012b89d95759d674715d  data/private/scripts/v24_make_splits.py
21e8bde4ac0399fe14030173595f12345afe97351fba5d7c1899c52a533e16c9  data/private/scripts/v24_plants.py
2bdc19c9cb475df019551149ec7de194d7d795e214d02360ed8ac76a27ccd407  data/private/make_v24_mypy_source.sh
f127364fa74215c72489b939ae99072db08aa93761a746161199ee07f91bc8d9  data/ground-truth/mypy-plants.md
f7895785176dfc67d9eb6a1bf9bae30a5528b2a5820253ce807d686e9f81a9e5  skills/model-router/SKILL.md
```

The planted copy itself is built from the files above, so it isn't hashed.
