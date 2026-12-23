# The 5.6 re-run: two gaps to close before the skill changes

Written 2026-12-23, before any of its runs. Stage 1 (`data/tasks-v31.md`) is scored: on Opus 5.6, Haiku helpers no longer save money. The skill's main advice, "give big reading jobs to Haiku helpers", probably has to go. Two things are missing first:

1. **Opus alone and Sonnet alone on a second codebase.** On 5.6 they've only run docs checks on buildbot.
2. **What 5.6 does with the skill.** Its choices were only tested on 5.5. Claude Code 2.1.354 also tells Claude not to start agents unless the user asks, so 5.6 may not start the helpers the skill tells it to use.

Everything runs on Claude Code 2.1.354, at medium effort, in the offline box, one run at a time.

## Part 1: beets without helpers, 6 runs

Task 33 (80 plugin pages), with subagents and skills blocked. Tags `z1` to `z3`.

| Setup | Runs |
| --- | --- |
| Opus 5.6 alone (F) | 3 |
| Sonnet 5.6 alone (S) | 3 |

They're compared with the runs from stage 1, on the same task, models and Claude Code version:

| Stage 1, mean of 3 | Real errors | Without borderline | False | Cost |
| --- | --- | --- | --- | --- |
| 16 Haiku helpers (C16) | 113.7 | 57 | 9.0 | $7.24 (Opus $6.08, Haiku $1.16) |
| 1 Haiku helper (C1) | 71.3 | 46 | 1.7 | $7.47 (Opus $5.32, Haiku $2.15) |

**Scoring:** blind, by Opus 5.5, with the same criteria and known-error list. Two batches of 4: `Fz1`, `Sz1`, `Fz2` with one 5.6 run from stage 1, then `Sz2`, `Fz3`, `Sz3` with one old 5.5 run. If a mixed-in answer moves by more than 10%, I say so next to the results.

**How it's read, fixed now.** About half of the errors on beets are borderline, so each rule has to hold on both counts, with and without them.

| Advice | It's supported if |
| --- | --- |
| **Opus alone is the default for big docs checks** | F finds at least 80% of C16's real errors and doesn't cost more |
| **Sonnet alone is the cheaper option** | S finds at least 60% of F's real errors, costs at most 70% of F, and makes at most 3 more false claims per run |

- I know the buildbot results, and both rules pass there: F found 88% of C16's for 83% of the cost, S 77% of F's for 57%. So this only asks if beets agrees.
- **If a rule fails on beets,** it depends on the codebase, and the skill can't give it as general advice.
- If F finds more than C16 for less money, helpers have no use left on docs checks except for speed.

## Part 2: what 5.6 does with the skill, 16 runs

The prompts of `data/tasks-v27.md`, unchanged, with the skill as it is today. On 5.5 it picked right in 30 of 30 runs and loaded right in 18 of 18.

| Part | Prompts | Runs |
| --- | --- | --- |
| Picking: "Use the model-router skill." before the prompt | 91 to 100 | 1 each, tag `z1` |
| Loading: the plain prompt, skill and subagents allowed, $2 limit | 91, 92, 93, 94, 96, 98 | 1 each, tag `z1` |

A run ends when the first helper is about to start, when mode 3's handoff is saved, or, in the loading runs, when the skill loads. The others finish.

**Why only one run each:** "right" here means following today's rules, and those are about to change. This is only to learn how to word the new ones. The full test, 3 runs per prompt, comes with the new skill, with its own expected choices committed before the runs.

**How it's read, fixed now:**

- **5.6 follows the skill** if at least 9 of 10 picks are the expected ones, and 91, 92 and 93 all get as far as starting a helper.
- **Loading still works** if at least 5 of 6 are right.
- Any wrong run is read, and gets 2 more runs (`z2`, `z3`), to see if it repeats.
- If it picks mode 2 but never starts a helper, that's reported as its own finding, whatever the count.

## Cost and time

About $45 at API prices: $29 for Part 1, $6 for its scoring, $10 for Part 2. Around 2 hours, without a usage limit.

## What this can't show

- Part 1 adds one codebase, 3 runs per setup, and one kind of job. It says nothing about coding.
- Stage 1's runs are from a day or two earlier, not mixed in with these.
- Part 2 is too small for a pass rate.
- **The skill doesn't change because of this file.** Its new wording gets its own design.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run:

```
315af83b1f4fabeb1a471f9378d81bd6091088c6dfc9c452277fabb656e62b90
```

## Changes after this was written

None.
