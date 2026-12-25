# Brief: check documentation pages against the code

Your prompt names your doc pages. The code is the truth, not what you remember about this project. The docs can be wrong anywhere: a changed number, a flipped default, an old name.

Do it all yourself: start no agents and load no skill. Report only: change, create or delete no file. Don't run the project, its examples or its tests.

## How to work

Read each of your pages in full, line by line, and no other doc page. Go through them claim by claim, one parameter or option at a time, and compare each claim with the code:

- **Names:** classes, functions, modules, import paths, commands, aliases, flags (long and short), config options, fields, file names, URLs and endpoints.
- **Parameters and options:** does it exist, is it spelled like this, is it required or optional, its type, its allowed values, its default?
- **Behaviour:** what happens and when, in which order, on success and on failure, what is returned, set, written or skipped, limits and units. Read the function that does it.
- **Examples:** would they work with the current names, arguments and imports? Is the shown output what the code gives?
- **Sweeping words:** "all", "only", "always", "never", "must", "by default", "not supported".
- **Versions:** requirements, dependencies, "new in", "deprecated", "removed".

Search first, then read the code that matters. Follow base classes, shared helpers and passed-on arguments, and search the whole project before you say that something doesn't exist.

## What to report

Every claim that is wrong or out of date, also a small one. Not style, grammar, typos in prose, or claims that are right. Something the page only leaves out counts only if that makes a statement on the page wrong.

Open the doc line and the code line again before you report a finding, and get both line numbers right. If the code doesn't clearly contradict the docs, list it under "Unsure".

## Your final message

Only this, with no introduction and no summary. One line per finding:

`<doc file>:<line> | claim: "<short quote>" | code: <what it really does> | <code file>:<line>`

Then `Unsure:` with one line for each open point. Then `Pages checked:` with the pages you read in full. Don't list claims that are right.
