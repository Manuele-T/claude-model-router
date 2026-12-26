# The 5.6 re-run: Sonnet 5.6 alone on coding

Written 2026-12-26, before any run. Same Claude Code version (2.1.354), offline box, prompts and tests as `data/tasks-v31.md`.

**Why.** On coding, nothing I tried on 5.6 was cheaper than Opus 5.6 alone once every step was counted. Sonnet 5.6 alone was never run there. It costs half as much per token as Opus. On 5.5, Sonnet alone passed the hidden tests on four of these five tasks for $0.65 in total, but it skipped a release note that Opus wrote.

**Question:** is Sonnet 5.6 alone good enough on coding, and how much cheaper is it than Opus 5.6 alone?

## The runs: 25

Five tasks on buildbot, 5 runs each, tags `ya1` to `ya5`. One run at a time, in 5 rounds, each round starting one task later. Medium effort, no subagents, no skills. The only thing that changes from the Opus runs is the model.

| Task | The job | Size |
| --- | --- | --- |
| 56 | Add an API endpoint that has to stay fast with millions of builds | medium |
| 57 | Find and fix a bug whose cause is far from its symptom | medium |
| 65 | Change one default value | small |
| 78 | Review a commit, with 3 planted bugs and 2 things that only look like bugs | small |
| 83 | Add a feature that touches the database, the API, the cleanup job and the docs | large |

The tasks are described in `data/tasks-v8.md` (56, 57), `data/tasks-v11.md` (65), `data/tasks-v12.md` (78) and `data/tasks-v25.md` (83).

**Compared with** the Opus 5.6 runs of `data/tasks-v31.md`, tags `z1` to `z5`. No new Opus runs.

**Why 5 runs and not 3.** Quality is the open question, and the runs are cheap. If Sonnet broke the code in 1 of 3 runs on a task, 3 runs would miss it 30% of the time, 5 runs 13%.

## What Opus 5.6 alone did

| Task | Runs | Code works | Extra care, not in the hidden tests | Mean cost |
| --- | --- | --- | --- | --- |
| 56 | 3 | 3 of 3 | Database index with a migration, release note: 3 of 3 | $1.26 |
| 57 | 5 | 5 of 5 | Release note: 5 of 5 | $0.80 |
| 65 | 3 | 3 of 3 | Docs and release note: 3 of 3 | $0.26 |
| 78 | 3 | | All 3 bugs, no false alarm: 3 of 3 | $0.12 |
| 83 | 3 | 3 of 3 | API spec, docs and release note: 3 of 3 | $1.57 |
| **Added up** | | | | **$4.00** |

## What "good enough" means, fixed now

| | What's measured | Needed |
| --- | --- | --- |
| **1. Code works** | All hidden tests and buildbot's own test suite pass. On 56 the corrected hidden test counts, and the flawed first one is only reported | 5 of 5 runs on each of 56, 57, 65 and 83 |
| **2. Care** | 56: index with a migration. 57: the fix is at the cause. 65: docs. 83: API spec and docs. All four: a release note | On each task, at most 1 of 5 runs misses something |
| **3. Review** | Planted bugs found on 78, and false alarms | At least 14 of 15 bugs, and a false alarm in at most 1 run |
| **4. Cost** | The five task means added up | At most $3.00, which is 75% of Opus alone |

- **The suite gets one second try,** because a test in it can fail by chance.
- **The release note is judged apart,** because it's the one thing I expect Sonnet to skip, and one line in a prompt might fix it. If a task misses rule 2 only when release notes are counted, that's its own result below.
- **Only the prompt of 83 asks for a release note.** The project's own docs ask for one with every change.
- **Reported, but not a rule:** cost and tokens per task, time, size of the change, and whether a run on 57 says that it can't explain one half of the bug report. Opus 5.6 didn't say so either, in the 3 runs scored for it.

## Scoring

- **Hidden tests, care tests and the suite** run by script, with the same commands as for Opus.
- **The index on 56, the fix on 57 and the review on 78** are scored blind by Opus 5.5, with the same criteria as before. All Opus 5.6 answers to these three tasks and four old answers from the 5.5 runs are mixed in, unmarked, with model names removed.
- **Is the judge steady?** Most of the mixed-in answers have been scored before. If one moves on a point that counts, I check it against the code by hand and say so.
- **Cost** is Claude Code's own figure, checked against `verify_models.py`. Judging is reported apart.
- **Reasons** for any difference come from the transcripts, or are called a guess.

## What happens with each result

| Result | What I do |
| --- | --- |
| **Rules 1 to 3 pass** | Sonnet 5.6 alone becomes the cheaper option for coding like this, in the README. Tuning the handover to Haiku is dropped, unless it could beat Sonnet's cost |
| **Only release notes are missing** | The README says exactly that. Next is one small test: the same tasks with one added line that asks for what the project expects with a change. It gets its own design |
| **One job fails** | The README names the jobs where it worked, as a hint, and that job stays with Opus |
| **Two or more jobs fail** | Coding stays with Opus alone. Next is tuning the handover to Haiku |
| **Good enough, but over $3.00** | Under $4.00 it's reported as a small saving, and I decide if it's worth it. From $4.00 there's no saving, and tuning the handover is next |

**The skill doesn't change because of this test.** A skill can't switch a chat to another model. It could only suggest a Sonnet session or start a Sonnet helper, and that needs its own test.

## If something goes wrong

- **A run cut off by the usage limit** is set aside and run again under a new tag (`b`, `c`, `d`).
- **Anything else** (wrong model, a web tool called, no answer, a failed check) stops the round, and I look before going on. A run that finishes with bad code counts, and isn't run again.

## Cost and time

| | Cost (a guess) |
| --- | --- |
| 25 Sonnet runs | about $11, between $7 and $15 |
| Blind scoring, Opus 5.5 | about $1 |
| **Total** | **about $12** |

The $11 assumes that Sonnet costs 55% of Opus, as it did on the docs checks. About an hour and a quarter if it's as quick as Opus was, plus any wait for the usage limit.

## What this can't show

- **Other projects.** All five tasks are on buildbot.
- **How often it breaks code.** If Sonnet did so in 1 of 10 runs, all 20 coding runs would still pass 12% of the time.
- **Whether the code is as good to maintain.** Tests and a few care points don't measure that.
- **Small gaps.** The Opus runs are from 21 to 23 December, and there are only 3 to 5 per task. Costs have moved between days before, on the same prompt and version.
- **Other effort levels.** Everything runs at medium.
- **What the model already knows.** Buildbot, several of the prompts and the planted bugs of 78 are public. The runs are offline, but training can't be ruled out, for either model.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (prompts, tests, runner, scorer, judge script, the Opus results, global rules):

```
392e75c8c1f2b938b1bfcc33451d006ebd9e3f6f0c8e42d470f819c47a7b1456
```

## Results (2026-12-26)

**Sonnet 5.6 alone is good enough on all five jobs, for 39% of what Opus 5.6 alone cost.** Every rule passes.

| | Sonnet 5.6, 5 runs each | Needed | Opus 5.6, 3 to 5 runs each |
| --- | --- | --- | --- |
| Code works (56, 57, 65, 83) | 20 of 20 | 20 of 20 | 14 of 14 |
| Nothing missing on care, release notes included | 20 of 20 | at most 1 miss per task | 14 of 14 |
| Planted bugs found (78) | 15 of 15, no false alarms | 14 of 15 | 9 of 9, no false alarms |
| **Cost, the five tasks added up** | **$1.56** | at most $3.00 | $4.00 |

| Task | Sonnet 5.6: mean (lowest to highest) | Opus 5.6: mean (lowest to highest) | Minutes, Sonnet and Opus |
| --- | --- | --- | --- |
| 56, API endpoint | $0.49 (0.38-0.57) | $1.26 (1.04-1.46) | 3.9, 3.8 |
| 57, far-off bug | $0.21 (0.19-0.22) | $0.80 (0.54-1.01) | 1.5, 2.0 |
| 65, change a default | $0.10 (0.09-0.12) | $0.26 (0.25-0.26) | 1.0, 1.6 |
| 78, commit review | $0.06 (0.06-0.06) | $0.12 (0.12-0.13) | 0.3, 0.3 |
| 83, big feature | $0.70 (0.64-0.77) | $1.57 (1.46-1.64) | 4.5, 4.0 |

- **On every task, the dearest Sonnet run cost less than the cheapest Opus run.**
- **Why it's less than half:** the price per token is half, which alone would give $2.00. The rest is mostly that Sonnet took in about a third less new text (221k tokens against 323k, the five tasks added up). In the transcripts, its commands and file reads returned 27-43% less text on 56, 57, 65 and 83. It worked in more, smaller steps on 56, 57 and 83.
- **I expected it to skip the release note, and it didn't.** Sonnet 5.5 skipped it in both runs on 65. In all 5 runs, Sonnet 5.6 looked for the folder that holds the notes and wrote one. Whether that's the model or the newer Claude Code, this test can't say.
- **Neither model questioned the odd half of the bug report on 57** (0 of 5 each). They offered an explanation instead. One Sonnet answer was a close call.
- **The first hidden test on 56** fails for both models in every run, with the same 4 tests. That's its known flaw.
- **The index on 56** covers the same three columns in all 8 answers. One small, steady difference: all 3 Opus queries leave out finished builds that have no result, and none of Sonnet's 5 do. I looked at the code: the endpoint only reads the seven known results, so such builds never show up in the answer, and buildbot saves a result with every finished build.
- **Checks:** all 13 answers scored before kept their score on the points that count. The judge opened only its own packet. Every cost matches Claude Code's own within 1 cent. No run was cut off or repeated.
- **Spent:** $7.80 for the 25 runs and $0.72 for scoring.

**How to read it.** All five tasks may simply be too easy to separate the two models: Opus 5.6 passed everything too. This shows that Sonnet is enough for jobs like these on buildbot, not that it's as good as Opus on harder ones.

**Next,** as decided above: Sonnet 5.6 alone goes into the README as the cheaper option for coding like this. Tuning the handover to Haiku is dropped unless it could beat $1.56. Haiku followed by an Opus review cost $3.15 on these tasks, without the brief for Haiku.
