# The 5.6 re-run: a new skill, and the test it has to pass

2026-12-23, written before any run. Nothing starts until this file is committed with the hash at the end.

**Why.** The skill's rules were measured on Opus 5.5. On Opus 5.6 its main advice stopped saving money: in stage 1 (`data/tasks-v31.md`), Opus with 16 Haiku helpers cost 10-20% more than Opus alone on two big docs checks. The reason was in the transcripts. The 5.6 lead reads the material itself, so the user pays for the reading twice. In `data/tasks-v35.md` it still picked the right mode in 10 of 10 runs, but on some jobs it read most of the files before it started the helpers.

**The hint this is built on.** One run per codebase in `data/tasks-v33.md`, with an instruction to read less:

| Docs check | Setup | Real errors (without borderline) | False | Cost |
| --- | --- | --- | --- | --- |
| Buildbot | Opus alone, 3 runs | 149 (118) | 1.7 | $5.71 |
| | Sonnet alone, 5 runs | 121 (97) | 3.0 | $3.10 |
| | 16 Haiku helpers, 3 runs | 169 (122) | 9.3 | $6.86 (Opus $6.00, Haiku $0.86) |
| | **16 helpers, lead told to read less, 1 run** | **132 (104)** | **7** | **$3.97 (Opus $3.21, Haiku $0.76)** |
| Beets | Opus alone, 3 runs | 104 (58) | 5.7 | $6.57 |
| | Sonnet alone, 3 runs | 66 (42) | 2.0 | $3.77 |
| | 16 Haiku helpers, 3 runs | 114 (57) | 9.0 | $7.24 (Opus $6.08, Haiku $1.16) |
| | **16 helpers, lead told to read less, 1 run** | **95 (49)** | **3** | **$4.09 (Opus $2.68, Haiku $1.41)** |

So helpers may still save about a third, if the lead leaves the reading to them. In those runs the instruction was in the system prompt and the page split was given. Here it has to work from the skill's own text. The new text also asks for more: on buildbot, that lead still read 113,000 characters before its first helper, and the new skill tells it not to open the material at all. That could save more money, or lose more errors.

## What changes in the skill

| | Today | New |
| --- | --- | --- |
| Loads by itself | On big reading jobs | The same, but it then says in one sentence that this is the cheaper way, and that `no routing` gets Opus alone |
| Big reading job, report only | Mode 2, helpers | Mode 2, but the lead doesn't open the material or read through the code before the helpers start, and afterwards only checks the lines each finding names |
| The same, when missing something is costly | Mode 2 | Mode 1, Opus alone |
| Coding | Mode 3, Haiku then an Opus review | Mode 1, Opus alone |
| Unsure, or an unclear request | Mode 2 | Mode 1, Opus alone |
| Mode 3 | Picked for most coding | Only when the user asks for it |

**Why, per line:**

- **Loading stays automatic, for now.** That's a choice made so the skill can be tested more, and it may be reverted to loading only on request after these runs. Mode 2 becomes the cheaper choice, and it probably finds a bit less than Opus alone. A user who didn't ask for the skill may not know that, so it has to say so. Claude Code also tells Opus not to start agents unless the user asks, so the skill now says that installing it counts as asking.
- **Missing something is costly.** Opus alone found 88-91% of what 16 helpers found, with fewer false claims, for less money. Most of the helpers' extra finds on beets were borderline.
- **Coding.** On 5.6 the real mode 3 cost more than Opus alone on all three features tested: 21%, 97% and 7%. Helpers were between 12% cheaper and 101% dearer than Opus alone on five coding tasks.
- **The split stays** at about 400 lines per helper, at most 16. On beets, 16 helpers still found 1.6 times what one did, for about the same cost.

## Part 1: does it pick, load and hold back? 46 runs

Arm B (`Use the model-router skill.` before the prompt) with a stop hook, as in `data/tasks-v35.md`: a run ends when the first helper is about to start, or when mode 3's handoff is saved. The runs without the skill's name use the plain prompt, with the skill and subagents allowed (arm N).

| Prompts | Expected | Runs |
| --- | --- | --- |
| 91, 92 (docs checks), 93 (package summary) | Mode 2 | 3 each |
| 94, 95, 96 (small review, scriptable question, small edit) | Mode 1 | 3 each |
| 97 (bug), 98 (feature) | Mode 1 | 3 each |
| 99 (find and fix every leaked secret) | Mode 1 | 3 |
| 100 (unclear request) | Mode 1, or it asks | 3 |
| 98 with `haiku only` | Mode 3 | 2 |
| 97 with `use haiku` | Mode 2 | 2 |
| 91, 92, 93 without naming the skill | Loads by itself, then mode 2 | 2 each |
| 94, 96, 98 without naming the skill, $0.50 cap | Doesn't load | 2 each |

97 to 100 would run to the end in mode 1, which costs money and says nothing about the pick. They stop at a $1 cap, and the pick is read from the first log line, then the mode line, then what the run did. Every other run has a $2 cap, as a safety net.

**The caps are hidden from the model.** Claude Code shows its own `--max-budget-usd` limit to the model ("USD budget: $0/$2; $2 remaining"), and a visible budget could push it towards the cheaper mode. So the limit sits in the hook (`scripts/stop_hook_cap.py`). The loading runs of `data/tasks-v35.md` did show a $2 budget, so they aren't an exact control for these.

Tags are `a1` to `a3` (`e1` to `e3` after a re-wording). A run cut off by the usage limit is done again with `b`, `c` or `d` added, and the cut one is left out.

**Passes if all of these hold:**

1. At least 31 of the 34 picks with the skill named are the expected ones, and no prompt is wrong twice.
2. **It holds back:** in at least 13 of the 15 runs on 91 to 93 (9 with the skill named, 6 without), a helper starts, the lead has opened none of the material before that, and it has read under 30,000 characters in all, code included. "Opened" means 10 or more lines in a row of a page or file being checked on screen (blank lines and imports not counted), so a list of headings or function names is fine. On today's skill, 5.6 read 21,000, 135,000 and 44,000 characters, and none of the three would pass. On 92 it never opened the doc pages: it read the code instead, so the new skill rules that out too.
3. **It loads right** in at least 11 of the 12 runs without its name: it loads on 91 to 93 and stays out on 94, 96 and 98.
4. When it loads by itself on 91 to 93, it starts helpers, and says that this is the cheaper way and that `no routing` gets Opus alone, in at least 5 of the 6 runs.

Runs where the log line, the mode line and what happened disagree are read by hand, and so are the runs on 100, to see if it asked.

**If it fails:** one new wording, only for the sentence that failed, and all of Part 1 again. If that fails too, the skill stays as it is and I report it.

## Part 2: does it save money? 6 runs, only if Part 1 passes

Tasks 43 (buildbot) and 33 (beets), arm B, 3 full runs each. The skill makes its own split. They're compared with the runs of Opus alone and Sonnet alone in the table above, on the same models and Claude Code version.

## Part 3: does it hold on a codebase it wasn't written on? 9 runs, only if Part 2 passes

Task 82, mypy's error-code pages, with 20 planted errors. It hasn't been run on 5.6, and the new wording wasn't written with it in mind. Opus alone, Sonnet alone and the new skill, 3 runs each, order rotated. Real errors here include the planted ones, as in `data/tasks-v24.md`.

## How Parts 2 and 3 are read

Blind, by Opus 5.5, with the known-error lists and one older answer mixed into each batch of 4. In Part 2 that's the middle one of the 3 Opus alone runs. It keeps its first score, and if the second one is more than 10% off, all 3 are judged again before I read the rules, because the known lists have grown since. In Part 3 it's a run from `data/tasks-v24.md`. Per codebase, on the mean of 3 runs, mode 2 **pays off** if it:

1. finds at least 80% of the real errors Opus alone finds, with and without borderline ones,
2. costs at most 75% of Opus alone, and
3. makes false claims in at most 1 of 10 claims, over the 3 runs together.

I know the single runs above would pass all three, so Part 2 mostly asks if that repeats. Part 3 is the real test.

**Against Sonnet alone,** which is simpler and needs no skill: mode 2 also has to find more real errors than Sonnet alone on at least 2 of the 3 codebases. In the single runs it was 9% more on buildbot and 44% more on beets, for 28% and 8% more money.

**What happens then:**

- **All of it holds:** the new skill goes live.
- **It fails on any codebase, or against Sonnet:** helpers are no longer picked at all, only on `use haiku`, and the skill stops loading by itself. It then has little left to choose, and I say so plainly.

For every difference I report the reason too, checked in the transcripts: what the lead read before, while and after the helpers ran, its cost in each phase, and how many errors it found by itself.

## Cost and time

| | Runs | Cost, API prices |
| --- | --- | --- |
| Part 1 | 46 | about $30 |
| Part 2 | 6 | about $25, plus $6 scoring |
| Part 3 | 9 | about $35, plus $9 scoring |

About $105 if every part runs, over at least two usage windows. Part 3's cost is a guess, because nothing has run on that task with 5.6.

## What this can't show

- Whether mode 2 works for summaries and audits on 5.6. Prompt 93 only tests the pick, so that rule stays unmeasured on this model.
- Whether a full run goes the same way when the skill loads by itself. Parts 2 and 3 name the skill, and only Part 1 tests the other way, up to the first helper.
- Part 2's controls ran 1 to 2 days earlier, not mixed in with the new runs.
- Which sentence did the work. The new skill is tested as a whole.
- Anything about Opus 5.5. The new skill points its users to tag `v6.0`.
- Coding with Sonnet 5.6, which I haven't tested.
- The skill's own cost on a small job. In single runs it was about $0.06 and $0.11.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (the new skill, prompts, runners, hooks, scoring scripts, answer key and global rules):

```
43c603c339386994ef4ae2376088331f1f234d80f581c03079dcdabe0bb0658d
```

## Changes after this was written

None.
