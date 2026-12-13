# v5.0 results and discussion (Parts 1 and 2)

[Back to the README](../README.md) · [v1.0 results](v1-results.md) · [v2.0 results](v2-results.md) · [v3.0 results](v3-results.md) · [v4.0 results](v4-results.md)

> **Costs corrected on 13 December 2026.** The checker had two price errors: Sonnet's cache reads (too high) and the main session's 1-hour cache writes (too low). Every cost on this page is recalculated from the transcripts. Figures as first published, and what changed: [cost corrections](cost-corrections.md).

## Part 1: the split sweep on a second codebase

In v3, I split buildbot's 85-page docs check across exactly 1, 4, 8 or 16 Haiku helpers. 16 helpers found 4.3 times what 1 helper found, for not much more money, and were the best value. That was one task on one codebase, and the skill's "about 400 lines per helper" rule leans on it. A GitHub review asked for the same sweep on a second codebase. **Part 1 asks: does the same shape show up on a different docs check, in a different codebase?** Design and rules committed before any run ([`data/tasks-v23.md`](../data/tasks-v23.md)).

**The task:** task 33 from v1. Check every page in beets' plugin docs against the code. 80 pages, 8,331 lines, only real errors, nothing planted.

**The setups:** an Opus lead with my skill and exactly 1, 4, 8 or 16 Haiku helpers. Each helper gets a fixed group of pages, the same groups in every run ([`data/splits-v23.txt`](../data/splits-v23.txt)), cut the same way as v3's. That's about 8,300, 2,100, 1,000 and 500 doc lines per helper. The skill's own rule (lines ÷ 400, at most 16) would pick 16 here.

4 rounds, 16 runs, order rotated each round, Claude Code 2.1.331. Every counted run used exactly the helpers asked for, all on Haiku, and ended with the whole report. Scored blind as in v4 Part 5: fresh Opus sessions, one batch per round holding the 4 answers, setup words and anything that gave the helper count away stripped, answers shuffled, each claim checked against the code. The list of known errors was v4 Part 5's final list (101 errors, 48 of them borderline). The judges added 7 new ones, so the final list has 108. 488 claims were judged.

| Mean per run (4 runs) | Real errors (worst-best) | Excluding borderline | False claims | Cost (cheapest-dearest) | Real errors per $ | Wall time |
| --- | --- | --- | --- | --- | --- | --- |
| 1 Haiku helper | 16.2 (9-23) | 10.2 | 0.0 | $1.43 (Opus $0.71, Haiku $0.72), $1.31-1.74 | 11.3 | 6.5 min |
| 4 Haiku helpers | 22.2 (16-27) | 14.2 | 1.2 | $1.72 (Opus $1.02, Haiku $0.71), $1.46-2.19 | 12.9 | 4.2 min |
| 8 Haiku helpers | 33.8 (29-40) | 21.8 | 1.0 | $1.72 (Opus $1.28, Haiku $0.44), $1.62-1.84 | 19.6 | 3.7 min |
| **16 Haiku helpers** | **43.2 (39-45)** | **29.2** | **4.0** | **$2.01 (Opus $1.66, Haiku $0.35), $1.84-2.18** | **21.5** | **3.9 min** |

<p align="center">
  <img src="../charts/v5-split-beets.png" alt="80-page plugin docs check on beets, v5 Part 1, mean per run over 4 runs, an Opus lead with a fixed split. 1 Haiku helper: 16 real errors, range 9-23, 0 false claims, $1.43 (Opus $0.71 + Haiku $0.72), about 7 minutes. 4 Haiku helpers: 22, range 16-27, 1.2 false claims, $1.72 (Opus $1.02 + Haiku $0.71), about 4 minutes. 8 Haiku helpers: 34, range 29-40, 1.0 false claims, $1.72 (Opus $1.28 + Haiku $0.44), about 4 minutes. 16 Haiku helpers: 43, range 39-45, 4.0 false claims, $2.01 (Opus $1.66 + Haiku $0.35), about 4 minutes" width="800">
</p>

**Against the rules fixed before the runs:**

1. **More helpers find more: holds.** 16 helpers found 2.66 times what 1 helper found. The rule asked for at least 1.5 times.
2. **16 is the best value: holds, but only on the tie rule.** 21.5 real errors per dollar against 19.6 for 8 helpers. That's 9% behind, inside the rule's 10% tie band, and the rule then picks the setup that found more: 16 helpers, with 43 against 34. *(At the first published prices 8 helpers were 12% behind, outside the band.)*

So **the sweep repeats on a second codebase.** Nothing in the skill changes: it already picks 16 helpers for a job this size.

**What it shows.**

- **Finds rose steadily with the helper count.** On buildbot, 4 helpers beat 8. Here each step up found more, and the worst 16-helper run (39) beat the best 1-helper run (23).
- **The cost rose much less than the finds.** The lead's Opus cost rose with more helpers ($0.71 to $1.66), and the Haiku cost fell ($0.72 to $0.35). The whole run went from $1.43 to $2.01, 40% more, for 2.7 times the finds.
- **Why the Haiku cost fell:** past 100k tokens per request Haiku costs 5 times more. With 1 helper, 96% of the Haiku cost was past that step; with 4 helpers 82%, with 8 52%, with 16 only 6%. Small pieces keep each helper's context short.
- **The gap is smaller than on buildbot:** 2.7 times, against 4.3. One helper found nearly as much as on buildbot (16 against 20 real errors), while 16 helpers found 43 of the 108 known errors, against 86 of 160 there. Beets' docs have fewer errors per page, and half of those on the list are borderline.
- **False claims rose with 16 helpers,** as on buildbot: 4.0 per run, against 0 to 1.2 for the others (buildbot: 10.0 against 0.2 to 3.2). The single helper reported so little that it made no false claims at all.
- **Faster too:** 16 helpers took about 4 minutes, 1 helper about 6.5.

**Where the lead's money goes** (Opus, mean per run, from the transcripts). Before the first helper started: $0.28 (1 helper) to $0.46 (16). While helpers ran: $0 (1 helper, the lead just waits) to $0.86 (16, since reports come back one at a time and the lead checks them as they land). After the last one finished: $0.43, $0.19, $0.22 and $0.34. Cache reads were 84-98% of tokens and 18-58% of the estimated cost; the share of cost falls as the helper count rises (1 helper 38-58%, 16 helpers 18-27%).

**What a single helper did.** In the 1-helper runs the helper skimmed. It wrote scripts to pull defaults and options out of the code instead of reading each page against it, and in one run it skipped about 25 pages. That lead noticed and redid those pages itself. Three of the four leads noted that 8,331 lines was too much for one helper.

**Next to earlier runs (no rule):**

- **v4 Part 5's live 16-helper runs** (same prompt, two days earlier, possibly an older skill): 46 real errors and 5.0 false claims per run for $2.16, scored then on a slightly smaller list. That's close to this part's 43, 4.0 and $2.01.
- **v1's Opus alone on this task** found 41 and 33 of the 61 errors known then. Different list, Claude Code version and skill, so it's context only, but it lands about where 16 Haiku helpers do here, at a much higher cost.

**Notes (labelled):**

- *Pilot on the old skill.* The first two runs, with 1 and 4 helpers, showed a bug: a Haiku helper loaded my skill. The skill's narrower trigger (from the GitHub review fixes) fired inside helpers too. I stopped, fixed the skill (it now tells a helper to ignore it), and restarted with new tags before any scoring. Those two runs ($1.10 and $1.29) aren't scored. No helper loaded the skill in any of the 16 counted runs.
- *All 4 rounds ran on one day* (10 December), against the design's 2 rounds a day. I decided that after reading the run reports, before any scoring. Every round still ran all four setups, rotated, so they're compared under the same conditions, but the results speak for that day's Claude Code.
- *One run hit the usage limit* (16 helpers, round 4, about $0.72 at the first published prices, no answer). It was set aside and re-run under the next tag, as the design says.
- *One "new" error was an old wrong one.* A judge listed "album imports set only the album's added date" as new. It's the claim v4 Part 5 showed wrong (saving the album copies the date to its items). I checked it in the code. It counts as false, and later batches got a short list of claims already shown wrong.
- *One false verdict was reversed.* A judge marked "mbsync looks albums up by the album's data source first" false, and a later judge listed the same doc line as a new (borderline) error. The code agrees with the later one, so I count it as real. It moves the 4-helper mean from 22.0 to 22.2 and changes no rule.
- *Spot checks:* I checked all 7 new finds and the false verdicts in the code. The new finds hold, and 6 of them are borderline. The false verdicts are mostly "missing detail" claims (an option list that leaves an option out), which the scoring counts as false in every setup, plus the two known wrong claims.

**Limits.** 4 runs per setup, all on one day. The judge is Claude Opus, and so is the lead. A non-Opus judge was considered for v5 and set aside. The known list comes from v1's runs and v4 Part 5's 16-helper runs, so it may lean toward what 16 helpers find, although new finds from any setup were judged and added. Still docs checks, the friendly case for splitting, since pages barely overlap. Command audit: every run stayed in its clone, apart from read-only searches for installed Python packages, one read of a file in another beets clone, one helper running beets with a throwaway config in its own scratch folder, and a few temporary files, which I removed. Cost of Part 1: $27.55 for 16 runs (Opus $18.69, Haiku $8.87), about $30.70 with the pilot and the limit run, plus $5.10 for 4 judge batches.

**Takeaway: on a second codebase, splitting a big review into small pieces helped again. 16 Haiku helpers found 2.7 times what 1 found, for 40% more money, and were narrowly the best value. The gain was smaller than on buildbot, but the shape held.**

## Part 2: does a huge code side need smaller pieces?

My skill splits a big docs check by counting only the doc lines: one helper per 400 lines, at most 16. The GitHub review pointed out that helpers mostly read code, not docs. On buildbot and beets each doc page sat on only 3-4 times as much code. **Part 2 asks: when each doc line needs far more code to check, do smaller pieces help more than they do on a light code side?** Design and rules committed before any run ([`data/tasks-v24.md`](../data/tasks-v24.md)).

**The tasks:** two docs checks of about the same size, so the skill's rule picks 6 helpers for both.

- **beets, light code side:** the first quarter of the plugin pages, 18 pages, 2,089 lines. Each page checks against its own plugin module. Only real errors.
- **mypy, heavy code side:** the 3 error-code pages ([python/mypy](https://github.com/python/mypy), MIT), 2,294 lines and 79 error codes, checked against about 116,000 lines of code. That's about 50 lines of code per doc line. One code's behaviour can sit in a 9,000-line file. I planted 20 doc errors in a private copy, as on buildbot in v3: 10 shallow ones settled in the error-code list or the flag list, and 10 deep ones settled elsewhere (an example message's wording, what the checker does). Real errors count as well.

**The setups:** an Opus lead with my skill and exactly 6 or 16 Haiku helpers, each on a fixed group of doc lines, the same groups in every run ([`data/splits-v24-beets.txt`](../data/splits-v24-beets.txt), [`data/splits-v24-mypy.txt`](../data/splits-v24-mypy.txt)). That's about 350-380 and 130-145 doc lines per helper.

4 rounds, 16 runs, order rotated each round, Claude Code 2.1.331. Every counted run used exactly the helpers asked for, all on Haiku, and ended with the whole report. Scored blind as in Part 1: fresh Opus sessions, two batches of 4 answers per task, setup words and anything that gave the helper count away stripped, answers shuffled, each claim checked against the code. The beets list started from Part 1's final list cut to these 18 pages (28 errors). The mypy list started with the 20 plants. The judges added 16 new errors on beets and 22 on mypy, so the final lists have 44 and 42. 492 claims were judged.

**Gain** is 16 helpers' mean real errors divided by 6 helpers'.

| Mean per run (4 runs) | Real errors (worst-best) | Excluding borderline | False claims | Cost (cheapest-dearest) | Real errors per $ | Wall time |
| --- | --- | --- | --- | --- | --- | --- |
| **beets, 6 helpers** | **25.8 (24-28)** | **16.0** | **1.5** | **$1.21 (Opus $1.09, Haiku $0.13), $1.14-1.30** | **21.2** | **2.8 min** |
| beets, 16 helpers | 25.5 (20-29) | 16.0 | 2.8 | $1.52 (Opus $1.35, Haiku $0.18), $1.33-1.63 | 16.7 | 3.0 min |
| **mypy, 6 helpers** | **32.0 (29-37)** | **27.5** | **0.5** | **$1.40 (Opus $1.22, Haiku $0.18), $1.28-1.47** | **22.8** | **3.7 min** |
| mypy, 16 helpers | 33.8 (32-35) | 28.2 | 1.2 | $2.12 (Opus $1.85, Haiku $0.27), $1.76-2.42 | 15.9 | 4.1 min |

<p align="center">
  <img src="../charts/v5-code-side.png" alt="Two docs checks of about 2,200 lines, v5 Part 2, mean per run over 4 runs, an Opus lead with a fixed split. beets, first quarter of the plugin docs: 6 Haiku helpers 25.8 real errors, range 24-28, 1.5 false claims, $1.21 (Opus $1.09 + Haiku $0.13), about 3 minutes; 16 Haiku helpers 25.5, range 20-29, 2.8 false claims, $1.52 (Opus $1.35 + Haiku $0.18), about 3 minutes. mypy, the error-code pages: 6 Haiku helpers 32.0, range 29-37, 0.5 false claims, $1.40 (Opus $1.22 + Haiku $0.18), about 4 minutes; 16 Haiku helpers 33.8, range 32-35, 1.2 false claims, $2.12 (Opus $1.85 + Haiku $0.27), about 4 minutes" width="800">
</p>

**Against the rules fixed before the runs:** the gain was 0.99 on beets and 1.05 on mypy.

1. **Smaller pieces help on the heavy code side: fails.** The rule asked for a mypy gain of at least 1.25.
2. **They help more than on the light side: fails.** It asked for at least 1.2 times beets' gain (1.19).

So **400 doc lines per helper holds, even with a huge code side.** Nothing in the skill changes.

**What it shows.**

- **16 helpers found no more than 6 on either task,** for 25% more money on beets and 51% more on mypy. 6 helpers, the skill's own count, were the best value on both.
- **It fits Part 1.** There, going from 8 to 16 helpers on 8,331 lines (about 1,000 to 520 lines each) still paid. Here 6 helpers already had about 350-380 lines each, and going smaller added nothing. So splitting pays until a helper has about the skill's 400 lines, then stops.
- **Over all 4 runs, both setups found about the same errors:** 39 and 37 of the 44 on beets, 40 and 40 of the 42 on mypy.
- **The plants hit a ceiling.** Both setups found 19 of the 20 in almost every run, and deep plants as often as shallow ones (6 helpers 9.5 and 9.5, 16 helpers 9.8 and 9.5). So the plants can't show a difference here. The real errors decide it, and those didn't move either.
- **False claims rose a little with 16 helpers,** as in Part 1: 2.8 against 1.5 on beets, 1.2 against 0.5 on mypy.
- **16 helpers cost much more on mypy,** mostly in the lead. While its helpers ran, the lead spent $1.18 a run against $0.63 with 6 helpers. 16 reports come back one at a time, and each claim about mypy takes the lead a search through a big checker to confirm. Rounds 3 and 4 cost $2.42 each, against $1.76 and $1.88 in rounds 1 and 2.

**What the helpers read** (mean per helper, lines shown in tool outputs, from the transcripts):

| Setup | Doc lines | Code lines | Code share | Peak context, mean (max) | Requests over 100k |
| --- | --- | --- | --- | --- | --- |
| beets, 6 helpers | 299 | 2,263 | 88% | 79k (96k) | 0 |
| beets, 16 helpers | 230 | 1,229 | 84% | 55k (79k) | 0 |
| mypy, 6 helpers | 526 | 913 | 63% | 76k (112k) | 9 |
| mypy, 16 helpers | 164 | 530 | 76% | 57k (83k) | 0 |

The surprise: **mypy's helpers read less code than beets' helpers, not more.** With a huge code side they search it (grep for the error code, then read a few lines around it) instead of reading whole files. On beets they read each plugin's module whole. So a big code side didn't fill their context: only one helper in all 16 runs went past 100k tokens per request. Each helper starts at about 33k, the system prompt and the task.

**Where the lead's money goes** (Opus, mean per run). Before the first helper started: $0.37 and $0.43 on beets (6 and 16 helpers), $0.38 and $0.48 on mypy. While helpers ran: $0.44 and $0.55, $0.63 and $1.18. After the last one finished: $0.27 and $0.37, $0.21 and $0.19. Cache reads were 83-95% of tokens and 15-36% of the estimated cost.

**Notes (labelled):**

- *All 4 rounds ran on one day* (11 December), against the design's 2 rounds a day. I decided that after reading rounds 1 and 2's run reports, before any scoring, and labelled it in the design before round 3. Every round ran all four setups, rotated, so they're compared under the same conditions, but the results speak for that day's Claude Code.
- *Two verdicts were made consistent.* Twice, a later judge listed as a new error a doc line that an earlier judge had marked false: acousticbrainz's `force` setting, which import ignores, and the "missing await" example comment in mypy, which isn't mypy's real message. Both times the code agrees with the later judge, so the earlier claims count as real, the same rule as Part 1. Both are borderline.
- *Spot checks:* I checked in the code every new find that isn't borderline, most of the borderline ones, and a sample of the false verdicts. The new finds hold. 14 of the 16 beets ones are borderline, and 9 of the 22 mypy ones. Most of mypy's real errors are example messages the docs show with the wrong wording, such as `Revealed type is "builtins.str"` where mypy prints `"str"`, or a deprecation message without its "function" prefix.
- *One beets run with 16 helpers had 6 permission denials* on read-only `grep` and `sed` commands inside its clone, a misfire of auto mode's checker. The helpers fell back to reading files. The run counts, but those helpers may have missed a few checks.

**Limits.** 4 runs per setup, all on one day. Two codebases, not one with only the code size changed: Python typing is harder than plugin options. Comparing each task's own gain takes out most of that, but not all. The planted errors were too easy to separate the setups, so mypy's result rests on its real errors (22 found by the judges, plus the plants). The judge is Claude Opus, and so is the lead. Only two helper counts, so this can't find the best size, only that going below the skill's count didn't pay here. Command audit: every run stayed in its clone, apart from read-only searches for installed packages, mypy helpers running mypy from their clone with packages borrowed read-only from another local environment, and a few scratch files outside the helpers' own scratch folders, which I removed. Nothing was installed. Cost of Part 2: $25.04 for 16 runs (Opus $22.02, Haiku $3.02), plus $5.07 for 4 judge batches.

**Takeaway: a huge code side didn't change the answer. At the skill's own count, about 400 doc lines per helper, 16 helpers found no more than 6 on either task, for 25-51% more money. The helpers coped by searching the code instead of reading it all.**
