# v5.0 results and discussion (Part 1)

[Back to the README](../README.md) · [v1.0 results](v1-results.md) · [v2.0 results](v2-results.md) · [v3.0 results](v3-results.md) · [v4.0 results](v4-results.md)

## Part 1: the split sweep on a second codebase

In v3, I split buildbot's 85-page docs check across exactly 1, 4, 8 or 16 Haiku helpers. 16 helpers found 4.3 times what 1 helper found, for about the same money, and were the best value. That was one task on one codebase, and the skill's "about 400 lines per helper" rule leans on it. A GitHub review asked for the same sweep on a second codebase. **Part 1 asks: does the same shape show up on a different docs check, in a different codebase?** Design and rules committed before any run ([`data/tasks-v23.md`](../data/tasks-v23.md)).

**The task:** task 33 from v1. Check every page in beets' plugin docs against the code. 80 pages, 8,331 lines, only real errors, nothing planted.

**The setups:** an Opus lead with my skill and exactly 1, 4, 8 or 16 Haiku helpers. Each helper gets a fixed group of pages, the same groups in every run ([`data/splits-v23.txt`](../data/splits-v23.txt)), cut the same way as v3's. That's about 8,300, 2,100, 1,000 and 500 doc lines per helper. The skill's own rule (lines ÷ 400, at most 16) would pick 16 here.

4 rounds, 16 runs, order rotated each round, Claude Code 2.1.331. Every counted run used exactly the helpers asked for, all on Haiku, and ended with the whole report. Scored blind as in v4 Part 5: fresh Opus sessions, one batch per round holding the 4 answers, setup words and anything that gave the helper count away stripped, answers shuffled, each claim checked against the code. The list of known errors was v4 Part 5's final list (101 errors, 48 of them borderline). The judges added 7 new ones, so the final list has 108. 488 claims were judged.

| Mean per run (4 runs) | Real errors (worst-best) | Excluding borderline | False claims | Cost (cheapest-dearest) | Real errors per $ | Wall time |
| --- | --- | --- | --- | --- | --- | --- |
| 1 Haiku helper | 16.2 (9-23) | 10.2 | 0.0 | $1.29 (Opus $0.57, Haiku $0.72), $1.14-1.62 | 12.6 | 6.5 min |
| 4 Haiku helpers | 22.2 (16-27) | 14.2 | 1.2 | $1.54 (Opus $0.83, Haiku $0.71), $1.29-2.00 | 14.4 | 4.2 min |
| 8 Haiku helpers | 33.8 (29-40) | 21.8 | 1.0 | $1.49 (Opus $1.05, Haiku $0.44), $1.41-1.59 | 22.6 | 3.7 min |
| **16 Haiku helpers** | **43.2 (39-45)** | **29.2** | **4.0** | **$1.69 (Opus $1.34, Haiku $0.34), $1.54-1.85** | **25.6** | **3.9 min** |

<p align="center">
  <img src="../charts/v5-split-beets.png" alt="80-page plugin docs check on beets, v5 Part 1, mean per run over 4 runs, an Opus lead with a fixed split. 1 Haiku helper: 16 real errors, range 9-23, 0 false claims, $1.29 (Opus $0.57 + Haiku $0.72), about 7 minutes. 4 Haiku helpers: 22, range 16-27, 1.2 false claims, $1.54 (Opus $0.83 + Haiku $0.71), about 4 minutes. 8 Haiku helpers: 34, range 29-40, 1.0 false claims, $1.49 (Opus $1.05 + Haiku $0.44), about 4 minutes. 16 Haiku helpers: 43, range 39-45, 4.0 false claims, $1.69 (Opus $1.34 + Haiku $0.34), about 4 minutes" width="800">
</p>

**Against the rules fixed before the runs:**

1. **More helpers find more: holds.** 16 helpers found 2.66 times what 1 helper found. The rule asked for at least 1.5 times.
2. **16 is the best value: holds.** 25.6 real errors per dollar against 22.6 for 8 helpers, 12% behind and outside the rule's 10% tie band.

So **the sweep repeats on a second codebase.** Nothing in the skill changes: it already picks 16 helpers for a job this size.

**What it shows.**

- **Finds rose steadily with the helper count.** On buildbot, 4 helpers beat 8. Here each step up found more, and the worst 16-helper run (39) beat the best 1-helper run (23).
- **The cost barely moved.** The lead's Opus cost rose with more helpers ($0.57 to $1.34), and the Haiku cost fell ($0.72 to $0.34). The whole run went from $1.29 to $1.69.
- **Why the Haiku cost fell:** past 100k tokens per request Haiku costs 5 times more. With 1 helper, 96% of the Haiku cost was past that step; with 4 helpers 82%, with 8 52%, with 16 only 6%. Small pieces keep each helper's context short.
- **The gap is smaller than on buildbot:** 2.7 times, against 4.3. One helper found nearly as much as on buildbot (16 against 20 real errors), while 16 helpers found 43 of the 108 known errors, against 86 of 160 there. Beets' docs have fewer errors per page, and half of those on the list are borderline.
- **False claims rose with 16 helpers,** as on buildbot: 4.0 per run, against 0 to 1.2 for the others (buildbot: 10.0 against 0.2 to 3.2). The single helper reported so little that it made no false claims at all.
- **Faster too:** 16 helpers took about 4 minutes, 1 helper about 6.5.

**Where the lead's money goes** (Opus, mean per run, from the transcripts). Before the first helper started: $0.20 (1 helper) to $0.38 (16). While helpers ran: $0 (1 helper, the lead just waits) to $0.66 (16, since reports come back one at a time and the lead checks them as they land). After the last one finished: $0.37, $0.18, $0.20 and $0.30. Cache reads were 84-98% of tokens and 21-63% of the estimated cost; the share of cost falls as the helper count rises (1 helper 44-63%, 16 helpers 21-32%).

**What a single helper did.** In the 1-helper runs the helper skimmed. It wrote scripts to pull defaults and options out of the code instead of reading each page against it, and in one run it skipped about 25 pages. That lead noticed and redid those pages itself. Three of the four leads noted that 8,331 lines was too much for one helper.

**Next to earlier runs (no rule):**

- **v4 Part 5's live 16-helper runs** (same prompt, two days earlier, possibly an older skill): 46 real errors and 5.0 false claims per run for $1.84, scored then on a slightly smaller list. That's close to this part's 43, 4.0 and $1.69.
- **v1's Opus alone on this task** found 41 and 33 of the 61 errors known then. Different list, Claude Code version and skill, so it's context only, but it lands about where 16 Haiku helpers do here, at a much higher cost.

**Notes (labelled):**

- *Pilot on the old skill.* The first two runs, with 1 and 4 helpers, showed a bug: a Haiku helper loaded my skill. The skill's narrower trigger (from the GitHub review fixes) fired inside helpers too. I stopped, fixed the skill (it now tells a helper to ignore it), and restarted with new tags before any scoring. Those two runs ($0.95 and $1.12) aren't scored. No helper loaded the skill in any of the 16 counted runs.
- *All 4 rounds ran on one day* (10 December), against the design's 2 rounds a day. I decided that after reading the run reports, before any scoring. Every round still ran all four setups, rotated, so they're compared under the same conditions, but the results speak for that day's Claude Code.
- *One run hit the usage limit* (16 helpers, round 4, $0.72, no answer). It was set aside and re-run under the next tag, as the design says.
- *One "new" error was an old wrong one.* A judge listed "album imports set only the album's added date" as new. It's the claim v4 Part 5 showed wrong (saving the album copies the date to its items). I checked it in the code. It counts as false, and later batches got a short list of claims already shown wrong.
- *One false verdict was reversed.* A judge marked "mbsync looks albums up by the album's data source first" false, and a later judge listed the same doc line as a new (borderline) error. The code agrees with the later one, so I count it as real. It moves the 4-helper mean from 22.0 to 22.2 and changes no rule.
- *Spot checks:* I checked all 7 new finds and the false verdicts in the code. The new finds hold, and 6 of them are borderline. The false verdicts are mostly "missing detail" claims (an option list that leaves an option out), which the scoring counts as false in every setup, plus the two known wrong claims.

**Limits.** 4 runs per setup, all on one day. The judge is Claude Opus, and so is the lead. A non-Opus judge was considered for v5 and set aside. The known list comes from v1's runs and v4 Part 5's 16-helper runs, so it may lean toward what 16 helpers find, although new finds from any setup were judged and added. Still docs checks, the friendly case for splitting, since pages barely overlap. Command audit: every run stayed in its clone, apart from read-only searches for installed Python packages, one read of a file in another beets clone, one helper running beets with a throwaway config in its own scratch folder, and a few temporary files, which I removed. Cost of Part 1: $24.07 for 16 runs (Opus $15.20, Haiku $8.87), $26.86 with the pilot and the limit run, plus $5.10 for 4 judge batches.

**Takeaway: on a second codebase, splitting a big review into small pieces helped again. 16 Haiku helpers found 2.7 times what 1 found, for 31% more money, and were the best value. The gain was smaller than on buildbot, but the shape held.**
