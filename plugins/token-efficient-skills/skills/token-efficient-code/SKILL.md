---
name: token-efficient-code
description: Write new code that is cheap for AI agents to find, read, and edit while staying readable for humans, in any programming language. Use this skill when creating new files, modules, classes, components, tests, or build and test scripts, and whenever the user mentions token usage, context size, AI-friendly or LLM-friendly code, or concise code, even if they don't explicitly ask for "token-efficient" code. Not needed for small edits inside existing code.
---

# Token-efficient, readable code

**Project conventions and the user's instructions win over every rule here.** Match what the repo already does, and apply these rules only to the choices that are still open.

An agent pays for code when it searches, when it reads, and on every later turn the code stays in context. A failed edit followed by a retry costs more than any number of extra characters. So the goal is not the shortest code. It is code an agent can **find by name, understand from a small slice, and change correctly the first time**. When brevity and readability conflict, choose readability.

Ordinary clean-code practice is assumed: short single-purpose functions, shallow nesting with guard clauses, typed signatures, small named data types instead of long parameter lists, and no dead or speculative code. The rules below are the ones that are easy to get wrong.

For idioms in a specific language, read `references/language-idioms.md` only when you need them.

## 1. Make code findable

- **One concept per file, named after the concept.** `InvoiceCalculator` lives in `invoice_calculator.*` or `InvoiceCalculator.*`. Agents locate code by name before reading it.
- **Give files and symbols names that are unique in the repo.** Twenty files called `index.*`, `utils.*`, or `types.*`, or twenty methods called `Handle`, make every search return all of them. Prefer `order_validation.*` to `helpers.*`, and `HandleRefund` to `Handle`, where the framework allows it.
- **Use one verb per concept.** Always `get`, never a mix of `get`, `fetch`, and `retrieve`. Predictable names make search work on the first try.
- **Prefer explicit wiring over magic.** Reflection, string-built identifiers, convention-only registration, and dispatch by name cannot be found with text search, so the agent has to read everything to find them.
- **Avoid pass-through layers.** Re-export or "barrel" files and wrappers that only forward calls add a hop without adding meaning.
- **Keep files readable in one go**, about 300 lines. Split by concept, not by line count: two cohesive 350-line files beat five fragments that must all be opened together.
- **Put tests where the project puts them.** With no convention yet, place them next to the code or in a mirrored folder tree.

## 2. Names: clear words, not compression

- **Use whole, common English words**, such as `userCount`, `isExpired`, and `loadOrders`. Common words are usually a single token. Abbreviations like `usrCnt` or `ldOrd` often split into *more* tokens and force the reader to guess.
- **Make names say intent and units**, such as `timeoutMs`, `priceCents`, and `retryCount`. A precise name removes the need for a comment.
- **Write identifiers, comments, and docs in English.** Non-Latin scripts typically cost 2–3× more tokens.

## 3. Comments: explain why, never what

- **Write a comment only when it adds what the code cannot say**: business rules, non-obvious constraints, workarounds with a reason or a link, and surprising performance or security decisions.
- **Don't write** comments that restate the code, doc comments that repeat the signature, banner or separator comments, commented-out code, or change-log comments.
- **Write doc comments only on APIs that other people consume**, such as published packages and shared libraries. Skip them on internal and private members, even when they are declared `public`.
- **Keep doc comments short.** One summary line, then only what the signature can't show: units, what `null` means, thrown exceptions, and side effects.
- **A stale comment is worse than none.** A reader, human or agent, may act on the comment instead of the code. Update or delete a comment whenever you change the code it describes.

## 4. Layout and data

- **Let the project's formatter decide layout**, and don't align columns with padding. Aligned `=` signs and trailing comments waste whitespace tokens and create noisy diffs.
- **Keep large data out of source files**: fixtures, inline base64, SVG blobs, big constant tables, and snapshot dumps. Store them in separate data files so agents don't load them by accident.
- **Keep fixtures minimal**: only the fields a test actually asserts on.
- **Keep generated code in clearly named folders** such as `generated/` or `dist/` so it can be excluded from agent search.

## 5. Command output

Agents read build, test, and lint output in full, and it is often larger than the code they are changing.

- **Make the default output quiet** when you add or configure a build, test, or lint command: failures plus a one-line summary. Put verbose output behind a flag.
- **In scripts you write, print the result, not the progress.** No banners, progress bars, or per-item "processing…" lines.
- **Report errors as one line that says what failed and where**, in `path:line: message` form when a location exists.
- **Keep log and error messages as fixed strings with values passed as parameters**, so a message seen in output can be found in the code with one search.

## 6. Repo map

A few lines in the agent instruction file (`AGENTS.md`, `CLAUDE.md`, or `.github/copilot-instructions.md`) save more searching than any code-level rule.

- **When you add a project or top-level area and such a file exists, update it**: where things live, the quiet build and test commands, and which folders are generated.
- **Keep it short.** It is loaded in every session, so list locations and commands, not explanations.
- **If the repo has no such file, suggest one** instead of creating it unasked.

## Self-check before finishing

1. Could an agent find each new piece with one search for its name, without unrelated hits?
2. Did you leave any comment that restates code, commented-out code, or unused symbols?
3. Is any new file much over 300 lines, or holding more than one concept?
4. Does any command or script you added print more than failures and a summary by default?
5. Does everything match the project's existing conventions?
