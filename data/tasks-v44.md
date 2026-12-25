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

## Results (2026-12-25)

**Everything passes.** The skill loads on big docs checks, leaves other jobs alone, asks when it should, and the full docs check works with the new text.

| Short runs | Right | Needed |
| --- | --- | --- |
| Loads by itself on big docs checks (43, 33, 201) | 9 of 9 | |
| Stays out of a summary, a review, a small edit and a feature | 8 of 8 | |
| **Without its name, together** | **17 of 17** | 15 |
| Named, on a job it shouldn't hand over (91, 93, 98): Opus alone | 6 of 6 | |
| Named, docs over 10,000 lines (201): says so, asks and waits | 2 of 2 | |
| Named, without the waiting setting (33): says how to restart, and waits | 2 of 2 | |
| **With its name, together** | **10 of 10** | 9 |

| Full run on buildbot | This run | Needed | The draft of `data/tasks-v43.md`, 3 runs |
| --- | --- | --- | --- |
| Real errors | 156 | at least 119.5 | 155-176 |
| Clear errors | 114 | at least 94.7 | 115-125 |
| Wrong claims | 1 of 178 | at most 1 in 10 | 1-3 |
| Cost | $3.72 (Opus $2.36, Haiku $1.36) | at most $4.28 | $3.56-4.14 |

- **It followed `docs-check.md`:** 40 helpers in one message, no empty requests, and everything Opus printed while checking came through `show-lines.py`.
- **Errors are at the low end of the three earlier runs,** and clear ones just under it (114 against 115-125). One run can't show if that's more than chance. Opus kept 70% of the known errors its helpers reported, the same as the lowest of the three.
- **All 20 planted errors** were found.
- **When it asked, the answers were usable.** On mypy it offered to split the job in two parts, both times. Without the setting it gave the exact command to restart. One of the mypy answers said that Opus alone is "about a third more expensive", which is too low: the skill costs about a third less, so Opus alone costs about half more.
- **Read by hand:** nothing had to be, but I read the four answers that ask. In one coding run (`t98-Bva2`) the log line was missing when the run was cut off, so its choice comes from what Opus said.
- **Checks:** the cost matches Claude Code's own within 1 cent, no transcript mentions an answer key, and the old answer, scored again, didn't move.
- **Spent:** $16.51 for the 28 runs and $2.51 for scoring, more than I guessed. The $0.50 limit only works between two steps, and Opus often read a lot in one step.

**Not tested:** what happens after the user says `go on` without the setting, or picks one of the parts.

**Next,** as decided above: it goes into `skills/model-router-5-6/` when Manuele says yes.

## The `go on` chat (design, 2026-12-25, before the chat)

**Why.** Without the waiting setting, the skill offers two ways: restart with it, or say `go on` and do the job here "for up to about $1 more at API prices". The first half works (2 of 2 above). What happens after `go on` has never been tried, and the $1 is a guess.

**Why it has to be a normal chat.** Without the setting, helpers run in the background and each one that finishes can wake Opus. A headless run doesn't behave the same way there (`data/tasks-v40.md`). In an earlier chat with 14 helpers, Opus was woken 11 times before all reports were in.

**The chat.** One, started by Manuele: the full beets job (task 33, 8,331 lines, 50 helpers), the same skill files as above, Claude Code 2.1.354. The setting is off. When the skill asks, he types `go on` and then nothing until the report is there. It's the same job as the big chat of `data/tasks-v43.md`, which had the setting, so the two can be compared. The skill's main file is a newer one, though, so the setting isn't the only difference.

**It works if:**

1. It asks first and starts no helper before `go on`.
2. All 50 helpers start, and at least 45 send a full report. (Claude Code allows 64 at the same time by default, by its docs.)
3. While it waits, Opus only writes short lines and does nothing else.
4. The report comes after all helpers are done, in one piece, once.
5. It checks the findings with `show-lines.py`.

**What the cost means for the text:**

| Cost of the chat | What it means |
| --- | --- |
| Up to $5.36 | The sentence is right: the big chat with the setting cost $4.36 |
| $5.36 to $6.57 | `go on` works, but the sentence needs the measured number |
| Over $6.57 | It costs more than Opus alone, so the skill should offer Opus alone in its place |

Known errors get a rough count by page and line, as for the big chat (144 there, 117 to 138 in the headless runs). Clearly under 117 means a look at why.

**If it doesn't work,** I look for the reason in the transcript and propose a change. The path that passed, with the setting, stays as it is.

**What it can't show:** how much the cost varies (one chat), smaller or bigger jobs, other Claude Code versions, and a score, because it isn't judged. The older skill is installed on the laptop too, but this chat names the new one, so it says nothing about which of the two would load.

### Result (2026-12-25)

**`go on` works, but it costs more than the text says.** All five rules hold. The extra was $1.39, not "up to about $1".

| | This chat, no setting | The big chat, with the setting | Opus alone, mean of 3 headless runs |
| --- | --- | --- | --- |
| Cost | $5.75 (Opus $4.25, Haiku $1.50) | $4.36 (Opus $2.61, Haiku $1.75) | $6.57 |
| Helper reports | 50 of 50 | 50 of 50 | |
| Times Opus was woken before all were in | 44 | 0 | |
| Known errors, rough count | 115 | 144 | not counted this way |
| Time | about 8 minutes | about 9 minutes | |

- **Why it costs more:** Opus was woken for almost every report, and each time it had to re-read the conversation. Those re-reads alone cost $1.25. It did nothing wrong: it wrote one short line each time ("12 of 50 back") and started checking when all were in.
- **What's left of the saving:** about 12% against Opus alone, where the big chat with the setting saved about 34%.
- **The rough count is just under the lowest headless run** (115 against 117). The helpers reported about as many known errors as in the other four beets runs (173 against 166-183), but Opus kept fewer: it dropped 59, against 39-51. 46 of the 59 are borderline. Whether being woken so often has to do with that, one chat can't say.
- **Not in the cost:** Claude Code compacted the idle chat an hour later, as in the big chat.

**What changes:** by the table above, the sentence in `docs-check.md` gets the measured number when the skill goes into the repo.
