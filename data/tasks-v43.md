# The 5.6 re-run: a script that limits what Opus reads while checking

Written 2026-12-24 and 25, before any run. Same models, Claude Code version (2.1.354), offline box, tasks, prompts, lines for passing and scoring as `data/tasks-v42.md`.

**Goal, unchanged:** Opus 5.6 at a cost closer to 5.5's, that still gains from splitting the work across subagents.

**Where it stands** (`data/tasks-v42.md`, 3 runs each, against Opus alone):

| | buildbot | beets | Needed |
| --- | --- | --- | --- |
| Real errors | 113% | 115% | at least 80% |
| Clear errors | 103% | 95% | at least 80% |
| Wrong claims | 0.7% | 2.4% | at most 10% |
| Cost | **84%** ($4.78) | 70% ($4.60) | at most 75% |

Only buildbot's cost missed. Opus took in 348-426k characters there while checking its helpers' findings, against 158-216k in `data/tasks-v39.md`, although the skill said at most 10 lines per finding. It kept about the same share of the findings either way.

**Question:** if a script decides how much is printed, does the cost drop enough, and do the errors stay?

## What changes

One thing: how Opus looks at the findings.

- **Before:** "print at most 10 lines per finding", and Opus wrote its own print commands.
- **Now:** the skill has a script, `show-lines.py`. Opus gives it places (`docs/page.rst:12 src/mod.py:340`), and the script prints a fixed number of lines: 5 for a doc line, 8 for a code line or range.
- **For a finding that's still undecided:** a `+` gives 25 lines, for at most 15 places per call. Narrow searches are still allowed.
- **Other ways to print docs or code** (`sed`, `cat`, an own script, the Read tool) are ruled out in the text. Nothing blocks them.

Everything else is the same as in `data/tasks-v42.md`: the waiting setting, page groups, two helpers per group, the fixed instructions, and Opus alone below about 5,000 doc lines.

**What it should do** (tried on the findings of three finished runs, no new runs): 138k and 148k characters on buildbot, 101k on beets, before any extra look. That's a third of what Opus read there on buildbot. If Opus reads about as much as with the test scripts, buildbot would cost about $4.20. That's close to the limit, so it can still miss.

**What can go wrong:** with fewer lines, Opus may drop findings that are right, or ask for more so often that nothing is saved.

## Runs

| Step | What | Goes on if |
| --- | --- | --- |
| **1. First run** | The skill once on buildbot | It follows `docs-check.md`, with at most 3 empty requests, and costs less than $4.78 (the mean of `data/tasks-v42.md`) |
| **2. Second run** | The skill once on beets | The same, and it costs less than $4.93 (the limit for passing) |
| **3. The other runs** | Twice more on each, order mixed | |
| **4. Scoring** | One blind packet per project | |

- **"Follows"** means the same as in `data/tasks-v42.md`, and that Opus uses the script. At most a quarter of the text it takes in while checking may come from other prints. Searches don't count.
- **No small check on mypy this time.** That part of the skill hasn't changed, and it passed.
- **Every finished run counts.** A run cut off by the usage limit is set aside and started again. A new wording means a new draft, a labelled note here, and new runs.
- **Opus alone isn't run again:** it's the 3 runs per project used since `data/tasks-v39.md`.

## It passes if

On both projects, on the mean of 3 runs, against Opus alone:

| | Needed | buildbot | beets |
| --- | --- | --- | --- |
| Real errors | at least 80% | 119.5 | 82.9 |
| Clear errors (without borderline) | at least 80% | 94.7 | 46.7 |
| Cost | at most 75% | $4.28 | $4.93 |
| Wrong claims | at most 1 in 10 claims | | |

I report the 90% lines too, and the share of its helpers' known errors that Opus kept (77% and 73% in `data/tasks-v42.md`).

**How I'll read it, decided now:**

- **Passes on both:** next is one full-size docs check in a normal chat, started with the setting. Only after that, and only if Manuele says yes, it goes into the skill.
- **Fails:** it doesn't go in, and there's no sixth draft of the same idea without a new reason. Manuele then chooses between a smaller claim (cheaper than Opus alone, but by less than 25%), more runs of the first draft, and Sonnet alone.
- **The script worked, separately from passing,** if Opus reads clearly less than in `data/tasks-v42.md` and keeps about the same share of the known errors.

**This is the fifth version tried on the same two projects.** With each try, a pass by luck gets more likely, and the skill may fit these two projects better than others. So a narrow pass is weak evidence, and I'll say so.

## Scoring

Blind, by Opus 5.5, with the criteria and known-error lists used so far. Each packet has the three new answers and one old answer. If its real errors move by more than 10%, I say so next to the results. The known list for beets has grown by 6 borderline errors since Opus alone was scored, which can help the new runs by that much at most.

## Cost and time

| | Cost (a guess) |
| --- | --- |
| 6 runs | $24-28 |
| Scoring | about $5 |
| **Total** | **$29-33** |

About an hour and a quarter, if no usage limit gets in the way.

## What this can't show

- **A normal chat,** and what happens when the user hasn't set the setting. All runs are headless.
- **Other projects or languages.** The script knows doc files by their ending (`.rst`, `.md`, `.txt`, `.adoc`, `.html`), so docs inside code count as code.
- **Computers without Python 3.** The script needs it.
- **Small differences.** 3 runs per project.
- **Other jobs,** such as summaries, audits or coding.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (draft skill, prompts, runner, scoring scripts, global rules):

```
957ad561d1599cc80aa1067f1e21634851981e421318272502b5e56027425d1f
```

## Change on 2026-12-25, after the first run: the check only

- **What happened:** the first run stopped the test. The check said that 92% of the text Opus took in while checking came from other prints. That was wrong. Opus had written a small wrapper that shortens long paths and then calls `show-lines.py`, and the check only looked for the script's name in each command.
- **What changed:** a small script that Opus writes itself now counts as `show-lines.py`, if it calls it and prints nothing in another way. One that also uses `sed`, `cat` or similar still counts as other prints.
- **What it gives:** on that run, 120k of 128k characters came through the script, so it follows the skill and counts. The 6 finished runs of `data/tasks-v42.md` that I tried give the same answer as before.
- **What didn't change:** the draft skill, prompts, runner, tasks, lines for passing and scoring. The run cost $3.56 (Opus $2.36, Haiku $1.21), and it wasn't scored when I made this change.
- **Set aside:** the try before it hit the usage limit, after $3.16.
- **The first hash was** `3795b18f7fec9ba7b7a32c7b869e4aae987657c91ac585159cd2123e988d84d7`.
