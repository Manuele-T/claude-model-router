# The 5.6 skill on a third project

Written 2026-12-28, before any of these runs. Opus 5.6, Claude Code 2.1.354, offline box, medium effort, as in `data/tasks-v43.md`.

**Why.** All five versions of the skill were tuned on the same two projects, buildbot and beets. It passed on both, but it may just fit those two.

**Question:** on docs it has never seen, does the published skill still find about as much as Opus alone, for at least a quarter less?

## The job

mypy at `45a4fff` (2026-12-10), 14 pages on running and setting up mypy: 6,811 lines of docs. By the skill's own rule that's 23 groups and 46 Haiku helpers.

| Task | What | Prompt | Lines of docs |
| --- | --- | --- | --- |
| 210 | Docs check (mypy, 14 pages) | Read these pages in docs/source/: additional_features.rst, command_line.rst, common_issues.rst, config_file.rst, existing_code.rst, extending_mypy.rst, getting_started.rst, inline_config.rst, installed_packages.rst, mypy_daemon.rst, running_mypy.rst, runtime_troubles.rst, stubgen.rst, stubtest.rst. Check each claim about mypy's and its tools' commands, flags, config options, defaults and behaviour against the code in mypy/. Report every claim that is wrong or out of date, with the doc file and line. | 6,811 |

**How new is it?** The pages are new: no scored run has used them. The project isn't completely new. Early versions of the skill were tried on three other pages of its docs (error codes, 2,294 lines), and that helped set the size below which Opus works alone. In `data/tasks-v44.md` the skill was also asked to check all of mypy's docs, but those short runs were stopped before any checking.

## The runs

| | Runs | What |
| --- | --- | --- |
| **The skill** | 3 (`Bmy1` to `Bmy3`) | `skills/model-router-5-6/` as published, named in the prompt, started with the waiting setting it asks for |
| **Opus alone** | 3 (`Fmy1` to `Fmy3`) | The same prompt, no helpers, no skills |

- One at a time, in this order: skill, alone, alone, skill, skill, alone.
- **After the first skill run I check that it followed its own file:** right number of helpers in one message, `show-lines.py` for checking, at most 3 empty requests. If not, the test stops and I look before going on.
- **Cost doesn't stop the test early,** and every finished run counts. The skill isn't changed during it.
- A run cut off by the usage limit is set aside and run again under a new tag (`b`, `c`, `d`).

**Hard stop at $45** at API prices, scoring included.

## It passes if

On the mean of 3 runs, against Opus alone (the same lines as in `data/tasks-v43.md`):

| | Needed |
| --- | --- |
| Real errors | at least 80% |
| Clear errors (without borderline) | at least 80% |
| Cost | at most 75% |
| Wrong claims | at most 1 in 10 claims |

- **Passes:** the README says it holds on three projects.
- **Fails:** the README says so as clearly, with the line it missed and why. The skill stays as it is until Manuele decides.

## Scoring

Blind, by Opus 5.5, with the criteria used for beets. All 6 answers go into one packet, shuffled, with words about the setup taken out. There's no list of known errors for these pages, so the judge builds it from the answers. An error counts as real if the judge confirms it in the code.

After the scoring I check by hand a sample of the claims called false, and of the errors only one setup found.

## Cost and time

| | Cost (a guess) |
| --- | --- |
| 3 skill runs | $12 |
| 3 runs of Opus alone | $18 |
| Scoring | $3-5 |
| **Total** | **$33-35** |

About an hour and a quarter, if no usage limit gets in the way.

## What this can't show

- **How many errors there really are.** No errors were planted, so I only know what the six answers found.
- **A project the skill has never met.** See above.
- **Small differences.** 3 runs per setup.
- **Other languages.** All three projects are Python.
- **A chat where the user hasn't set the waiting setting.**

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (skill, runner, checks, scoring scripts, global rules):

```
e9372368467e7f4b8585fbe41fc12c7026213ee1d873ea08cda37a91058bffc9
```

## Results (2026-12-28)

**It doesn't pass: the skill was only 11% cheaper than Opus alone, and it needed 25%.** It passed the other three lines.

| Mean of 3 runs | The skill | Opus alone | Skill against Opus alone | Needed | |
| --- | --- | --- | --- | --- | --- |
| Real errors | 51.0 (48, 56, 49) | 34.0 (37, 34, 31) | 150% | at least 80% | passes |
| Clear errors | 19.0 (19, 18, 20) | 17.7 (18, 18, 17) | 108% | at least 80% | passes |
| **Cost** | **$3.05** (3.01, 3.20, 2.96) | **$3.41** (3.64, 3.33, 3.25) | **90%** | at most 75% | **fails** |
| Wrong claims | 4.0, 7.3% of its claims | 2.7 | | at most 10% | passes |
| Opus, Haiku | $1.75, $1.31 | $3.41, none | | | |
| Minutes | 5.5 | 4.0 | | | |

**The extra errors are mostly minor.** The skill reported 32 borderline errors per run, Opus alone 16. On clear errors they're about level.

### Why the saving was small

**Opus alone was much cheaper here, and the skill's cost didn't fall as much.**

| Mean per run | mypy | buildbot | beets |
| --- | --- | --- | --- |
| Opus alone: cost | $3.41 | $5.71 | $6.57 |
| Opus alone: text read, characters | 722k | 1,224k | 1,416k |
| The skill: cost | $3.05 | $3.91 | $4.29 |
| The skill: Opus, Haiku | $1.75, $1.31 | $2.45, $1.46 | $2.48, $1.80 |

- **Opus alone read 41-49% less than on the other two projects.** By a rough count of its commands, the difference is in the code, not the docs. I think these pages are about fewer code files, but I haven't checked that.
- **The skill sizes its helpers by lines of docs, not by code.** 6,811 lines gave 46 helpers, whatever there was to save.
- **It wasn't a fault in the run.** All three started 46 helpers in one message, checked only with `show-lines.py` and made no empty requests.

### Checks

- **By hand, against the code, all as the judge said:** five statements where an answer called the doc wrong and the judge disagreed (`installed_packages.rst:72`, `running_mypy.rst:482`, `config_file.rst:674`, `common_issues.rst:479` and `580`), and six errors only the skill found (K32, K33, K34, K40, K72, K73 in the judge's list).
- No run was cut off or repeated. Models are as planned, and every cost matches Claude Code's own within 1 cent.
- Two of the runs with Opus alone tried to install packages, to run mypy. My guard blocked it, so they checked by reading, like the others.
- **Skill, by phase:** Opus $0.65 before the helpers, nothing while they ran, $1.09 after. Cache reads are about 93% of its tokens and 21% of its cost (Opus alone: 84% and 10%).
- **Spent:** $22.46, with $3.08 for scoring.

**How to read it.** The skill finds as much as Opus alone on all three projects. The saving doesn't hold on all three: about a third on two, 11% here.
