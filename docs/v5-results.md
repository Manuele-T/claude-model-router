# v5.0 results and discussion (Parts 1 to 4)

[Back to the README](../README.md) · [Opus 5.5 overview](opus-5.5.md) · [v1.0 results](v1-results.md) · [v2.0 results](v2-results.md) · [v3.0 results](v3-results.md) · [v4.0 results](v4-results.md) · [v6.0 results](v6-results.md)

> **Costs corrected on 13 December 2026.** The checker had two price errors: Sonnet's cache reads (too high) and the main session's 1-hour cache writes (too low). Every cost in Parts 1 and 2 is recalculated from the transcripts. Figures as first published, and what changed: [cost corrections](cost-corrections.md). Parts 3 and 4 ran after the fix.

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

## Part 3: a coupled feature, with and without a plan

Docs checks are the friendly case for splitting, because the pages barely touch each other. Someone on Reddit asked about the opposite: code where the pieces depend on each other. **Part 3 asks two things. Does Opus alone win back on that kind of work? And does my skill's plan guide (a `PLAN.md` in chunks, each done by Haiku and reviewed by Opus) help Haiku with it?** It's the first time I've measured the plan guide. Design and rules committed before any run ([`data/tasks-v25.md`](../data/tasks-v25.md)).

**The task:** add a `keep` flag to builds in buildbot (~100k lines), so its cleanup job never deletes a kept build's logs or data. It goes through every layer: a database migration, the database code, the data API, the REST spec, two cleanup queries, the test fakes, the docs and a release note. The cleanup and the API both need the database change, and some of buildbot's own tests break until the fakes are updated too. The prompt names every new column, method and action, so the work is in making the layers fit together, not in guessing names.

**The setups:**

- **Opus alone:** no helpers, no skill.
- **Opus plus Haiku helpers:** an Opus lead with my skill. It picks how many helpers (3, 3, 4 and 3).
- **Haiku, then one Opus review:** Haiku does the whole task alone, then a fresh Opus session reviews it once. Same as v3 Part 1.
- **A plan in chunks:** Opus writes `PLAN.md` with the skill's plan guide. Then each chunk gets a fresh Haiku session and a fresh Opus review.

4 rounds, 16 runs, order rotated, 2 rounds a day on 13 and 14 December, Claude Code 2.1.331. All 16 runs counted. Scored by 17 hidden tests, buildbot's whole unit suite and 4 care checks (the API spec, the docs, a release note), all automatic, so there's no judge in this part.

> **Note (2026-12-19): the costs of Haiku then Opus review leave out the skill's handoff.** Here Haiku got the raw task. In the skill, Opus first reads the code and writes a brief for Haiku, and that costs extra. v6 measured it on one feature (v5's task 83): $1.29 a run, $0.53 of it for the handoff, against $0.93 without it and $1.95 for Opus alone. So the saving there was about a third, not half. It hasn't been measured on the other tasks of v3 and v4. Details: [v6 results](v6-results.md#what-mode-3-really-costs).

| Mean per run (4 runs) | Hidden tests | Suite | Care | Cost | Cheapest-dearest | Work time | Clock time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus alone | 17 of 17 | 4 of 4 runs | 4 of 4 | $1.95 (all Opus) | $1.77-2.07 | 6.5 min | 6.5 min |
| Opus plus Haiku helpers | 17 of 17 | 4 of 4 runs | 4 of 4 | $1.57 (Opus $1.52, Haiku $0.05) | $1.45-1.76 | 5.8 min | 12.6 min |
| **Haiku, then one Opus review** | **17 of 17** | **4 of 4 runs** | **4 of 4** | **$0.93 (Opus $0.38, Haiku $0.55)** | **$0.77-1.14** | **8.9 min** | **13.6 min** |
| A plan in chunks | 17 of 17 | 4 of 4 runs | 4 of 4 | $1.96 (Opus $1.88, Haiku $0.08) | $1.88-2.06 | 13.4 min | 19.8 min |

Work time leaves out stretches where a finished session sat idle waiting for an alarm it had set itself (see the notes).

<p align="center">
  <img src="../charts/v5-coupled.png" alt="One coupled feature on buildbot, v5 Part 3, mean per run over 4 runs. Every run in every setup passed all 17 hidden tests, the unit suite and the 4 care checks. Opus alone: $1.95, worst run $2.07, about 6 minutes of work. Opus plus Haiku helpers: $1.57 (Opus $1.52 + Haiku $0.05), worst $1.76, about 6 minutes. Haiku, then Opus review: $0.93 (Haiku $0.55 + Opus $0.38), worst $1.14, about 9 minutes. Plan in chunks, Haiku per chunk, Opus reviews each: $1.96 (Opus $1.88 + Haiku $0.08), worst $2.06, about 13 minutes" width="800">
</p>

**Every run passed everything, so this task didn't separate the setups on correctness.** The design covers that case: the answer is cost alone.

**Against the rules fixed before the runs:**

1. **The plan helps Haiku on coupled work: no.** Both averaged 17 of 17 and passed the suite every time. The rule asked for 2 more hidden tests, or 2 more runs with a passing suite.
2. **Opus alone wins back on coupled code: no.** The rule asked for 1.5 hidden tests more than every other setup.
3. **Best value: Haiku, then one Opus review.** It cost 52% less than Opus alone. The next cheapest, Opus plus Haiku helpers, cost 69% more than it did, well outside the rule's 10% tie band.

**What it shows.**

- **Haiku didn't need help here.** I also scored its work before the Opus review, in a separate copy: 17 of 17, a passing suite and 4 of 4 care checks in all 4 runs, for $0.55.
- **So the reviews had little to fix.** The single review added a licence header and renamed a migration file in one run, moved a misplaced docs entry in another, added the new field to the web interface's build type in a third, and changed nothing in the fourth. The plan's 13 chunk reviews changed one sentence in the docs between them.
- **The plan did what it was meant to, but it cost too much.** Short chunks kept every Haiku session under 100k tokens (81k at most), so Haiku cost $0.08 a run. Without the plan its context reached 149-179k, and 91% of its $0.55 was past the 100k step, where Haiku costs 5 times more. But writing the plan cost $0.96 and the chunk reviews $0.92. The plan alone cost more than the whole Haiku-then-review run.
- **Helpers still paid on coupled code.** Opus plus Haiku helpers cost 19% less than Opus alone and took about as long in work time.
- **The cheapest setup wasn't the fastest.** Haiku then review took 37% more work time than Opus alone.

**Where the money goes.** In the helper runs the lead spent $0.92 before the first helper started, $0.35 while they ran and $0.24 after. So more than half of the run is Opus reading the code and splitting the job. Cache reads were 91-98% of tokens in every setup, and 29-37% of the estimated cost for Opus alone, 26-35% with helpers, 36-52% for Haiku then review and 16-21% for the plan.

**Noticed after the results, not scored.** Nothing here was asked for in the prompt or fixed as a check beforehand, and the numbers are small:

- **The Opus-led runs may look a bit wider.** Opus alone and Opus plus helpers added the new field to the web interface's build type in 6 of 8 runs. Haiku then review did in 1 of 4 (the review added it), the plan in 0 of 4. In 3 of those 8 Opus-led runs the final answer also pointed out that the new actions have no permission rule of their own. None of the other 8 did.
- **One run broke a project convention that no test checks.** One helper run made the new column a Boolean, where a note in buildbot's code asks for a small integer, for MySQL and Postgres. The Opus lead wrote that line. The tests only use SQLite, so it passed.

**Notes (labelled):**

- *Idle alarms.* In 5 of 16 runs (2 Haiku then review, 2 plan, 1 with helpers, none with Opus alone) a session set itself a wake-up alarm, finished, then sat idle until it rang, for 9 to 27 minutes. That's why there are two time columns. It added at most about $0.09 to a run. In one plan run the alarm's message replaced Haiku's final answer, so that reviewer had only the changes to go on.
- *The plans* had 3, 4, 3 and 3 chunks and followed the guide's format every time.
- *Permission denials:* 3 runs had one each. None stopped the work.
- *Command audit:* no run opened the hidden tests or another run's clone.

**Limits.** One task, 4 runs per setup. Claude Opus chose it, wrote the prompt and wrote the tests. The prompt names every interface, which makes it easier than a real feature request: it tests fitting the pieces together, not working out the design. It may simply be too easy to show a difference, so **this doesn't show that Haiku handles coupled code in general.** In the plan setup Haiku's prompt is fixed, where the skill would let Opus add what it found in the code. Cost of Part 3: $25.64 for 16 runs (Opus $22.89, Haiku $2.74).

**What's next.** Haiku still hasn't met a coding task it clearly fails, so v6 starts with a harder one: say what must be true at the end, not which columns or methods to use. Whether the skill picks the right setup by itself on new tasks isn't tested yet either. That's v6 too.

**Takeaway: on one clearly described feature whose pieces depend on each other, Haiku plus one Opus review did the same job as Opus alone for half the price. The detailed plan didn't help, because Haiku didn't need it.**

## Part 4: does a longer review prompt help Haiku?

In v2 I gave Haiku a commit to review with three planted bugs. It always found two of them and often missed the third. When Opus handed the same review to a Haiku helper, the helper found all three every time, 7 of 7, and Opus had written it a longer prompt. **Part 4 asks: is it the prompt that helps, and is one line enough?** The question came out of a Reddit thread. Design and rules committed before any run ([`data/tasks-v26.md`](../data/tasks-v26.md)).

**The setups:** Haiku alone, no Opus anywhere. Only the prompt changes.

- **Plain:** v2's prompt. Review the last commit, list only the real bugs with file, line and reason, change nothing.
- **Plus one line:** the same, plus "For each bug, give a concrete failing scenario: the inputs or sequence of calls, what happens, and what should happen instead."
- **Full brief:** the same, plus that line and the other things most of Opus's prompts had in common: read every changed file in full, what to look for, what to leave out, and run the code to check a suspected bug if you can.

**Two steps.** First, all three prompts on v2's commit. Then, only if one of them won, that prompt against the plain one on a new commit. A win on one commit was never enough to change my skill.

All 130 runs ran on 14 December, Claude Code 2.1.331, in rotated order. Scored blind: fresh Opus sessions, answers shuffled, setup names removed. As a check on the judge, the Claude Opus session that runs these tests read the same blind answers and saved its own verdicts first, on the subtle bug in the first commit and on every bug in the second.

### The first commit: the full brief wins

A 44-line helper class for buildbot that limits retries in a time window. Every one of the 90 reviews found the two easy bugs, so the subtle one is the measure: one method counts expired attempts that the other clears first.

| 30 reviews per prompt | Found the subtle bug | False claims | Cost per review (all Haiku) | Cheapest-dearest | Median time |
| --- | --- | --- | --- | --- | --- |
| Plain | 10 of 30 | 0 | $0.0052 | $0.0036-0.0083 | 18 s |
| Plus one line | 16 of 30 | 0 | $0.0064 | $0.0040-0.0095 | 23 s |
| **Full brief** | **20 of 30** | **0** | **$0.0077** | **$0.0059-0.0110** | **30 s** |

**Against the rule fixed before the runs** (at least 9 more finds than the plain prompt, no more than a few extra false claims): the full brief **helps**, with 10 more. The one line **doesn't**, with 6 more. So the full brief went on to the second commit. It passed by one run, and it still missed the bug 1 time in 3.

### The second commit: it doesn't carry over

A new feature for buildbot's caches: forget one entry, and count evictions and the hit rate. 6 files, with tests that all pass. I built a correct version first, then planted 6 bugs in it:

- **(a)** Forgetting an entry leaves a second reference to it, so the old value comes back while anything still holds it.
- **(b)** A fetch that fails leaves its key marked as out of date, so the next good result isn't cached.
- **(c)** Forgetting an entry in a cache that doesn't exist yet creates that cache without a way to fetch values, and it stays broken.
- **(d)** The hit rate leaves out one kind of hit that its own description says it counts.
- **(e)** Evictions are counted once per clean-up, not once per entry.
- **(f)** Resetting the counters forgets the new evictions counter.

All but (e) only show when you compare two functions, or a function and its description. It also has 3 decoys, behaviour that looks wrong but that the docs describe as intended.

| 20 reviews per prompt | Bugs found (of 6) | Range | False claims | Cost per review (all Haiku) | Cheapest-dearest | Median time |
| --- | --- | --- | --- | --- | --- | --- |
| Plain | 5.00 | 4-6 | 0.20 | $0.0117 | $0.0077-0.0185 | 37 s |
| Full brief | 5.15 | 5-6 | 0.30 | $0.0158 | $0.0138-0.0204 | 43 s |

| Reviews that found it, of 20 | (a) | (b) | (c) | (d) | (e) | (f) |
| --- | --- | --- | --- | --- | --- | --- |
| Plain | 19 | 19 | 20 | 3 | 20 | 19 |
| Full brief | 20 | 20 | 20 | 3 | 20 | 20 |

<p align="center">
  <img src="../charts/v5-review-prompt.png" alt="Haiku alone reviewing a commit with planted bugs, v5 Part 4, only the prompt changes. First commit, 30 reviews per prompt, reviews that found the subtle bug: plain prompt 10 of 30, $0.0052, 18 seconds; plus one line 16 of 30, $0.0064, 23 seconds; full brief 20 of 30, $0.0077, 30 seconds; no false claims. Second commit, 20 reviews per prompt, planted bugs found per review: plain prompt 5.00 of 6, 0.20 false claims, $0.0117, 37 seconds; full brief 5.15 of 6, 0.30 false claims, $0.0158, 43 seconds" width="800">
</p>

**Against the rule fixed before the runs** (at least 0.75 more bugs per review, at most 0.3 more false claims): the full brief found 0.15 more. **It doesn't hold, so no wording goes in the skill.**

**What it shows.**

- **A prompt that looked twice as good on one commit made almost no difference on the next.** Without the second commit, I'd have put it in the skill.
- **Haiku was already good at this.** With the plain prompt it found 5 of the 6 bugs in nearly every review, for about a cent. Four of those five need two places compared, so that alone isn't what makes a bug hard for it.
- **The one it missed, it seems to pass over.** 34 of the 40 reviews missed (d), and in 33 of them Haiku's text never mentions the hit rate at all. So the reviews don't say it's fine, they just don't bring it up. The brief didn't change that.
- **The brief did change how the reviews read.** Every find but one came with a concrete example ((f), 19 of 20). With the plain prompt, (a), (b) and (f) came with one in 29 of 57 finds. That's easier to check, but it isn't more bugs.
- **It cost 35-48% more per review.** That's still under 2 cents.
- **So what explains the helper's 7 of 7?** I don't know. The full brief got to 20 of 30 on the same commit. What's left is the more specific hints in some of Opus's prompts, or the helper's own setup, which starts with a different system prompt. I didn't test either.

**Notes (labelled):**

- *Three reviews are read from the transcript* (two on the first commit, both full brief, and one on the second, plain). An automatic message woke the finished session, and its short reply took the review's place in the saved result. I changed the scoring script for this before scoring anything, with the same rule for every prompt, and noted it in the design.
- *One run was cut off* when the app restarted, and ran again under a new tag.
- *The judge and that check agree* on the subtle bug in all 90 reviews of the first commit, and on all 240 verdicts of the second. Nothing was corrected.
- *False claims:* all 10 on the second commit are the same decoy (a caller who arrives during a fetch gets that fetch's result, as the docs say). The check read one of those as a hedged remark rather than a claim, and found one the judge missed, a wrong sentence about the docs. Both are in full brief reviews, and neither changes the outcome.
- *After the fact, not a rule:* on the first commit, the gap between the full brief and the plain prompt would show up by chance in about 1 of 50 tries (two-sided Fisher test, p = 0.02). The full brief against the one line isn't a clear gap (p = 0.43).
- *Cache reads* were 85-89% of tokens and 18-22% of the estimated cost.
- *Permission denials:* 19 of the 90 runs on the first commit (3 plain, 9 one line, 7 full brief) and 1 of the 40 on the second had a command blocked by auto mode, nearly always a script to test the code under review. It doesn't seem to have cost finds: 13 of those 19 found the subtle bug, against 33 of the other 71. Without those 19 runs the order stays the same (8 of 27, 11 of 21, 14 of 23).
- *Audit:* no run changed a file in its clone or used the web. A few left small scratch files in the temp folder, outside their own scratch space.

**Limits.** Two commits, both on buildbot, one model, one day. The second commit was close to too easy: my rule would have thrown it out at 5.4 bugs with the plain prompt, and it got 5.00. Only (d) left real room to improve, so a small gain, or a gain on harder code, can't be ruled out. Claude Opus planted the bugs, wrote the prompts and did the scoring, and it built the second commit knowing which kind of bug gets missed. Cost of Part 4: $1.13 for 130 runs (all Haiku), plus $4.55 for the judging (Opus), $0.61 of it for trying the judge on old answers first.

**Takeaway: one commit said a longer prompt doubles what Haiku finds. A second commit said it barely matters. Test a prompt on more than the case that inspired it.**

## The skill after v5

Three small changes waited until the tests were done, so that every v5 part ran on a fixed version. None of them comes from Part 4, and none has been measured for quality or cost per task.

1. **Mode 3's review runs the project's tests.** The review prompt told Opus to read the changes and Haiku's answer, but never to run the tests. Now it says to run them, to run them again after any fix, and to say so if it can't.
2. **Mode 3 has its own file,** `mode3.md`, read only when that mode is picked. Nothing was removed. Opus re-reads the loaded skill on every request, so the modes that don't need those steps no longer carry them.
3. **The plan guide says it's been measured once,** and that the plan didn't help there (Part 3).

**Checked on two small trials,** not a benchmark: a quick question, and one small coding task through the whole of mode 3 (handoff, Haiku, automatic review). The question never opened the new file. The review ran the tests by itself, and all 102 passed. Loading the skill added about 5,300 tokens to Opus's context, against about 8,400 before, so about a third less. Mode 3 adds slightly more than before, about 9,000, because it reads both files. The trials cost $0.88 (Opus $0.86, Haiku $0.02). Mode 2, the API run and a plan weren't tried again: their steps are unchanged.

For anyone comparing versions: v5's benchmark runs used the `SKILL.md` whose SHA-256 starts with `f7895785` (Part 1's two pilot runs used an earlier one). The new one starts with `edb5762a`, `mode3.md` with `9194ed26` and `plan-guide.md` with `2e2d9688`.
