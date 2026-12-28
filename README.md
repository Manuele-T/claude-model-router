# claude-model-router

Does delegating work to cheaper models actually save money? I started this project to find out which tasks can go to cheaper models without losing quality, instead of relying on Opus by default. I also wanted to see how and when Opus spawns and coordinates subagents.

> **This is ongoing.** The README now covers **Opus 5.6** only, and it will change as I test more.
>
> Everything from Opus 5.5 is still here for anyone who wants it: the old skill, the results, the charts and what I made of them. It's all in **[Opus 5.5: the old skill, results and charts](docs/opus-5.5.md)**. For a quick read, see the **[5.5 findings, summarised](findings-recap/5.5-findings-summarised.md)**.

This repo has two **skills** (one for Opus 5.6, one for 5.5), a **checker** that shows which model really ran and what it cost, and the results of my benchmark runs.

## Short answer for Opus 5.6, so far

- **Big docs checks: yes, but how much you save depends on the project.** With the new skill, Opus 5.6 and Haiku helpers found at least about as many errors as Opus 5.6 alone on three projects. It cost about a third less on two of them, and only 11% less on the third.
- **Coding: yes, with Sonnet 5.6 alone.** On ten coding jobs in two projects it passed everything Opus 5.6 alone did, for 39% of the cost on one and 42% on the other. It also passed the tests on two harder jobs, for 38% and 29%, but Opus handled more side effects there. Three more tricky jobs, one run each, didn't separate them either. Handing code to Haiku didn't save money once every step is counted.
- **What worked on 5.5 doesn't simply carry over.** The Haiku helpers that cut the cost by about half or more on 5.5 cost 10-20% more than Opus alone on 5.6.

## Which skill to install

| | [`model-router-5-6`](skills/model-router-5-6/SKILL.md) | [`model-router`](skills/model-router/SKILL.md) |
| --- | --- | --- |
| Made for | **Opus 5.6** | Opus 5.5 |
| What it does | Big docs checks with Haiku helpers. Everything else stays with Opus alone | Picks between Opus alone, Haiku helpers, and Haiku followed by an Opus review |
| How to install it | Below | [On the 5.5 page](docs/opus-5.5.md#install-the-55-skill) |

**Install one, not both.** Both load by themselves on big docs checks, and I haven't tested them side by side.

## Install the 5.6 skill

You need Claude Code 2.1.349 or later, because older versions may not allow enough helpers at once. `CLAUDE_CODE_SUBAGENT_MODEL` has to be unset, or every helper runs on whatever model it names.

```bash
git clone https://github.com/Manuele-T/claude-model-router.git
mkdir -p ~/.claude/skills
ln -s "$PWD/claude-model-router/skills/model-router-5-6" ~/.claude/skills/model-router-5-6
```

It's a link, so updates to your clone apply right away. If you linked the old skill before, remove that link first: `rm ~/.claude/skills/model-router`.

**For a big docs check, start Claude Code in your project like this:**

```bash
CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1 claude
```

Then pick Opus 5.6 and ask, for example: `Check docs/ against the code and report every claim that's wrong or out of date.` I tested it at medium effort.

**That setting matters.** With it, Opus waits for all the helpers at once. Without it, Opus is woken by nearly every one that finishes and re-reads the conversation each time. The skill notices, and tells you how to restart. You can also say `go on`, but in my one test the saving fell from about a third to about 12%. Use the setting just for this job, because it also turns off background commands.

It works in local Claude Code sessions only, not in cloud sessions or claude.ai chats.

## What the 5.6 skill does

1. Opus counts the lines of documentation and splits the pages into groups of about 300 lines.
2. Two Haiku helpers check each group against the code. They work separately, and often find different errors.
3. Opus waits for all of them, then checks what they found. A small script prints only the lines it needs.
4. You get one report. Your project files aren't changed.

| The job | What happens |
| --- | --- |
| A docs check of about 5,000 to 10,000 lines | Haiku helpers |
| A docs check over 10,000 lines | It tells you that's more than I've tested, and offers to split it or narrow it down |
| A smaller docs check | Opus alone, unless you ask for helpers |
| Coding, reviews, summaries, small edits | Opus alone |
| Anything, if you say `no routing` | Opus alone |

It loaded by itself in 9 of 9 runs on big docs checks, and stayed out in 8 of 8 runs on other jobs.

**It loads on every big docs check, also where it saves little.** On my third project it was only 11% cheaper than Opus alone. I kept it that way because it still cost less and found at least about as many errors. If speed matters more to you, say `no routing`: Opus alone took 4 minutes there, against 5.5.

## What I found on Opus 5.6

**The job:** check 80-85 pages of docs against the code and report every wrong claim, on two open source projects, [buildbot](https://github.com/buildbot/buildbot) and [beets](https://github.com/beetbox/beets). Haiku is Haiku 5.5.

<p align="center">
  <img src="charts/opus56-docs-check.png" alt="Docs checks on Opus 5.6, mean per run. buildbot: Opus alone 149 real errors (118 clear), $5.71. The new skill, Opus with 40 Haiku helpers: 166 (121 clear), $3.91 (Opus $2.45, Haiku $1.46). Sonnet alone: 121 (97 clear), $3.10. The old skill, Opus with 16 Haiku helpers: 169 (122 clear), $6.86 (Opus $6.00, Haiku $0.86). beets: Opus alone 104 (58 clear), $6.57. The new skill, with 50 Haiku helpers: 114 (52 clear), $4.29 (Opus $2.48, Haiku $1.80). Sonnet alone: 66 (42 clear), $3.77. The old skill: 114 (57 clear), $7.24 (Opus $6.08, Haiku $1.16). mypy: Opus alone 34 (17.7 clear), $3.41. The new skill, with 46 Haiku helpers: 51 (19 clear), $3.05 (Opus $1.75, Haiku $1.31)" width="700">
</p>

*Clear errors* leaves out the ones that are real but minor or arguable. In the charts, *the new skill* is the 5.6 skill, and *the old skill* is the 5.5 one ("the 5.5 way" in the tables).

**How the two skills delegate a docs check:**

- **The old skill:** Opus splits the pages into up to 16 groups. A group is a batch of pages, and one Haiku helper checks each batch. Then Opus checks every finding, and it can open as much as it likes. Opus 5.6 read most of the material again that way, so the same reading was paid for twice.
- **The new skill:** smaller groups, of about 300 lines each (25 at most), and two Haiku helpers per group, because they often find different errors. buildbot's 20 groups make 40 helpers. Haiku costs five times as much once it goes over 100k tokens, and small groups mostly keep it under that. Opus waits for all of them, then checks their findings through a small script that shows only the lines it needs.

<details>
<summary>The same numbers as a table</summary>

| Mean per run | Real errors | Clear errors | Wrong claims | Cost |
| --- | --- | --- | --- | --- |
| **buildbot** | | | | |
| Opus 5.6 alone (3 runs) | 149 | 118 | 1.7 | $5.71 |
| **The 5.6 skill** (3 runs) | 166 | 121 | 1.7 | **$3.91** (Opus $2.45, Haiku $1.46) |
| Sonnet 5.6 alone (5 runs) | 121 | 97 | 3.0 | $3.10 |
| The 5.5 way: Opus and 16 Haiku helpers (3 runs) | 169 | 122 | 9.3 | $6.86 (Opus $6.00, Haiku $0.86) |
| **beets** | | | | |
| Opus 5.6 alone (3 runs) | 104 | 58 | 5.7 | $6.57 |
| **The 5.6 skill** (3 runs) | 114 | 52 | 5.0 | **$4.29** (Opus $2.48, Haiku $1.80) |
| Sonnet 5.6 alone (3 runs) | 66 | 42 | 2.0 | $3.77 |
| The 5.5 way: Opus and 16 Haiku helpers (3 runs) | 114 | 57 | 9.0 | $7.24 (Opus $6.08, Haiku $1.16) |

</details>

**What changed from 5.5:**

<p align="center">
  <img src="charts/opus56-vs-55.png" alt="The same docs check, 85 pages of buildbot, mean per run. Opus 5.5: 30 real errors, $4.43, 79 steps, 6k characters read per step, 11.0M tokens in total, 218k new. Opus 5.6: 149 errors, $5.71, 12 steps, 119k characters per step, 2.4M tokens, 570k new. Sonnet 5.5: about 52 errors, $2.53, 66 steps, 9k characters per step, 11.1M tokens, 271k new. Sonnet 5.6: 121 errors, $3.10, 27 steps, 44k characters per step, 5.1M tokens, 540k new" width="700">
</p>

- **Opus 5.6 finds a lot more on its own.** On buildbot, 149 real errors against 30 for Opus 5.5, for $5.71 against $4.43. It reads about 2.6 times as much, and notices more of what it reads.
- **That's also why the old way got expensive.** Even with 16 helpers, Opus 5.6 read most of the material again itself.
- **The new skill fixes that part.** Opus checks what the helpers found, and leaves the rest of the reading to them.
- **Handing code to Haiku stopped paying off.** On three features, with the brief and the review counted, it cost $3.93 in total (Opus $3.53, Haiku $0.40), against $3.05 for Opus 5.6 alone. On 5.5 the same three were 20% cheaper that way.

<p align="center">
  <img src="charts/opus56-delegation-old-skill.png" alt="The old skill on both versions, against Opus alone. Big docs check: Opus 5.5 alone $4.43, with 16 Haiku helpers $2.24 (Opus $1.85, Haiku $0.38). Opus 5.6 alone $5.71, with helpers $6.86 (Opus $6.00, Haiku $0.86). Five coding jobs: 5.5 alone $4.25, with helpers $3.45 (Opus $3.32, Haiku $0.13). 5.6 alone $4.00, with helpers $4.02 (Opus $3.82, Haiku $0.19). Three features written by Haiku and reviewed by Opus: 5.5 alone $3.43, with Haiku $2.75 (Opus $2.29, Haiku $0.46). 5.6 alone $3.05, with Haiku $3.93 (Opus $3.53, Haiku $0.40)" width="700">
</p>

<p align="center">
  <img src="charts/opus56-delegation-new-skill.png" alt="Big docs checks on Opus 5.6 with each skill. buildbot: Opus alone $5.71, old skill $6.86 (Opus $6.00, Haiku $0.86), new skill $3.91 (Opus $2.45, Haiku $1.46). beets: alone $6.57, old skill $7.24 (Opus $6.08, Haiku $1.16), new skill $4.29 (Opus $2.48, Haiku $1.80). mypy: alone $3.41, new skill $3.05 (Opus $1.75, Haiku $1.31)" width="700">
</p>

**A third project, [mypy](https://github.com/python/mypy):** I had tuned the skill on buildbot and beets, so I tried the published version on docs it had never been scored on, 14 long pages (6,811 lines). **It missed my target:** I wanted at least 25% cheaper than Opus alone, and it was 11%.

| Mean of 3 runs on mypy | Real errors | Clear errors | Wrong claims | Cost |
| --- | --- | --- | --- | --- |
| Opus 5.6 alone | 34 | 17.7 | 2.7 | $3.41 |
| The 5.6 skill | 51 | 19.0 | 4.0 | $3.05 (Opus $1.75, Haiku $1.31) |

- **Why the saving was small:** Opus alone read 41-49% less text here than on the other two projects, so there was less to save. The skill sets its number of helpers by the lines of docs, so it still started 46.
- **The extra errors are mostly minor ones.** On clear errors the two are about level.
- **It was also slower,** 5.5 minutes against 4.

<p align="center">
  <img src="charts/opus56-coding.png" alt="15 coding jobs on Sonnet 5.6 and Opus 5.6. Both passed every fair test in every run. Sonnet cost 27-56% of what Opus did on each job, from $0.06 against $0.12 for a review to $1.95 against $5.14 for the lock bug" width="700">
</p>

**Why the new skill doesn't delegate coding:** Opus has to understand the project twice, once to write the brief for Haiku and once to review the result. On 5.6 that took as much reading as doing the whole job. The quality was the same: all 42 runs passed every test, so only the cost differs.

<p align="center">
  <img src="charts/opus56-coding-delegation.png" alt="Three buildbot features added up. Runs that passed every test: Opus 5.5 alone 12 of 12, with Haiku 12 of 12, Opus 5.6 alone 9 of 9, with Haiku 9 of 9. New tokens read by Opus itself: Opus 5.5 alone 173k, with Haiku 147k. Opus 5.6 alone 244k, with Haiku 257k. Cost: Opus 5.5 alone $3.43, with Haiku $2.75 (Opus $2.29, Haiku $0.46). Opus 5.6 alone $3.05, with Haiku $3.93 (Opus $3.53, Haiku $0.40)" width="700">
</p>

**Coding:** five jobs on buildbot, from changing one default to a feature across the database, the API and the docs. Hidden tests check the code. I also checked for the care that tests miss, like a release note or a database index.

| | Sonnet 5.6 alone | Opus 5.6 alone |
| --- | --- | --- |
| Runs per job | 5 | 3 to 5 |
| Code works | 20 of 20 | 14 of 14 |
| Nothing missing (index, docs, release note) | 20 of 20 | 14 of 14 |
| Planted bugs found in a code review | 15 of 15 | 9 of 9 |
| **Cost, the five jobs added up** | **$1.56** | $4.00 |

Sonnet's tokens cost half as much, and it also took in about a third less new text.

**Harder coding:** both models passed everything above, so I tried the two jobs where Opus 5.5 most often left a real fault in the code.

| | Sonnet 5.6 alone | Opus 5.6 alone |
| --- | --- | --- |
| **The lock bug:** big requests for a shared lock can wait forever | 5 of 5 passed, $1.95 a run | 3 of 3 passed, $5.14 a run |
| **The stale cache:** a slow read can put old data back | 5 of 5 passed, $0.27 a run | 5 of 5 passed, $0.93 a run |

- **One test was unfair, so I dropped it for both models.** It rejected a Sonnet fix that works. With it, Sonnet gets 4 of 5 on the stale cache. A corrected version passes all 10 runs.
- **Opus handled more side effects.** I found these two after the runs, so they aren't part of the score:
  - **The stale cache:** when several buildbot servers share a database, a change on one can leave old data in another's cache. Opus dealt with that in 4 of 5 runs. Sonnet never did, but it warned about it every time.
  - **The lock bug:** all five Sonnet fixes add a new way to get stuck for good, when a build waits for another build that it started itself. So does one of the three Opus fixes. Three of the five Sonnet answers warned about it.
- **Two jobs and few runs** can't show small gaps, and both are on buildbot.

**Coding in a second project:** five new jobs on beets, of the same kinds as the first five. One of them is a real bug I found in beets.

| | Sonnet 5.6 alone | Opus 5.6 alone |
| --- | --- | --- |
| Runs per job | 5 | 3 |
| Code works | 20 of 20 | 12 of 12 |
| Nothing missing (index, docs, a test for the bug) | 20 of 20 | 12 of 12 |
| Planted bugs found in a code review | 15 of 15 | 9 of 9 |
| **Cost, the five jobs added up** | **$1.46** | $3.50 |

- **Opus looked further again.** On the biggest job, all three Opus runs told me about an old bug in beets: deleting a track and its file through the web server leaves the file on disk. None of the five Sonnet runs mentioned it. Opus had tried it on a running server, Sonnet hadn't. I found this after the runs, so it isn't part of the score.
- **One Sonnet run put its changelog entry under an old version.** The other 19 got it right.

**Three tricky jobs, still looking for Sonnet's limit:** all on beets, with a trap in each one. I ran a trial first, one run per model. Both solved all three, so by the rule I'd fixed before the runs they were too easy, and I stopped there.

| One run each | Sonnet 5.6 alone | Opus 5.6 alone |
| --- | --- | --- |
| **A vague bug report:** a script sometimes shows old data, for several reasons | Solved, $0.55 | Solved, $1.18 |
| **Two scripts at once:** they lose each other's changes, and a failed block is half saved | Solved, $0.62 | Solved, $1.59 |
| **Changing how data is stored:** old libraries must be converted exactly once, even after a failure | Solved, $0.91 | Solved, $2.19 |
| **Cost, the three jobs added up** | **$2.08** | $4.96 |

- **One run each doesn't show how often a model fails.** It only shows that these jobs can be done.
- **I dropped one unfair test for both models.** It asked for more than the job did, and only Sonnet's run failed it.

**How much better is Sonnet 5.6 than 5.5?** I ran the same three jobs on both, with the same Claude Code version. The 5.6 column includes its runs from above.

| 2 runs per job and version | Sonnet 5.5 | Sonnet 5.6 |
| --- | --- | --- |
| A vague bug report | 0 of 2 solved | 2 of 2 |
| Two scripts at once | 0 of 2 | 2 of 2 |
| Changing how data is stored | 0 of 2 | 2 of 2 |
| **Cost, the three jobs added up** | **$1.42** | $2.17 |

- **5.5 fixed what I asked for, but missed what else depended on it.** On the storage job it converted the data correctly, but the web API then listed lengths in milliseconds. On the two scripts, reading the library failed while another script was writing.
- **5.6 costs about half as much again per run.** The price per token is the same, but it reads more of the project first.
- **I dropped two more unfair tests here.** They only worked for one way of converting the data. With them, 5.6 gets 5 of 6. It's still three jobs and few runs.

**And Opus 5.5?** I ran it once on each of the three jobs. It got 2 of 3 fully right, for $5.48. Sonnet 5.6 got all of its runs right for $2.17. On the two scripts, Opus 5.5 fixed the main problem, but a second script still couldn't open the library while the first was writing. It also warned that a failed move could leave the library out of step with the files, and left that unfixed. One run per job is only a hint.

<p align="center">
  <img src="charts/opus56-tricky-coding.png" alt="Three tricky coding jobs, runs fully right and cost of the three jobs. Opus 5.5: 2 of 3, $5.48. Opus 5.6: 3 of 3, $4.96. Sonnet 5.5: 0 of 6, $1.42. Sonnet 5.6: 6 of 6, $2.17" width="700">
</p>

**So far, Sonnet 5.6 hasn't failed a fair test in 66 coding runs on 15 jobs.** That doesn't make its code flawless: see the side effects above. In three of those runs it failed tests that I then dropped as unfair, for every model: one on the stale cache, one on the vague bug report and one on the storage job.

**Sonnet at higher effort, on the same docs checks:** the numbers above are at medium effort, so I also tried Sonnet 5.6 alone at high and xhigh.

<p align="center">
  <img src="charts/opus56-sonnet-docs.png" alt="Docs checks with Sonnet 5.6 at three effort levels, against Opus 5.6 and the skill. The numbers are in the table below" width="700">
</p>

| Mean per run | buildbot: real errors (clear), cost | beets: real errors (clear), cost |
| --- | --- | --- |
| Sonnet, medium (5 and 3 runs) | 121 (97), $3.10 | 66 (42), $3.77 |
| **Sonnet, high** (3 runs each) | 147 (114), $4.19 | 113 (58), $5.03 |
| Sonnet, xhigh (1 run each) | 166 (120), $4.72 | 123 (64), $8.24 |
| Opus alone, medium (3 runs each) | 149 (118), $5.71 | 104 (58), $6.57 |
| **The 5.6 skill** (3 runs each) | 166 (121), **$3.91** (Opus $2.45, Haiku $1.46) | 114 (52), **$4.29** (Opus $2.48, Haiku $1.80) |

- **High finds about as much as Opus alone,** for about three quarters of the cost. It missed my cost limit on beets by 10 cents a run.
- **The skill is still the better deal:** cheaper on both projects, with more real errors on buildbot and about the same on beets. High did find more clear errors on beets, 58 against 52.
- **xhigh found the most of the three levels,** but on beets it cost more than Opus. It's one run each, so it's a hint.

## What I'd use today on Opus 5.6

| What you're doing | What I'd use | Why |
| --- | --- | --- |
| A big docs check | **The 5.6 skill** | At least about as many errors as Opus alone, for 65-68% of the cost on two projects and 90% on a third |
| A big docs check on a tighter budget | **Sonnet 5.6 alone** at medium effort | 12-21% cheaper than the skill, but it found 27% and 42% fewer errors on the two projects |
| A big docs check without the skill | **Sonnet 5.6 alone at high effort** | About as many errors as Opus alone, for 73% and 76% of the cost. It's slower, 10 to 13 minutes a run against about 7 |
| A small docs check | **Opus alone** | Helpers saved less there: 24% on one set of docs, with an earlier version of the skill |
| Coding | **Sonnet 5.6 alone** | It passed the same tests as Opus on all 15 jobs in two projects, for 27-56% of the cost. Three of those jobs had only one or two runs each. You pick it yourself, the skill doesn't do it |
| Tricky logic, where a missed side effect would hurt | **Opus alone** | On the two hard jobs it dealt with side effects that Sonnet left in. It isn't a guarantee: one Opus fix had the same problem |

**Strong hints, not proof:**

- I tuned the skill on buildbot and beets, and it took five versions. On mypy, where I hadn't tuned it on those pages, the saving was much smaller. Yours may differ too.
- On beets it found 11% fewer clear errors than Opus alone.
- The skill's numbers are means of three runs per project, scored blind by Opus 5.5. On buildbot and beets those runs used the last draft. The published version works the same way on docs checks, and has three scored runs on mypy and one on buildbot: 156 real errors on buildbot, for $3.72 (Opus $2.36, Haiku $1.36).
- Costs are API list prices, a stand-in for subscription usage.

**Takeaway: a new model can undo your savings. Measure again when it changes.**

## How I got there

| Step | What I tried on 5.6 | What happened |
| --- | --- | --- |
| [1](data/tasks-v31.md) | The old tests again, on Opus 5.6 and Sonnet 5.6 | Opus alone got much better at docs checks, and Haiku helpers stopped saving money |
| [2](data/tasks-v33.md) | Telling Opus to read less | About half the cost on six docs setups, but a quarter of the errors gone (one run each) |
| [3](data/tasks-v38.md) | Two helpers per group of pages, and Opus checks only a few lines | Enough errors, still too expensive |
| [4](data/tasks-v39.md) | Smaller groups, and Opus waits for all helpers | A third cheaper than Opus alone, run by my test scripts. It missed my target on beets by one clear error over three runs |
| 5 ([a](data/tasks-v40.md), [b](data/tasks-v41.md), [c](data/tasks-v42.md)) | The same as a skill, four drafts | None passed on every project |
| [6](data/tasks-v43.md) | A script that limits what Opus reads while checking | Passed on both projects |
| [7](data/tasks-v44.md) | A separate skill for 5.6 | It loads when it should, and a full check still works |
| [8](data/tasks-v45.md) | Sonnet 5.6 alone on coding | Passed everything, for 39% of what Opus alone cost |
| [9](data/tasks-v46.md) | Sonnet 5.6 alone on two harder coding jobs | Passed the tests on both, for 38% and 29% of what Opus alone cost. Opus handled more side effects |
| [10](data/tasks-v37.md) | Sonnet 5.6 alone at higher effort on docs checks | At high it found about as much as Opus alone for about three quarters of the cost, but the skill is still cheaper |
| [11](data/tasks-v47.md) | Sonnet 5.6 alone on coding in a second project | Passed everything, for 42% of what Opus alone cost |
| [12](data/tasks-v48.md) | Sonnet 5.6 and Opus 5.6 on three tricky coding jobs | Both solved all three in one run each, Sonnet for 42% of the cost. Too easy to separate them |
| [13](data/tasks-v49.md) | Sonnet 5.5 on the same three jobs | 0 of 6 runs fully right, against 6 of 6 for Sonnet 5.6, for about two thirds of the cost |
| [14](data/tasks-v50.md) | Opus 5.5 on the same three jobs, one run each | 2 of 3 fully right, for two and a half times the cost of Sonnet 5.6 |
| [15](data/tasks-v51.md) | The 5.6 skill on a third project, mypy | It found at least as much as Opus alone, but was only 11% cheaper. I needed 25%, so it missed |


## Check your own transcripts

You don't need the skill for this. The checker reads any Claude Code sessions on your machine, read-only, with plain Python 3.8+ and nothing to install:

```bash
python3 scripts/verify_models.py                       # every session
python3 scripts/verify_models.py --project myrepo      # transcript paths containing this text
```

It shows which model each subagent really ran on, flags mismatches, and totals tokens and estimated cost per model. `--since` filters by date and `--csv` saves one row per subagent. Part of the output for one of my Opus 5.5 runs, with 16 Haiku helpers:

```
Subagents found: 16   mismatches: 0   fallbacks: 0   could not pair with an Agent call: 0

model        calls       input      output     cache rd    cache wr    est. $
haiku          204         408     259,989   12,515,951     997,801      0.38
haiku>100k       3           6       6,596      300,460       8,385      0.04
opus            25          56      21,596    2,243,852     110,064      1.76

Estimated cost as routed:       $2.18
```

On long Opus 5.6 sessions the total can be too low. When Claude Code summarises a conversation to save space, the transcript doesn't show what that cost.

If everything ran on Opus, check that `CLAUDE_CODE_SUBAGENT_MODEL` isn't set.

## Use at your own risk

This applies to any skill, script or other file in this repo, in any version, past or future:

- **It spends usage on your account.** The skill starts subagents and sessions that count toward your Claude plan's limits. Any script that uses an API key bills that key. Set a spend limit on the key first.
- **It runs commands and changes files in your project.** Try it on a throwaway copy or a clean git branch first, and read what it does before you approve it.
- **The results are measurements, not promises.** The savings and accuracy in the results pages come from my own runs on specific tasks. Yours may differ.
- **Anthropic's terms are up to you.** You're responsible for using it within Anthropic's terms for your own account. On a subscription the skill never starts Claude Code sessions by itself; that only happens on an API key.
- **No warranty.** Everything here is provided as is, under the [MIT license](LICENSE). I'm not responsible for costs, lost work or any other damage from using it.

## Credits

The first skill's design (default to Haiku, escalate only with a reason, a routing log, user overrides) follows [Maleko91/claude-code-adaptive-subagents](https://github.com/Maleko91/claude-code-adaptive-subagents), which reports 3-15x token savings. Both skills here were written separately. What this repo adds is the checker, which verifies which model actually ran, and the head-to-head comparison against forced Opus.

## License

[MIT](LICENSE). Use, modify and share it freely; keep the copyright notice so the credit stays with the work.
