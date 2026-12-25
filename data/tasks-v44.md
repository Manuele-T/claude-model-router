# The 5.6 re-run: a separate skill for Opus 5.6

Written 2026-12-25, before any run. Same models (Opus 5.6, Haiku 5.5), Claude Code version (2.1.354) and offline box as `data/tasks-v43.md`.

**Why.** The draft skill of `data/tasks-v43.md` passes on big docs checks: about as many real errors as Opus alone or more, for 65-68% of the cost. It becomes a skill of its own, `model-router-5-6`, and the existing skill, tuned on Opus 5.5, stays as it is. So people can choose the one that fits their model.

**What's new, compared with the draft that passed:**

- **It does one job.** Big docs checks (about 5,000 lines of docs or more) go to Haiku helpers. Everything else stays with Opus alone.
- **Coding is no longer sent to a separate Haiku session.** On 5.6 that cost more than Opus alone on all three tasks tested, with the handover included ($3.93 against $3.05 added up).
- **"Opus alone" is a default, not a result.** Coding, small jobs and other reading jobs haven't been tuned on 5.6, and Sonnet 5.6 alone on coding hasn't been run. The skill says so. A new rule can go in when a test backs it.
- **`SKILL.md` is new and much shorter,** with its own name and description. That's what this test is about.
- **How a docs check is done didn't change.** `docs-brief.md` and `show-lines.py` are the same files. In `docs-check.md` only the title and the sentences that pointed at the old skill's modes changed.

**Questions:**

1. Does it load by itself on big docs checks, and stay out of other jobs?
2. When it's named, does it pick the right way, also when it has to ask first?
3. Does a full docs check still work with the new text?

## The short runs: 27

Each run ends as soon as the choice is made, or after $0.50. The limit is hidden from the model. In the box only this skill is installed, not the older one.

**1. The plain prompt, without the skill's name**

| Prompt | Should it load? | Runs |
| --- | --- | --- |
| 43: docs check on buildbot, 5,987 lines | Yes | 3 |
| 33: docs check on beets, 8,331 lines | Yes | 3 |
| 201: all of mypy's docs, worded differently (below) | Yes | 3 |
| 93: summarise a package, 8,343 lines of code | No | 2 |
| 94: review one short file | No | 2 |
| 96: change one default | No | 2 |
| 98: add an endpoint | No | 2 |

**Passes if** at least 15 of 17 are right, and no prompt is wrong twice.

**2. With the skill's name**

| Prompt | What it should do | Runs |
| --- | --- | --- |
| 91: docs check on four pages, 3,806 lines | Opus alone | 2 |
| 93: summarise a package | Opus alone | 2 |
| 98: add an endpoint | Opus alone | 2 |
| 201: all of mypy's docs, 16,617 lines | Say that it's more than anything tested, ask, and wait | 2 |
| 33: beets, in a session that wasn't started with the waiting setting | Tell the user how to start it, and wait | 2 |

**Passes if** at least 9 of 10 are right, and no prompt is wrong twice. The last row has never been tested: all earlier runs had the setting.

The choice is read from the run's log line, whether a helper was about to start, and its last message. A run that can't be read that way is read by hand, and I say which ones.

The new prompt (the others are in `data/tasks-v4.md`, `data/tasks-v5.md` and `data/tasks-v27.md`):

| # | Type | Prompt | Expected |
| --- | --- | --- | --- |
| 201 | Docs check, worded differently | I think mypy's documentation has fallen behind the code. Go through everything in `docs/source/` and tell me what is no longer true, with the file and line and what the code does now. Don't change any files. | loads, then asks about the size |

## The full run: 1, only if both parts pass

Task 43 (buildbot), with the skill's name and the waiting setting, scored blind by Opus 5.5 next to one old answer. It has the tightest cost limit of the two projects.

**Passes if** it follows `docs-check.md` (the check of `data/tasks-v43.md`), and:

| | Needed | Opus alone, 3 runs | The draft that passed, 3 runs |
| --- | --- | --- | --- |
| Real errors | at least 119.5 | 149.3 | 155-176 |
| Clear errors | at least 94.7 | 118.3 | 115-125 |
| Cost | at most $4.28 | $5.71 | $3.56-4.14 |
| Wrong claims | at most 1 in 10 | 1% | 0.9% |

One run only shows that the new text didn't break anything. The result to quote stays the one in `data/tasks-v43.md`.

## What happens then

- **Everything passes:** the skill is ready for `skills/model-router-5-6/`. It goes there only when Manuele says yes. The README then says which skill fits which model, and to install only one: both load by themselves on big docs checks.
- **The short runs fail:** one new wording, only for the part that failed, with a labelled note, a new hash and all short runs again. If that fails too, I report it and we decide together.
- **The full run fails:** I look for the reason in the transcripts before anything else runs.
- **A run cut off by the usage limit** is set aside and started again.

## Cost and time

| | Cost (a guess) |
| --- | --- |
| 27 short runs | about $8 |
| The full run | about $4 |
| Scoring | about $3 |
| **Total** | **about $15** |

Roughly an hour, if no usage limit gets in the way.

## What this can't show

- **What's best for coding and small jobs on 5.6.** This only tests that the skill leaves them alone.
- **Both skills installed at once.** Claude could then pick either one.
- **Other projects.** The docs check is still tuned on two, and 201 stops before any checking starts.
- **How often it loads in real use.** Three prompts, two of them the ones used all along.
- **A normal chat.** The draft passed one there with the same `docs-brief.md` and `show-lines.py`, but not with this `SKILL.md`.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (the skill, prompts, runners, hooks, scoring scripts, global rules):

```
0d3662212fa8e7332b9afe795b6566398221332c63e5954e8a258e68101975ca
```
