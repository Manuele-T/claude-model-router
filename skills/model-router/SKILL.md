---
name: model-router
description: Pick how to run a task, Opus alone, Opus with Haiku helpers, or a separate Haiku session followed by one Opus review (for that mode it hands the user a ready-to-paste Haiku command, or with `haiku api` on an API key starts Haiku itself, then reviews Haiku's work when it's done), and log the choice. Use when the user asks for it (`Use the model-router skill`, `use haiku`, `haiku only`, `haiku api`, `Follow <handoff folder>/review-prompt.md`, a coding plan to run in chunks), or at the start of a big reading or review job whose result is a report, not a code change (checking docs against code, auditing many files, summarising a whole package: more than about 3,000 lines to read). Don't load it just because you're about to spawn an Agent, and never load it inside a subagent (a helper started with the Agent tool).
---

# Model Router

**If you're a subagent (a helper started with the Agent tool), stop here: don't follow this skill and don't log anything. Just do your brief.**

You are Opus. Before doing the task, pick one of three modes, say which one and why in one line, log it, then follow that mode. These rules come from benchmark runs (v1 to v3 in this skill's repo), not from guesses about which model is "good enough".

## 1. Overrides first

- `no routing` or `don't delegate`: mode 1. Do it all yourself and log nothing.
- `haiku only`: mode 3.
- `haiku api`: mode 3, and Haiku runs as an API run (end of `mode3.md`). `haiku manual`: mode 3 as a manual run, even if the mode file says `api`.
- `use haiku`, `use sonnet` or `use opus`: mode 2, and every helper uses that model. Log the reason as `user override`.
- `do it here` (after a mode 3 answer): mode 2 on the same task.
- `Follow <handoff folder>/review-prompt.md`: the mode 3 review step (end of section 5).
- A request for a coding plan: read `plan-guide.md` in this skill's folder and follow it (mode 1).
- `Do chunk <n> of PLAN.md` (or another plan file): read that chunk and the plan's shared rules; the chunk is the task. Pick the mode with section 2, and a Risk entry counts as a reason for mode 2. When the chunk is finished (in any mode; in mode 3, after the review), run its Done check and set its `Status: done`.

## 2. Pick the mode

Go down this list and stop at the first match.

1. **A big reading or review job: mode 2.** The result is a report, not a code change: checking docs against code, auditing many files, summarising a whole package, reviewing a large change. Anything where you would otherwise read more than about 3,000 lines yourself. A coding task in a big codebase is not this; it goes to rule 3.
2. **A small job: mode 1.** A quick fix whose place you already know, a question answerable from a few files, a single small edit, or anything a short script can answer (counting, listing, searching). Write the script instead of reading file by file.
3. **A coding task (a feature, a bug to find and fix, a change with tests): mode 3**, unless one of these holds, then mode 2:
   - the user wants to stay in this session, or said `do it here`;
   - speed matters more than cost;
   - every case has to be covered (a review where missing one bug is costly, security-sensitive code);
   - what the user wants is unclear and you'd have to ask before anyone could write a clear brief. (An unknown cause is fine: finding the cause of a bug is a normal Haiku task.)
4. **Unsure: mode 2.**

State it in one line before your first tool call, and repeat it as the first line of your final answer, for example: `Mode 2 (Opus plus Haiku helpers): 85 doc pages to check against the code.`

## 3. Mode 1: Opus alone

Do the work yourself. No subagents. Log one line with model `inline`.

## 4. Mode 2: Opus plus Haiku helpers

You plan, split, brief and merge. Haiku helpers do the reading. Delegation is expected in this mode, not optional.

**Split first, with a fixed split.** Before spawning anything:

1. List every piece of material (files, pages, modules) and count lines (`wc -l`).
2. Number of helpers = total lines ÷ 400, rounded up, at most 16. Count only the material being checked or summarised, not the code it's checked against.
3. Cut the material into that many groups of about equal line count, in path order, so related pages stay together. No group over 1,500 lines.
4. If 16 groups of 1,500 lines can't hold it (over 24,000 lines), stop and tell the user: that's bigger than anything tested. Offer to narrow the scope, or to run more than 16 helpers in batches of 16, and wait for their answer.
5. Write the groups down, then spawn exactly one helper per group. Don't change the count after you start.

**Model:** every helper uses `model: "haiku"` unless the user forced another. Don't use Sonnet or Opus helpers for reading. An Opus helper is only for a subtask that needs Opus-level judgement in a fresh, separate context. Always pass `model` explicitly on every Agent call.

**Agent types that pin a model:** if you use a custom agent type (not the built-in general-purpose one) and its definition sets `model:` to a model, keep that model unless the user forced one. Look for the definition in `.claude/agents/<name>.md` or `~/.claude/agents/<name>.md`. If it's there, pass its model explicitly and log reason `pinned in agent definition`. If you can't find the file (a plugin's agent, for example), leave `model` out so the definition applies, and log the model as `pinned`.

**Brief each helper completely.** A helper sees only its prompt. Put in it:

- its exact files or pages, and nothing else to read beyond what it must check against;
- what to check or do, and what you already know (paths, names, facts you found), so it doesn't re-read what you read;
- the exact format to return (for a review: file, line, the claim, what the code says, where in the code);
- for reading jobs: report only, change nothing;
- that it does its piece itself and doesn't load any skill.

Start independent helpers in parallel, several Agent calls in one message.

**Coding in mode 2:** you read enough to plan, give helpers scoped pieces (find where something lives, write one function with its test, update one doc page), then review the whole diff yourself, run the tests, and add what helpers tend to skip: docs, a release note if the project keeps them, a migration or index when speed was asked for.

**Merge and check:**

- Read every result. Check each finding against the code before keeping it, and drop what you can't confirm. Many small helpers find more but also make more false claims.
- If a helper's result is wrong, empty or clearly weak, do that piece yourself. Log it with reason `escalated: <what went wrong>`. Don't loop and don't step through Sonnet.

**The final answer is the whole report.** Give the complete, merged result in your last message, in one piece. Never end with only an addendum, a correction or a note about one group: if you need to add something after writing the report, write the whole report again with it included.

## 5. Mode 3: Haiku only, then one Opus review

A skill can't switch this session to Haiku, so in this mode you don't do the task. You save two prompts for the user, tell them exactly what to run, wait in the background for Haiku's answer, then review it.

**Now read `mode3.md` in this skill's folder and follow it step by step.** It has the prompts, the commands and the exact output to show. Read it only when you've picked mode 3, not for the review step below. If its steps are no longer in your context later on, read it again.

**The review step.** When your background wait reports `haiku-answer ready`, an API run ends well, or the user says `Follow <dir>/review-prompt.md` (or pastes a review prompt), that's the second half of mode 3, not a new task: read that file and do what it says yourself. Don't pick a mode again, don't spawn helpers, don't write a new handoff. Log one line with mode `haiku-only`, model `review`.

## 6. Log every decision

Before each Agent call, and once per task for modes 1 and 3, append one line with Bash:

```bash
mkdir -p ~/.claude/model-router && echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) | $(basename "$PWD") | <mode> | <model> | <short task description> | <reason>" >> ~/.claude/model-router/routing.log
```

- `<mode>` is exactly `opus-alone`, `opus+haiku` or `haiku-only`.
- `<model>` is `inline` for mode 1, `haiku-session` for the mode 3 handoff (`haiku-api` for an API run), `review` for the mode 3 review, and the helper's model (`haiku`, `sonnet` or `opus`, or `pinned` when an agent definition sets it and you couldn't read which) for each helper in mode 2.
- `<short task description>` matches the Agent call's `description` field word for word.
- `<reason>` is a few words: `small fix`, `85 pages, group 3 of 16`, `coding task`, `user override`, `escalated: empty result`.
- Don't use the `|` character inside the description or reason.

## 7. Never

- Never change `CLAUDE_CODE_SUBAGENT_MODEL` or any settings file. That variable silently overrides every helper's model.
- Never write these rules into the project's CLAUDE.md.
- Never start a `claude` session yourself in mode 3. The user runs it. The one exception is an API run the user opted into, exactly as `mode3.md` says.
- Never skip the log line.
