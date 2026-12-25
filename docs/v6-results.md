# v6.0 results and discussion

[Back to the README](../README.md) · [Opus 5.5 overview](opus-5.5.md) · [v1.0 results](v1-results.md) · [v2.0 results](v2-results.md) · [v3.0 results](v3-results.md) · [v4.0 results](v4-results.md) · [v5.0 results](v5-results.md)

v6 is the last round on Claude's models for now. It asked two things: **where does Haiku break on code, and does my skill pick the right setup by itself?** A third one came up on the way: what does the skill's coding mode really cost, with everything counted?

**Short version:**

- **I found one coding task Haiku fails every time,** 0 of 5 runs. Opus alone passed only 2 of 4, for 7 times the cost. So it's hard for both.
- **Badly explained requests didn't break Haiku** on two jobs it can do when they're clear: 9 of 10 runs passed (8 of 10 with a test I dropped).
- **The skill follows its own rules.** It picked the expected setup in 30 of 30 runs and loaded by itself only when it should in 18 of 18.
- **My earlier coding savings left out a step.** In the skill, Opus first writes a brief for Haiku. With that counted, a bigger feature cost 34% less than Opus alone, not 52%.
- **On small features it depends.** The skill's coding mode cost 22% less on one and 24% more on the other.
- **The skill stays as it is.** Nothing here passed the rules I'd fixed for changing it.

139 scored runs on 18 and 19 December 2026, Claude Code 2.1.331, $76.19: Opus $57.61, Haiku $18.59 (rounded). Every design and rule was committed before the runs it covers. Costs are API list prices, a stand-in for subscription usage. Most tasks are on [buildbot](https://github.com/buildbot/buildbot), a codebase of about 100k lines.

## Part 1: where does Haiku break?

Until now Haiku hadn't met a coding task it clearly fails. So I wrote three harder ones. The prompts say what must be true at the end, not how to get there. A task needed two things to go on to a full test: Haiku fails at least 2 of 5 runs, and Opus alone passes at least 3 of 4. Design: [`data/tasks-v27.md`](../data/tasks-v27.md).

| Task | Haiku alone | Opus alone | Mean cost per run |
| --- | --- | --- | --- |
| Make worker names case-insensitive and merge old duplicates | 5 of 5 | not run | Haiku $0.46 |
| **Stop big lock requests from waiting forever** | **0 of 5** | **2 of 4** | **Haiku $0.67, Opus $4.79** |
| Keep a running total of build time, right at any moment | 5 of 5 (2 of 5 with a dropped test) | not run | Haiku $0.64 |

**No task qualified, so the full test wasn't run.** The lock task is a real weakness in buildbot, not a planted bug. Four Haiku runs and one Opus run fixed the lock's own queue but left out builds that are refused before they start, which the prompt asks for. The other two failures handled those too, but then two builds that need the same two locks in opposite order block each other for good.

**I dropped one test after seeing the results.** It ran two masters on SQLite, which ignores the kind of row lock three Haiku runs had used. With a stand-in that made the lock work, all three passed. I didn't try it on a real Postgres or MySQL server.

### Does it stop at the first fix?

Most failures on the lock task fixed the obvious place and missed a second one. My guess was that Haiku stops once the reported problem is gone. I tested that on a new task with two faults in two files, 10 runs with a hint about the second place and 10 without ([`data/tasks-v28.md`](../data/tasks-v28.md)).

**The task was too easy to tell: 20 of 20 passed,** for $0.29 a run. Haiku found the second place without the hint every time. So my guess has no evidence behind it.

### What if the request is badly explained?

Maybe what Opus adds is understanding a vague request. So I gave Haiku two jobs it had passed with clear prompts, told the way a user would: a story, no rules, no hint about where to look ([`data/tasks-v29.md`](../data/tasks-v29.md)).

| Haiku alone | Clear prompt, same tests | Badly explained |
| --- | --- | --- |
| Running total of build time | 5 of 5 | 4 of 5 (3 of 5 with a dropped test) |
| Urgent builds losing their priority | 10 of 10 | 5 of 5 |

**It didn't break Haiku.** The one real failure had seen the problem, chose a wrong way to handle it, and said so in its answer. Haiku often skipped the docs and the API spec, though, which the stories didn't ask for. Two limits: every problem had a clue in the story, and Opus wasn't run on these, so this doesn't compare the two. I also dropped another two-masters-on-SQLite test here. With it kept, the rule would have sent the first job on to Opus runs.

## Part 2: does the skill pick the right setup?

The skill has three modes: **Opus alone** for small jobs, **Opus with Haiku helpers** for big reading jobs, and **mode 3** for most coding, where Opus writes a brief, Haiku does the work and Opus reviews it. I'd only ever tested the setups, never the choice. Design and full tables: [`data/tasks-v27.md`](../data/tasks-v27.md#part-2-results-added-2026-12-19-after-all-runs).

- **Picking: 30 of 30 right** on 10 new prompts, 3 runs each, with the skill named. My rule needed 26. On the three big reading jobs the number of helpers was also exactly the expected one, 9 of 9.
- **Loading: 18 of 18 right** with plain prompts. It loaded by itself on all 9 big reading runs and stayed out of all 9 small or coding runs.

**This shows that it follows its rules, not that the rules are right.** Claude Opus wrote the prompts knowing those rules, and most are clear cases.

**Naming the skill on a small job adds about $0.12.** A small review cost $0.35 instead of $0.26, and a tiny edit $0.31 instead of $0.17, over 4 runs each. I had guessed 13% extra, and it was 35% and 84%. It's cents, and it only happens if you ask for the skill.

## What mode 3 really costs

In v3, v4 and v5 I measured Haiku then an Opus review by giving Haiku the raw task. The skill does one more thing first: Opus reads the code and writes Haiku a brief. **I had never counted that.** So I ran the real thing from start to finish, on the bigger feature from v5 and on two small ones ([design and results for the small ones](../data/tasks-v30.md)).

| Mean per run (4 runs each) | Opus alone | Mode 3 | Difference | Brief | Haiku | Review |
| --- | --- | --- | --- | --- | --- | --- |
| **Bigger feature:** a keep flag through every layer | $1.95 | **$1.29** | **-34%** | $0.53 | $0.40 | $0.36 |
| **Small option:** skip short builds in a report | $0.85 | **$0.66** | **-22%** | $0.47 | $0.03 | $0.16 |
| **Small endpoint:** list a worker's running builds | $0.64 | **$0.80** | **+24%** | $0.52 | $0.04 | $0.24 |

<p align="center">
  <img src="../charts/v6-mode3.png" alt="Three buildbot features, v6, mean per run over 4 runs, estimated API cost. Every run passed every test. Bigger feature: Opus alone $1.95, about 6 minutes; the skill's mode 3 $1.29 (Opus brief $0.53, Haiku $0.40, Opus review $0.36), 34% less, about 9 minutes. Small option: Opus alone $0.85, about 4 minutes; mode 3 $0.66 (brief $0.47, Haiku $0.03, review $0.16), 22% less, about 4 minutes. Small endpoint: Opus alone $0.64, about 2 minutes; mode 3 $0.80 (brief $0.52, Haiku $0.04, review $0.24), 24% more, about 5 minutes" width="800">
</p>

All 24 runs passed the hidden tests, buildbot's whole suite and the checks on docs, API spec and release note. So on these three features only the cost differs.

- **The brief costs about the same every time,** $0.44 to $0.57 over 12 runs. On a small feature, Opus's brief and review are nearly the whole bill, and Haiku costs a few cents.
- **So mode 3 only pays when Opus alone would cost clearly more than the brief and the review together.** On the small features those came to $0.63 and $0.76.
- **"Small" doesn't tell you which case you're in.** Both small features fit my definition (one thing to add, at most 2 code files) and gave opposite answers.
- **Mode 3 was slower on all three:** about 9 minutes against 6.5, 4.4 against 3.7, and 5.3 against 2.1. You also have to start Haiku yourself.

**My rules compared the small features a bit differently.** They asked whether the skill should send small features to Opus alone, so they added the skill's own $0.12 to Opus alone's cost. Counted that way, mode 3 cost 31% less on the option (it pays off) and 5% more on the endpoint (it doesn't). The skill would only have got a new line if mode 3 had failed to pay off on both.

**"Every run passed" isn't the same as identical work.** One of the four mode 3 endpoints doesn't handle a filter that all four by Opus alone do. My tests didn't check it.

**One run was spoiled by my own script** and was run again. Opus had saved its brief under a folder name my script didn't expect, so Haiku never started. A person would have been fine. It cost $0.77 and isn't in any figure above.

## What I'd take from it

- **Coding, bigger feature:** mode 3 is still worth it. Expect about a third off, not half.
- **Coding, small feature:** if Opus would finish it in about two minutes, just let Opus do it. That comes from one feature, so take it as a rough guide.
- **Hard logic:** don't count on either model. On the lock task Haiku always failed and Opus failed half the time, so read the result carefully whoever wrote it.

**Takeaway: the cheap model was almost free. Explaining the job to it and checking its work was the real cost.**

## Open questions

- **Is the brief worth its $0.50?** On the bigger feature, v5's runs without it also passed everything, for $0.93 against $1.29. They ran on other days, and it's one task Haiku finds easy. A shorter brief, or none, is the first thing I'd test.
- **What's a better sign than "small"?** The skill has to guess what Opus alone would cost before it has read any code.
- **Does a brief or a review get Haiku through the lock task?** I only tried Haiku alone and Opus alone on it.
- **How does the skill behave in a long session** with other work in context? I only tested fresh ones.
- **Not tested at all:** retries and moving up to a bigger model after a failure, and bug reports that point the wrong way.

## Limits

- Few runs: 3 to 5 per setup and task in most parts, 10 in one. Small gaps mean nothing here.
- Every scored coding task is on one codebase.
- Claude Opus wrote the tasks, the tests, the prompts and the rules.
- The bigger feature's Opus runs are v5's, from 5 and 6 days earlier, on the same Claude Code version.
- Two tests were dropped after I'd seen the results. Both scores are shown.
