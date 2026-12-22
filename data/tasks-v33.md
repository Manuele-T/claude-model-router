# The 5.6 re-run: can Opus 5.6 be made to read less?

Written 2026-12-22, before any of its runs and before round 1's docs answers were scored. It goes with `data/tasks-v31.md`: same offline box, models, Claude Code version, tasks and prompts.

**Why.** In round 1, the 8 docs checks cost 2.1 times their 5.5 averages. Most of it was Opus pulling in far more text. With 16 Haiku helpers on buildbot, the lead read about as much as Opus working alone (1.99 against 1.97 million characters), where 5.5's lead read about 0.1 million. So the helpers no longer saved anything.

**Question:** can one change bring the cost back down without losing real errors?

## Two versions, tested apart

- **`q`, reading instruction:** the text in `scripts/offline-tweak/lean.txt`, added to the lead's system prompt. It says to search first, print small ranges, and check each helper finding at the lines it names instead of reading the pages again. Effort stays medium.
- **`w`, low effort:** Opus at low effort, with no added text.

Nothing else changes. The prompts, the skill and the saved Haiku reports are the same as in round 1. Haiku helpers don't get the instruction. **In the low-effort version the helpers may run at low effort too,** because they can take it from the lead. I check that in the transcripts, and if it happened I say the change isn't only Opus.

## Runs

| Task | Setups |
| --- | --- |
| 43, docs check on buildbot | Opus alone (F), 16 Haiku helpers (C16), merge of saved reports (MK16) |
| 33, docs check on beets | 1 Haiku helper (C1), 16 (C16), merge of saved reports (MK16) |

6 pairs, 2 versions, **one run each first: 12 runs** (`q1`, `w1`). They'd cost about $77 at round 1's usage, less if the changes work. Then rounds 2 and 3 only for a version that passes below.

Not included: Sonnet, and 16 Opus helpers (the instruction wouldn't reach the helpers). Coding isn't either, because Anthropic doesn't recommend its own similar text for coding.

## Scoring

Blind, by Opus 5.5, with round 1's criteria and one old 5.5 answer mixed into each batch.

**A version passes if, summed over the 6 pairs and compared with round 1's runs:**

1. it costs at least 25% less,
2. it finds at least 90% as many real errors,
3. it makes at most 1 more false claim per run on average.

**Is it like 5.5 again?** Reported next to that: the lead's text read, its cost and its real errors against the 5.5 averages. I call the reading "like 5.5" if the lead reads less than twice as much as 5.5 did.

- **Both pass:** rounds 2 and 3 for both. Trying them together comes after that, as its own test.
- **One passes:** rounds 2 and 3 for that one.
- **None passes:** I report what was lost and stop there.

One run per pair can only show a big effect. No change goes into the skill before all 3 rounds.

**Compaction.** Round 1's docs checks were compacted once in 7 of 8 runs, and no earlier run was. My settings give Opus 5.5 a 500k-token limit and leave 5.6 on the default. That stays as it is here. Reading less should also mean less compaction, so a better score could come from either.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run:

```
97531b8ed4ef5f09b77da530b148ab68f0c5b665071a10ecbcffc55a9250eb2d
```

## Changes after this was written

None.
