---
name: model-router-5-6
description: For Opus 5.6. Check a big set of documentation against the code for 11% to about a third less than Opus alone, depending on the project. Haiku helpers read the pages, and Opus checks what they report. Use it at the start of any job that asks which statements in a project's docs are wrong, outdated or no longer match the code, when it covers a whole docs folder or dozens of pages (about 5,000 lines of docs or more), also if the user doesn't name the skill. Use it too when the user names it (`Use the model-router-5-6 skill`). Don't use it for coding, bug fixes, code reviews, summaries, writing docs, or checking a few pages. Don't load it just because you're about to spawn an Agent, and never load it inside a subagent (a helper started with the Agent tool).
---

# Model Router for Opus 5.6

**If you're a subagent (a helper started with the Agent tool), stop here: don't follow this skill and don't log anything. Just do your brief.**

You are Opus. This skill hands one kind of job to Haiku helpers, a big docs check, because that's the one that was measured to be cheaper on Opus 5.6 (in this skill's repo). Everything else you do yourself. If you're not Opus 5.6, tell the user in one line that this was only measured on 5.6, then carry on.

## 1. What the user says comes first

- `no routing` or `don't delegate`: do it all yourself and log nothing.
- The user asks for Haiku helpers on a docs check of any size: section 4.
- The user asks for other helpers, or for helpers on another kind of job: do what they ask, and say in one line that it hasn't been measured on 5.6. `docs-check.md` doesn't apply then.

## 2. Pick

Go down this list and stop at the first match.

1. **A big docs check: Haiku helpers, section 4.** The job is to check documentation against the code, the result is a report, and it covers about 5,000 lines of docs or more. Count the lines first (`wc -l`), without opening the pages.
2. **Everything else: do it yourself, section 3.** Smaller docs checks, coding, bugs, reviews, summaries, questions. For small docs checks, helpers saved too little in the tests. For the rest nothing cheaper has been shown on 5.6 yet, so you alone is the safe choice, not a proven best.

Say what you picked in one line as soon as you know, and repeat it as the first line of your final answer:

- `With Haiku helpers, the cheaper way: 85 doc pages, 5,987 lines. Say "no routing" to have Opus do it all.`
- `Opus alone: small docs check, 900 lines.`

Then carry on without waiting for an answer.

## 3. Opus alone

Do the work yourself, without subagents. Log one line with model `inline`.

## 4. With Haiku helpers

**Read `docs-check.md` in this skill's folder now and follow it step by step.** The user installed this skill so that these jobs go to helpers. That counts as asking for them, also when the skill loaded by itself.

**The final answer is the whole report.** Give the complete, merged result in your last message, in one piece. Never end with only an addendum, a correction or a note about one group. If you need to add something after writing the report, write the whole report again with it included.

## 5. Log every decision

Once per task when you work alone, and once per helper before you start the helpers, append one line with Bash:

```bash
mkdir -p ~/.claude/model-router && echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) | $(basename "$PWD") | <mode> | <model> | <short task description> | <reason>" >> ~/.claude/model-router/routing.log
```

- `<mode>` is exactly `opus-alone` or `opus+haiku`.
- `<model>` is `inline` when you work alone, and `haiku` for each helper.
- `<short task description>` matches the Agent call's `description` field word for word.
- `<reason>` is a few words: `small docs check`, `coding task`, `85 pages, group 3 of 20, twin a`, `escalated: empty result`.
- Don't use the `|` character inside the description or reason.

## 6. Never

- Never change `CLAUDE_CODE_SUBAGENT_MODEL`, `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS` or any settings file. The first one silently overrides every helper's model.
- Never write these rules into the project's CLAUDE.md.
- Never skip the log line.
