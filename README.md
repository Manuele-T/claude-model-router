# claude-model-router

Does delegating work to cheaper models actually save money?

**Short answer: it depends on the job.** On big reviews, yes, a lot: Opus with 16 Haiku helpers found more than twice the errors Opus alone found, for 42% of the cost, and splitting the work into small pieces paid off again on a second codebase. On coding, Haiku plus one Opus review cost 61% less than Opus alone on four tasks, and 52% less on a feature whose pieces depend on each other, with every hidden test passing. On small jobs, Opus alone is often just as cheap, and better.

> **Costs corrected on 13 December 2026.** A Reddit reader spotted that my checker had the wrong price for Sonnet's cache reads: $0.20 per million tokens instead of $0.10. Checking that, I found a second mistake: it priced all cache writes at the 5-minute rate, but my main sessions write 1-hour caches, which cost more. So Opus-led runs cost more than I'd published, and runs with many Sonnet helpers cost less. I fixed the checker and recalculated every run from its transcripts. The main conclusions hold, but some figures moved noticeably, mostly Sonnet's. [Every published figure next to the corrected one, and what changed](docs/cost-corrections.md).

This repo is an experiment to find out. It has two parts:

- **A Claude Code skill** (`skills/model-router/SKILL.md`) that picks one of three ways to run a task (Opus alone, Opus with Haiku helpers, or a Haiku session then one Opus review) and logs every choice.
- **A Python checker** (`scripts/verify_models.py`) that reads Claude Code's own transcripts to prove which model actually ran and how many tokens each one used.

## Quick start: let Opus pick the cheapest setup that works

Three lines (Claude Code 2.1.305 or later, and `CLAUDE_CODE_SUBAGENT_MODEL` unset, or every helper runs on whatever model it names):

```bash
git clone https://github.com/Manuele-T/claude-model-router.git
mkdir -p ~/.claude/skills
ln -s "$PWD/claude-model-router/skills/model-router" ~/.claude/skills/model-router
```

Then start a prompt with `Use the model-router skill.` and describe the task. Opus picks one of three setups and tells you why in one line:

- **Small job:** Opus does it alone. Helpers would cost more than they save.
- **Big reading or review job** (docs against code, auditing many files): Opus splits it into pieces of about 400 lines for up to 16 Haiku helpers, then checks every finding against the code before keeping it.
- **Most coding tasks:** Haiku writes the code, then Opus reviews it and runs the tests. On a subscription you start Haiku with one command in a second terminal. With an API key, Opus starts it for you, capped at $0.50.

It also loads by itself on big report-style reading jobs. Start a prompt with `no routing.` to turn it off. Every choice goes in `~/.claude/model-router/routing.log`. The rules come from nearly 800 benchmark runs. Whether the skill picks the right setup on new tasks by itself is the next thing I'm testing. More on the modes in [Setup](#setup) and [`skill-instruction.md`](skill-instruction.md).

## Check your own transcripts

You don't need the skill for this. The checker works on any Claude Code sessions on your machine, read-only, with plain Python 3.8+ and nothing to install:

```bash
python3 scripts/verify_models.py                       # every session
python3 scripts/verify_models.py --since 2026-12-01    # sessions from this date on (UTC)
python3 scripts/verify_models.py --project myrepo      # transcript paths containing this text
python3 scripts/verify_models.py --csv subagents.csv   # also one row per subagent
```

It tells you:

- **Which model actually ran.** For every subagent, the model Opus asked for against the model in the subagent's own transcript. Mismatches (asked for Haiku, got Opus) and fallbacks (switched model mid-run) are flagged.
- **Tokens and estimated cost per model,** compared with the same tokens all on Opus. Haiku requests past 100k tokens get their own line, because they cost more.
- **Where the money goes:** the cache-read share of tokens and cost, and for sessions with subagents, the lead's cost before, while and after the helpers ran.

Here's one of my runs, an Opus lead with 16 Haiku helpers on a docs check:

```
=== Routing check ===
Subagents found: 16   mismatches: 0   fallbacks: 0   could not pair with an Agent call: 0

=== Tokens by model (all sessions in scope) ===
model        calls       input      output     cache rd    cache wr    est. $
haiku          204         408     259,989   12,515,951     997,801      0.38
haiku>100k       3           6       6,596      300,460       8,385      0.04
opus            25          56      21,596    2,243,852     110,064      1.76

Estimated cost as routed:       $2.18
Same tokens if all ran on Opus: $14.69

Cache reads: 91% of tokens, 27% of estimated cost

Lead cost by phase (sessions with subagents):
  before helpers     $0.43 (opus $0.43)
  while helpers ran  $0.89 (opus $0.89)
  after helpers      $0.44 (opus $0.44)
```

Costs are API list prices, used as a stand-in for subscription usage, not a bill. If you see "everything ran on Opus", check that `CLAUDE_CODE_SUBAGENT_MODEL` isn't set: it silently overrides every subagent's model.

## The experiments

### v1: reading code

20 tasks on three codebases, up to ~52k lines, comparing Opus alone, Opus free to delegate, my routing skill, and Opus delegating only to Haiku.

- **Small codebase:** Opus alone was the most accurate per run, and my first skill cost the same or up to 14% more, for no gain.
- **~22k lines:** Opus plus Haiku matched Opus's quality at 43% less.
- **~52k lines:** Opus plus Haiku cost 75% less, but forced Opus found the most on the biggest docs check.
- **Paper estimates misled:** re-pricing delegated work at Opus rates suggested 40-84% savings, while real results ranged from 14% more expensive to 75% cheaper.

**[Read the v1.0 results and discussion](docs/v1-results.md)**

### v2: bigger code, writing code, and no Opus at all

234 runs: 3 reading tasks on buildbot (~100k lines), 7 coding tasks scored by hidden tests, and 16 short coding tasks, 14 of them hiding a trap. It also added Haiku alone and Sonnet alone, with no Opus anywhere.

- **Coding:** every setup produced working code. On five harder tasks, Haiku alone cost 95% less than Opus alone.
- **Big reviews:** on an 85-page docs check, Opus plus Haiku cost less than half as much as Opus alone and found over 60% more real errors. It also found about 30% more than Haiku alone for about the same price.
- **What Opus adds is care:** all 8 Opus-led runs added a speed index when asked for speed and flagged a symptom they couldn't reproduce. Neither Haiku-alone run did either. *(Correction: the flag didn't hold up in 15 later Opus-led runs; see v3.)*
- **Sonnet alone** cost 76% less than Opus alone on the five harder tasks, but almost 5 times Haiku alone, and landed between them on care.
- **Time:** on big reading jobs Opus plus Haiku was no slower than Opus alone (about 6 against 7 minutes on the 85-page check, 14 against 20 for all three reading tasks). On coding it was a few minutes slower (27 against 21 on the five harder tasks), while Haiku and Sonnet alone took about 13 and 11.
- **I tried to make the cheap models fail, and mostly couldn't.** Across those 16 short tasks, there was one real hidden-test miss in 128 runs, and Haiku alone cost about 5% of Opus alone. Opus was more thorough, finding every planted bug in a code review where Haiku found 2 of 3, but it wasn't better across the board: on a timing bug, all 4 Opus-led runs failed and the only pass was Haiku.
- **My first routing skill rarely paid off**, and left alone, Opus never delegated. (The current skill was rebuilt around the setups that did pay off.)

**[Read the v2.0 results and discussion](docs/v2-results.md)**

### v3: Haiku with an Opus review, and why splitting work helps

80 scored runs in three parts. **Part 1:** Haiku does a coding task, then a fresh Opus session reviews it once. 20 runs on the four buildbot tasks where Opus added care in v2, plus 25 more runs giving Opus plus Haiku and Opus alone 5 runs each to compare with.

- **It cost 61% less than Opus alone** and 53% less than Opus plus Haiku, with every hidden test passing.
- **The review caught what Haiku left out:** a release note, a missing index, a missed bug, a race condition.
- **With 5 runs each, Opus plus Haiku was a little more reliable** (every planted bug in every review) and cost about 1.6x as much as the review setup.
- **The review setup is slower:** about 40% more wall time than Opus plus Haiku (12 against 8 minutes over the four tasks), because the review waits for Haiku to finish.
- **A v2 finding didn't hold.** Every Opus-led run in v2 flagged a symptom it couldn't reproduce. None of 15 later Opus-led runs did, Opus alone included, with the same prompt and model. It changed with the day, not the setup, and restoring the one Claude Code instruction that had changed in between didn't bring it back.

**Parts 2 and 3:** the 85-page docs check split across exactly 1, 4, 8 or 16 Haiku helpers, then 16 Opus helpers, 5 runs each, scored blind against a list of 160 real errors.

- **More Haiku helpers found far more for not much more money.** 1 helper found 20 real errors per run for $1.37, 16 helpers found 86 for $2.01 (Opus $1.62, Haiku $0.39). Opus alone found 37-40 for about $4.80 (v2 runs, re-scored on the same list).
- **Opus helpers didn't find more.** With the same 16 groups, Opus helpers found 89 for $8.39 (lead $1.43, helpers $6.96), about 4 times the cost. They made fewer false claims (4 per run against 10).
- **So splitting is what helps, not the model.** Small pieces seem to get read more carefully, and Haiku is good enough for each one.
- **The review setup was poor value on this big review** (50 for $3.42, Haiku $1.82, Opus $1.59): the review can only check what Haiku reported. *(Corrected 2026-11-25 from "the worst value": per dollar it was level with 1 Haiku helper, and 16 Opus helpers were lower.)*
- **Opus alone didn't miss errors because it skipped pages or compacted its context.** It saw every page and still missed the lines.

<p align="center">
  <img src="charts/v3-splitting.png" alt="85-page docs check on buildbot, mean per run over 5 runs. 1 Haiku helper: 20 real errors, $1.37 (Opus $0.58 + Haiku $0.79), about 7 minutes. 4 Haiku helpers: 69, $2.32 (Opus $1.14 + Haiku $1.18), about 6 minutes. 8 Haiku helpers: 63, $1.86 (Opus $1.27 + Haiku $0.59), about 5 minutes. 16 Haiku helpers: 86, $2.01 (Opus $1.62 + Haiku $0.39), about 4 minutes. 16 Opus helpers: 89, $8.39 (lead $1.43 + helpers $6.96), about 4 minutes. Haiku, then Opus review: 50, $3.42 (Haiku $1.82 + Opus $1.59), about 12 minutes. For comparison, v2 runs re-scored on the same list: Opus alone 37 and 40 for $4.81, Opus plus Haiku 62 and 63 for $2.17 (Opus $1.31 + Haiku $0.85)" width="800">
</p>


**[Read the v3.0 results and discussion](docs/v3-results.md)**

### v4: testing ideas from Reddit

v4 tested ideas people suggested on Reddit, one part at a time, each designed and committed before any run. **All five parts are done.**

**Part 1: a check step, no Opus at all, and lean helpers.** Three ideas tested on the same 85-page docs check with 16 Haiku helpers. 30 runs, 5 per setup, scored blind, with the decision rules fixed before any run.

- **A check step didn't pay.** 16 verifiers re-checking every claim found a few more real errors (+8% with Haiku, +14% with Opus), but false claims didn't drop, and it cost 44% more with Haiku verifiers and 3.8 times as much with Opus ones.
- **Haiku all the way came close.** A Haiku lead with 16 Haiku helpers and 16 Haiku verifiers found 77 real errors per run against the Opus-led baseline's 85, with about the same false claims, for $0.51 against $2.24 (Opus $1.85, Haiku $0.38). It passed the rule by a hair. Without the verifiers, Haiku found 82 but made almost twice the false claims.
- **Lean helpers** (a read-only toolset) started with 77% less context, cost 11% less and found 10% more, but made 56% more false claims, so they didn't pass.
- **The Opus merge is mostly a filter.** The 16 helper reports on their own hold 106 real errors and 15 false claims. The merge keeps 85 and 5.

<p align="center">
  <img src="charts/v4-part1.png" alt="85-page docs check on buildbot, v4 Part 1, mean per run over 5 runs, 16 Haiku helpers in every setup. Baseline, Opus merges: 85 real errors, 5.4 false claims, $2.24 (Opus $1.85 + Haiku $0.38), about 4 minutes. Plus 16 Haiku checkers: 92, 6.4, $3.21 (Opus $2.76 + Haiku $0.45), about 7 minutes. Plus 16 Opus checkers: 97, 6.2, $8.53 (Opus $8.17 + Haiku $0.36), about 7 minutes. Lean helpers: 93, 8.4, $2.00 (Opus $1.75 + Haiku $0.25), about 4 minutes. Haiku only: 82, 9.4, $0.33, about 3 minutes. Haiku only plus Haiku checkers: 77, 6.4, $0.51, about 4 minutes" width="800">
</p>

Details: [Part 1](docs/v4-results.md)

**Parts 1b to 2: how the merge is worded, and who does it.** Part 1 showed the Opus merge drops about a fifth of the real errors the helpers found. So I re-ran the merge alone on the saved helper reports of the 5 baseline runs, with different wordings and mergers. 30 runs, then 5 live runs of the best merge, scored blind.

- **Without a filter instruction, the merge kept nearly everything:** Opus with the baseline's wording kept 107 real errors per run, all the reports hold on their own (106), and cut false claims only from 15 to 9.4. A gentler wording ("keep every claim you can't disprove") made it worse: 13.2 false claims. Haiku with that wording didn't filter at all.
- **One sentence changed that.** The live baseline's lead had my skill loaded, which adds "check each finding against the code before keeping it, and drop what you can't confirm". My first control left it out (a mistake, labelled in the write-up). With that sentence, the same Opus merge kept 99 real errors and only **1.4 false claims**, against the live baseline's 85 and 5.4. It beat the live merge on both counts in all 5 report sets.
- **It costs more:** $2.92 for the whole setup (Opus $2.54, Haiku $0.38) against $2.24, because a fresh merge session re-checks the code the live lead skipped. By the rules set beforehand nothing changes in the skill yet: a separate merge step needs a live test first.
- **Haiku with the same sentence filters, but less:** 6.6 false claims at medium effort (93 real errors, $0.72 for the whole setup, all Haiku), 8.4 at xhigh (108 real, $1.68). Neither reached the rule's 5.4. More effort bought more finds, not a cleaner list.
- **Live, in one run, it costs too much (Part 2):** the lead hands the 16 reports to a fresh Opus merge subagent. That gave 101 real errors and 3.2 false claims, but $5.32 per run (Opus $4.91, Haiku $0.41) and 2.5 times the time. It missed the rule on cost and, narrowly, on false claims, so it doesn't go in the skill.
- **Which merge to use:** the fresh Opus merge on saved reports for the cleanest list (on this task; on a second one, Part 5, it helped much less); Haiku at medium for a cheap middle ground. Haiku at xhigh isn't worth it here: more finds, but more false claims, at more than twice medium's cost and time.

<p align="center">
  <img src="charts/v4-merge-options.png" alt="85-page docs check on buildbot, v4 Parts 1 to 2, which merge to use, mean of 5 runs, all with the skill's sentence: drop what you can't confirm. Live baseline, the Opus lead merges as it goes: 85 real errors, 5.4 false claims, $2.24 (Opus $1.85 + Haiku $0.38), about 4 minutes. Fresh Opus merge on saved reports: 99 real errors, 1.4 false claims, $2.92 (Opus $2.54 + Haiku $0.38), about 4 minutes. Haiku merge at medium effort: 93, 6.6, $0.72, about 5 minutes. Haiku merge at xhigh effort: 108, 8.4, $1.68, about 11 minutes. Live, fresh Opus merge in one run: 101, 3.2, $5.32 (Opus $4.91 + Haiku $0.41), about 11 minutes" width="800">
</p>

Details: [Part 1b](docs/v4-results.md#part-1b-a-gentler-merge), [Part 1c](docs/v4-results.md#part-1c-the-skills-merge-sentence), [Part 1d](docs/v4-results.md#part-1d-can-haiku-do-that-merge), [Part 2](docs/v4-results.md#part-2-the-fresh-opus-merge-live)

**Part 3: a small Opus team instead of a Haiku swarm.** Someone on Reddit argued that one Opus lead with 2-3 Opus helpers at lower effort would beat a Haiku swarm on cleanup. I tested an Opus lead with 3 Opus helpers at low effort, 5 runs, scored blind.

- **Right about cleanup:** 0.4 false claims per run, the cleanest list so far, against the Haiku swarm's 5.4.
- **But thin and dear:** 33 real errors per run against 85, for $3.75 (all Opus) against $2.24. It found every planted error but missed most of the subtler real ones, about where Opus alone lands.
- **So many small helpers still win on a big review.** For a clean list, add a fresh Opus merge to the Haiku swarm (99 real errors, 1.4 false claims, $2.92).

<p align="center">
  <img src="charts/v4-opus-team.png" alt="85-page docs check on buildbot, v4 Part 3, an idea from Reddit, mean of 5 runs. 16 Haiku helpers, live baseline: 85 real errors, 5.4 false claims, $2.24 (Opus $1.85 + Haiku $0.38), about 4 minutes. 16 Haiku helpers plus a fresh Opus merge on saved reports: 99, 1.4, $2.92 (Opus $2.54 + Haiku $0.38), about 4 minutes. Small Opus team, Opus lead with 3 Opus helpers at low effort: 33, 0.4, $3.75 (lead $0.86 + helpers $2.89), about 3 minutes. Opus alone, 2 earlier runs re-scored: 37 and 40, $4.81, about 7 minutes" width="800">
</p>

Details: [Part 3](docs/v4-results.md#part-3-a-small-opus-team-instead-of-a-haiku-swarm)

**Part 4: a Haiku review loop.** Someone on Reddit asked whether a few rounds of Haiku reviewing Haiku would cut what the one Opus review has to fix. On v3's four coding tasks, I added 2 Haiku reviews before the Opus review and re-ran v3's setup alongside it, 5 runs per task each, 40 runs, scored blind.

- **It didn't pay.** Care points ended at 24 of 30 against 26, and every hidden test passed in 11 of 15 runs against 13.
- **The Haiku reviews helped a bit:** they added a missing release note in 2 of 5 runs and found a missed review bug in 3 of 4.
- **They also broke things.** In 3 of 5 runs on the endpoint task, a Haiku review threw out a working design for one that failed the hidden test, and the Opus review kept it. Once, a Haiku review turned an honest "couldn't reproduce" into a confident cause.
- **It cost 16% less ($1.31 against $1.56 per round), but that's spread on one task, and it took more than twice as long** (36 against 15 minutes).
- **The Opus review can break things too:** it rewrote a working design the same way once in each setup.

<p align="center">
  <img src="charts/v4-review-loop.png" alt="4 buildbot coding tasks, v4 Part 4, 5 runs per task, mean per round of the four tasks. Haiku, then Opus review: care points 26 of 30, every hidden test passing in 13 of 15 runs, $1.56 (Haiku $0.36 + Opus $1.20), about 15 minutes. Plus 2 Haiku reviews before the Opus review: care points 24 of 30, 11 of 15 runs passing, $1.31 (Haiku $0.25 + Opus $1.06), about 36 minutes" width="800">
</p>

Details: [Part 4](docs/v4-results.md#part-4-a-haiku-review-loop-before-the-opus-review)

**Part 5: the merge sentence on a second task.** On the buildbot review, "drop what you can't confirm" cut false claims from 9.4 to 1.4 per run. I checked it on a different docs check: beets' 80 plugin pages, 16 Haiku helpers, then the same saved reports merged by Opus with and without the sentence. 4 rounds, 12 runs, scored blind.

- **It didn't carry over.** False claims fell from 8.0 to 5.8 per run (28%, against 85% on buildbot), with 92% of the real errors kept and fewer false claims in 3 of 4 report sets. My rule needed at least half gone.
- **Why, as far as I can tell:** about half the false claims left were options the docs leave out. They're true, so checking the code confirms them, but my scoring counts a missing detail as false. The sentence did cut the factually wrong ones, from 18 to 10 over the 4 runs.
- **The fresh merge didn't beat the live one here:** 49 real errors and 5.8 false claims, against the live lead's 46 and 5.0, for 20% more ($2.60 against $2.16, Opus $2.22 + Haiku $0.38).

<p align="center">
  <img src="charts/v4-merge-task33.png" alt="80-page plugin docs check on beets, v4 Part 5, the same 16 saved Haiku helper reports per run merged again, mean over 4 runs. Live baseline, the Opus lead merges as it goes: 46 real errors, 5.0 false claims, $2.16 (Opus $1.78 + Haiku $0.38). Opus plus the skill's sentence, drop what you can't confirm: 49, 5.8, $2.60 (Opus $2.22 + Haiku $0.38). Opus, same wording without that sentence: 53, 8.0, $2.47 (Opus $2.09 + Haiku $0.38). No merge: 54, 15.5, $0.38" width="800">
</p>

Details: [Part 5](docs/v4-results.md#part-5-the-merge-sentence-on-a-second-task)

**[Read the v4.0 results and discussion](docs/v4-results.md)**

### v5: does it hold up elsewhere?

v5 checks earlier results on new ground, one part at a time, each designed and committed before any run.

**Part 1: the split sweep on a second codebase.** v3's 1/4/8/16-helper sweep, run again on beets' 80 plugin doc pages instead of buildbot's. 16 runs, 4 per setup, scored blind, with the rules fixed before any run.

- **It repeated.** 16 Haiku helpers found 43 real errors per run against 16 for 1 helper (2.7 times), for $2.01 (Opus $1.66, Haiku $0.35) against $1.43 (Opus $0.71, Haiku $0.72).
- **16 was the best value again, but only just:** 22 real errors per dollar, against 20 for 8 helpers and 11 for 1. That's within my rule's 10% tie band, where the setup that found more wins. Finds rose with every step up, and the worst 16-helper run beat the best 1-helper run.
- **The gain was smaller than on buildbot** (4.3 times there), and false claims rose with 16 helpers: 4 per run against 0-1.2.
- **Small pieces keep Haiku cheap:** with 1 helper, almost all of its cost was past the 100k-token price step; with 16, almost none.
- **It also found a skill bug:** a Haiku helper loaded my skill itself. Fixed before any run was scored.

<p align="center">
  <img src="charts/v5-split-beets.png" alt="80-page plugin docs check on beets, v5 Part 1, mean per run over 4 runs, an Opus lead with a fixed split. 1 Haiku helper: 16 real errors, range 9-23, 0 false claims, $1.43 (Opus $0.71 + Haiku $0.72), about 7 minutes. 4 Haiku helpers: 22, range 16-27, 1.2 false claims, $1.72 (Opus $1.02 + Haiku $0.71), about 4 minutes. 8 Haiku helpers: 34, range 29-40, 1.0 false claims, $1.72 (Opus $1.28 + Haiku $0.44), about 4 minutes. 16 Haiku helpers: 43, range 39-45, 4.0 false claims, $2.01 (Opus $1.66 + Haiku $0.35), about 4 minutes" width="800">
</p>

Details: [Part 1](docs/v5-results.md#part-1-the-split-sweep-on-a-second-codebase)

**Part 2: does a huge code side need smaller pieces?** My skill gives each helper about 400 lines of docs, counting only the docs. A GitHub review asked whether that holds when each doc line needs far more code to check. So I ran 6 and 16 Haiku helpers on two docs checks of about the same size: 18 beets plugin pages (light code side) and mypy's 3 error-code pages (about 50 lines of code per doc line, with 20 errors I planted). 16 runs, scored blind.

- **It holds.** 16 helpers found no more than 6 on either task: 25.5 against 25.8 real errors on beets, 33.8 against 32.0 on mypy, for 25% and 51% more money.
- **6 helpers, the skill's own count, were the best value on both:** mypy $1.40 a run (Opus $1.22, Haiku $0.18) against $2.12 (Opus $1.85, Haiku $0.27).
- **With Part 1 it draws a line:** splitting paid down to about 500 doc lines per helper there, and stopped paying below about 400 here.
- **Helpers coped with the big code side by searching it,** not reading it: on mypy they read less code per helper than on beets.

<p align="center">
  <img src="charts/v5-code-side.png" alt="Two docs checks of about 2,200 lines, v5 Part 2, mean per run over 4 runs, an Opus lead with a fixed split. beets, first quarter of the plugin docs: 6 Haiku helpers 25.8 real errors, range 24-28, 1.5 false claims, $1.21 (Opus $1.09 + Haiku $0.13), about 3 minutes; 16 Haiku helpers 25.5, range 20-29, 2.8 false claims, $1.52 (Opus $1.35 + Haiku $0.18), about 3 minutes. mypy, the error-code pages: 6 Haiku helpers 32.0, range 29-37, 0.5 false claims, $1.40 (Opus $1.22 + Haiku $0.18), about 4 minutes; 16 Haiku helpers 33.8, range 32-35, 1.2 false claims, $2.12 (Opus $1.85 + Haiku $0.27), about 4 minutes" width="800">
</p>

Details: [Part 2](docs/v5-results.md#part-2-does-a-huge-code-side-need-smaller-pieces)

**Part 3: a feature whose pieces depend on each other.** Splitting is easy when the pieces barely touch. So I picked the opposite: one buildbot feature that goes through the database, the API, the cleanup job, the tests and the docs. Four setups, 4 runs each, with the rules fixed before any run. It's also the first test of my plan guide, where Opus writes a plan in chunks, then Haiku does each chunk and Opus reviews it.

- **Every run passed everything:** all 17 hidden tests, buildbot's whole unit suite and 4 care checks. So the task didn't separate the setups on quality, and the answer is cost.
- **Haiku plus one Opus review cost half as much as Opus alone:** $0.93 (Opus $0.38, Haiku $0.55) against $1.95. It took about 9 minutes of work against 6.5.
- **The plan didn't help.** $1.96 (Opus $1.88, Haiku $0.08), the same as Opus alone, because the plan and its reviews cost more than they saved. Haiku had already passed everything without it, before any review.
- **Haiku helpers still paid:** $1.57 (Opus $1.52, Haiku $0.05), 19% less than Opus alone.
- **It's one clearly described task,** maybe too easy. It doesn't show that Haiku handles coupled code in general.

<p align="center">
  <img src="charts/v5-coupled.png" alt="One coupled feature on buildbot, v5 Part 3, mean per run over 4 runs. Every run in every setup passed all 17 hidden tests, the unit suite and the 4 care checks. Opus alone: $1.95, worst run $2.07, about 6 minutes of work. Opus plus Haiku helpers: $1.57 (Opus $1.52 + Haiku $0.05), worst $1.76, about 6 minutes. Haiku, then Opus review: $0.93 (Haiku $0.55 + Opus $0.38), worst $1.14, about 9 minutes. Plan in chunks, Haiku per chunk, Opus reviews each: $1.96 (Opus $1.88 + Haiku $0.08), worst $2.06, about 13 minutes" width="800">
</p>

Details: [Part 3](docs/v5-results.md#part-3-a-coupled-feature-with-and-without-a-plan)

**Part 4: does a longer review prompt help Haiku?** Haiku alone kept missing one subtle bug in a code review, but Haiku helpers found it every time when Opus wrote their prompt. So I tested the wording: v2's plain prompt, the same plus one line, and a full brief. 130 Haiku reviews, scored blind, with the rules fixed before any run.

- **On the first commit, the full brief doubled the finds:** 20 of 30 reviews found the subtle bug, against 10 of 30 with the plain prompt. The one line got 16, not enough to pass my rule.
- **On a second commit, it barely mattered:** 5.15 of 6 planted bugs per review, against 5.00. My rule needed 0.75 more, so nothing goes in the skill.
- **Haiku was already good:** with the plain prompt it found 5 of the 6 bugs in nearly every review, for about a cent. Both prompts missed the same one in 17 of 20 reviews.
- **The second commit was close to too easy,** so a small gain, or one on harder code, can't be ruled out.

<p align="center">
  <img src="charts/v5-review-prompt.png" alt="Haiku alone reviewing a commit with planted bugs, v5 Part 4, only the prompt changes. First commit, 30 reviews per prompt, reviews that found the subtle bug: plain prompt 10 of 30, $0.0052, 18 seconds; plus one line 16 of 30, $0.0064, 23 seconds; full brief 20 of 30, $0.0077, 30 seconds; no false claims. Second commit, 20 reviews per prompt, planted bugs found per review: plain prompt 5.00 of 6, 0.20 false claims, $0.0117, 37 seconds; full brief 5.15 of 6, 0.30 false claims, $0.0158, 43 seconds" width="800">
</p>

Details: [Part 4](docs/v5-results.md#part-4-does-a-longer-review-prompt-help-haiku)

**The skill after v5:** three small changes that were waiting for these tests. Mode 3's review now runs the project's tests. Mode 3's steps moved to their own file, so the skill adds about a third less text to every session that doesn't use them. The plan guide now says it's been measured once. Every v5 run used the version before these changes. Details: [the skill after v5](docs/v5-results.md#the-skill-after-v5)

Next is v6: a harder coding task, to find where Haiku breaks, and whether the skill picks the right setup by itself on new tasks, which I haven't tested yet.

**[Read the v5.0 results and discussion](docs/v5-results.md)**

## What I'd use today

| What you're doing | What I'd use | Why |
| --- | --- | --- |
| A small, testable coding task you'll review yourself | **Haiku alone** | 1-10% of Opus alone's cost on five harder coding tasks, with working code in every run, in about 60% of the time |
| Coding where care matters | **Opus delegating to Haiku** | 28% cheaper than Opus alone on those tasks, and Opus reviews the work, but a few minutes slower |
| Coding where care matters, at a lower cost | **Haiku, then one Opus review** | 61% cheaper than Opus alone on four buildbot tasks and 52% cheaper on a coupled feature, and the review caught most of what Haiku left out; on the four tasks, a little less reliable than Opus delegating to Haiku, and about 40% slower |
| A big review or audit | **Opus with many Haiku helpers, one small piece each** | On an 85-page docs check, 16 Haiku helpers found more than twice what Opus alone found, for 42% of the cost, and as much as 16 Opus helpers for a quarter of theirs. On a second codebase, 16 helpers again found the most and were the best value, narrowly. About 400 doc lines per helper was enough, even with a huge code side |
| A big review on a budget | **A Haiku session with many Haiku helpers and Haiku verifiers** | On the same docs check, it found about 90% of what Opus with 16 Haiku helpers found, with about the same false claims, for about a quarter of the cost. It passed my rule by a hair, and you have to start the Haiku session yourself |
| Reviewing code, or anything where every case has to be covered | **Keep Opus involved** | In v2 it found all 3 planted bugs in every review run, where Haiku alone found 2 of 3 both times. In v5, Haiku alone with the same prompt still missed the subtle one in 20 of 30 reviews, though on a second commit it found 5 of 6 |

<p align="center">
  <img src="charts/haiku-alone.png" alt="Five harder coding tasks: Opus alone $5.49, spontaneous Opus $5.65, skill-routed $5.41, forced Haiku $3.96, Haiku alone $0.28, Sonnet alone $1.32, all with working code. Docs check: Opus alone $4.81 finding 36 and 38 of 92 real errors, spontaneous Opus $4.64 finding 39 and 35, skill-routed $3.56 finding 55 and 70, forced Haiku $2.17 finding 58 and 63, Haiku alone $2.03 finding 42 and 41, Sonnet alone $2.53 finding 39 and 64. Wall time per run: about 21, 22, 24, 27, 13 and 11 minutes for the coding tasks, and about 7, 9, 4, 6, 12 and 6 minutes for the docs check, in the same order" width="800">
</p>

**Treat these as strong hints, not proof.** In v1 and v2 most setups ran twice per task (v3's ran 5 times, spread over several days), costs are API prices used as a proxy for subscription usage, and Claude Opus wrote my hidden tests and verified the errors. Three of those tests had flaws, reported in the results. Even tasks built to trip it up didn't make Haiku alone clearly fail, so I don't know where its limit is. Test on your own work.

**Takeaway: cheaper tokens don't necessarily mean cheaper tasks, and the most expensive model isn't always the one doing the useful work. Measure the whole workflow.**

## Setup

Requires Claude Code 2.1.305 or later, Python 3.8+, and `CLAUDE_CODE_SUBAGENT_MODEL` unset.

Install with the three lines in [Quick start](#quick-start-let-opus-pick-the-cheapest-setup-that-works). The skill is installed as a link, so updates to your clone apply right away. To run the checker on all your transcripts, from the repo root: `python3 scripts/verify_models.py` (options in [Check your own transcripts](#check-your-own-transcripts)).

Start a prompt with `Use the model-router skill.` to trigger it, or `no routing.` to turn it off. Short how-to (modes, handy phrases, subscription or API key): [`skill-instruction.md`](skill-instruction.md). Since v3.0 the skill follows the v1-v3 results; tag `v3.0` has the version the benchmarks ran. Per-run numbers are in [`data/results.md`](data/results.md).

**Where it works:**

- **Claude Code in a terminal, and the Code tab of the Claude desktop app.** Both load skills from `~/.claude/skills/` on your machine.
- **Local sessions only.** Cloud sessions (claude.ai/code) can't see your `~/.claude/skills/` folder, so the skill isn't there. Everyone who wants it installs it on their own machine.
- **Not in regular claude.ai chats.** They can't start subagents or sessions, so the skill has nothing to do there. Don't upload it to claude.ai: a synced copy is a frozen snapshot that would load next to your local one.

**Mode 3 (the Haiku handoff):** the skill gives you one short command, `bash ~/.claude/model-router/next.sh`, which starts Haiku on the latest handoff. Run it in a second terminal (in the desktop app, a second tab of the Terminal panel), and keep the first session open. Haiku saves its final answer next to the prompts, and the first session notices it and starts the Opus review by itself (it waits up to 60 minutes; if it doesn't start, paste the `Follow .../review-prompt.md` line it gave you). In an open Haiku chat (for example a desktop app session), type `/clear` first if it isn't new, then paste the full Haiku prompt the skill prints. The automatic review has worked on a small task, both in desktop app sessions and in a terminal.

**API mode (opt-in, tested once on a small task):** if you started a terminal session on an API key (`ANTHROPIC_API_KEY` set, and you said yes when `claude` asked to use it), add `haiku api` to a mode 3 task, or put `api` in `~/.claude/model-router/mode3` to make it the default. Opus then starts Haiku itself in the background, with `claude -p` capped at $0.50, and reviews when it's done. Everything bills the key. Terminal sessions only: the desktop app's chat ignores API keys. Don't use it in a session where you said no to the key: `claude -p` always uses a key it finds, so Haiku would bill the key while Opus bills your subscription.

## Recommended plan guide

**Why:** the skill decides per task, so it does best when the work arrives in the right pieces. A Haiku session starts cold and sees only its prompt, so each piece has to stand on its own. Every piece sent to Haiku also costs one Opus handoff and one Opus review, and on the API those two are most of the bill, so tiny pieces waste money. And a step that comes with a check it can run is easier for Haiku to finish and for Opus to review. Anthropic's own [best practices](https://code.claude.com/docs/en/best-practices) say much the same (write the plan to a file, give each piece a pass or fail check, review against the plan) but don't give a format. This is mine. It's a recommendation. I've measured it once, on a feature Haiku could already do without a plan: it didn't help there, and cost about the same as Opus alone ([v5 Part 3](docs/v5-results.md#part-3-a-coupled-feature-with-and-without-a-plan)). Harder work isn't tested yet.

Ask Opus to write the plan to a file (for example `PLAN.md`) as **chunks**, where each chunk is one task for the skill:

- **Goal:** one or two lines.
- **Files or area:** where the work happens.
- **Done:** a check you can run, like a test or a command, and what it should show.
- **Depends on:** which chunks must be finished first.
- **Risk:** anything security-sensitive, data migrations or an unclear ask. These go to Opus, not Haiku.

Rules of thumb:

- Group small related steps into one chunk: one handoff and one review instead of three.
- Keep risky steps, and steps that need another chunk's result, in chunks of their own.
- Keep each chunk to a few steps. Very long Haiku sessions cost more per request once its context passes about 100k tokens.
- Commit after each reviewed chunk, so the next handoff starts from a clean project.

The skill follows this format when you ask it for a plan (`skills/model-router/plan-guide.md`). Then work through it one chunk at a time: `Use the model-router skill. Do chunk 3 of PLAN.md.`

## Use at your own risk

This applies to any skill, script or other file in this repo, in any version, past or future:

- **It spends usage on your account.** The skill starts subagents and sessions that count toward your Claude plan's limits. Any script that uses an API key bills that key. Set a spend limit on the key first.
- **It runs commands and changes files in your project.** Try it on a throwaway copy or a clean git branch first, and read what it does before you approve it.
- **The results are measurements, not promises.** The savings and accuracy in the results pages come from my own runs on specific tasks. Yours may differ.
- **Anthropic's terms are up to you.** You're responsible for using it within Anthropic's terms for your own account. On a subscription the skill never starts Claude Code sessions by itself; that only happens on an API key.
- **No warranty.** Everything here is provided as is, under the [MIT license](LICENSE). I'm not responsible for costs, lost work or any other damage from using it.

## Credits

The routing skill's design (default to Haiku, escalate only with a reason, a routing log, user overrides) follows [Maleko91/claude-code-adaptive-subagents](https://github.com/Maleko91/claude-code-adaptive-subagents), which reports 3-15x token savings. The `SKILL.md` here was written separately. What this repo adds is the checker, which verifies which model actually ran, and the head-to-head comparison against forced Opus.

## License

[MIT](LICENSE). Use, modify and share it freely; keep the copyright notice so the credit stays with the work.
