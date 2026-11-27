---
name: token-efficient-refactor
description: Refactor existing code so it is cheaper for AI agents to search, read, and edit, and easier for humans to read, without changing behavior, in any programming language. Use this skill whenever the user asks to refactor, clean up, simplify, shrink, split large files, remove dead code or noise comments, reduce token or context usage of a codebase, or make a repo more AI- or LLM-friendly, even if they don't mention tokens explicitly.
---

# Token-efficient refactoring

The goal is to reduce how many tokens an agent has to spend to **find, understand, and safely change** code, while keeping behavior exactly the same. The target state is described in the sibling skill `token-efficient-code`. Its file is `../token-efficient-code/SKILL.md`, and per-language idioms are in `../token-efficient-code/references/language-idioms.md`. Read the idioms section only for the language you are refactoring.

Refactoring that breaks behavior is the most expensive outcome of all, so safety comes before savings.

## Before anything else: check the model

Behavior-preserving refactoring across files needs a top-tier model. Weaker models miss references and break behavior, which costs more than the refactor saves. Do this check before running any command or reading any file.

1. Identify the model you are running on from your system prompt or environment. Don't guess.
2. **Continue without asking** if it is at least as capable as one of these baselines:
   - Claude Opus 5.5, or any newer or higher-tier Claude model;
   - OpenAI's current flagship model, or any newer one.
3. **Otherwise stop and ask the user.** This covers smaller or faster tiers (such as Sonnet, Haiku, or "mini" and "nano" variants), older generations, and the case where you cannot tell which model you are. Say which model you are, or that you can't tell, and ask the user to switch to a stronger model (for example with `/model`) and rerun, or to confirm that you should continue anyway.
4. If the user confirms, continue and don't ask again in this session. Prefer the low-risk steps (deleting noise, quieting tooling, the repo map) and list the riskier ones under "Skipped".

## Workflow

### 1. Establish a safety net
- Find and run the project's existing build and tests first, and record the baseline result.
- Start from a clean working tree so every step can be reverted. If there are uncommitted changes, ask the user how to handle them before editing.
- If the code you are about to touch has no tests, write a few characterization tests that pin current behavior, or tell the user the risk and limit yourself to mechanical, tool-driven changes.
- Don't refactor code that is already failing until the user confirms.

### 2. Find hotspots
- Run the bundled scanner, which needs only Python with no packages (`python3` or `py` if `python` is missing):
  `python <this-skill-dir>/scripts/hotspots.py <repo-or-folder> --top 10`
  It reports large files, deep nesting, possible commented-out code, comment-heavy files, long lines, and duplicated blocks, with `path:line` locations and an estimated token total. In a git repo it scans exactly the files git does not ignore; elsewhere it skips common build folders such as `bin`, `obj`, and `dist`.
- **Treat scanner output as leads, not facts.** Read the reported lines before changing them. "Possible commented-out code" can be a prose comment, and a comment-heavy file can be full of comments worth keeping.
- If Python isn't available, use file sizes and search tools to find the same signals.
- Also look for things the scanner cannot see:
  - unused code, using compiler warnings, linters, or "find references";
  - generated or vendored files mixed into source, and large inline data;
  - "magic" wiring that can't be found by search;
  - names that many files or symbols share, such as `index.*`, `utils.*`, or `Handle`, which make search return everything;
  - build, test, or lint commands that print pages of output on success;
  - a missing or outdated repo map in the agent instruction file (`AGENTS.md`, `CLAUDE.md`, or `.github/copilot-instructions.md`).
- Read only the hotspot files. Don't read the whole repository.

### 3. Plan and prioritize
Rank the changes by **token savings × how often the code is touched ÷ risk**. A good default order:

1. **Delete noise**: commented-out code, comments that restate the code, banners, and change-log comments. Keep every comment that explains *why*. Doc comments that only repeat the signature are noise too, with two exceptions: public APIs of published packages, and projects where the build requires docs (for example C# `GenerateDocumentationFile` with CS1591 treated as an error). In the second case, leave the comments and report the setting to the user. Report stale TODOs and comments that contradict the code to the user instead of deleting them, because they may be the only record of a known problem or of the intended behavior.
2. **Delete dead code, after proving it is dead.** Search the whole repo for the name, including strings, config, templates, and tests. Leave it and list it under "Skipped" when it is public API, or when the project uses reflection, dependency injection by convention, serialization, or name-based dispatch that could reach it.
3. **Exclude noise**: move generated code, fixtures, and large data out of source folders, or add them to ignore files.
4. **Quiet the tooling**: make build, test, and lint commands print failures and a one-line summary by default, with verbose output behind a flag.
5. **Split large files** by concept, one concept per file, named after the concept. Don't split a cohesive file only to get under a line count.
6. **Flatten nesting** with guard clauses and early returns. Extract long functions into well-named smaller ones.
7. **Remove duplication** that is real and repeated, not merely similar.
8. **Clarify names** where they are cryptic, inconsistent, or shared by many unrelated files or symbols.
9. **Apply language idioms** that shrink boilerplate. Only the purely syntactic ones are safe by default. Idioms marked "changes behavior" in the idioms file, such as class-to-record conversions, need tests covering the affected type or the user's agreement.
10. **Make wiring explicit** where reflection or convention hides it, but only if it's low-risk.
11. **Add or update the repo map**: a few lines saying where things live, the quiet build and test commands, and which folders are generated. Propose it to the user if no agent instruction file exists yet.

### 4. Show the plan and ask how to proceed
Before editing anything, show the user the plan: the rules from the list above that apply to this code, in order, each with the files affected, estimated impact, and risk. Then ask which mode they want, unless they already said:

- **Rule by rule (default, recommended).** Apply one rule, verify it, give a short summary of what changed, and stop for the user's review. Start the next rule only when they say so. They can skip a rule, adjust it, or end the refactor at any stop.
- **All in one go.** Apply every planned rule without stopping between them, then report once at the end.

If the user doesn't choose, use rule by rule. The mode only changes where you stop: in both modes each rule is applied, verified, and checkpointed separately, so any single rule can be reviewed or reverted on its own.

### 5. Refactor in small, verified steps
- Make one kind of change at a time and keep each step behavior-preserving.
- **Prefer tools over hand edits**: IDE or LSP rename and move, formatters, `--fix` linters, and codemods. They are safer and don't spend tokens rewriting files.
- Edit only the lines that need to change. Don't regenerate whole files.
- Keep public APIs stable unless the user agrees to change them. If you move code, update every reference.
- Run the build and the relevant tests after each step. If something fails, fix it or revert that step before continuing.
- Checkpoint each verified step so a later failure can be undone without losing earlier work: commit it if the user has asked you to commit, otherwise stage it or tell the user it is a good point to commit.
- Follow the project's existing conventions even where they differ from these guidelines. Consistency matters more than any single rule.

### 6. Report
In rule-by-rule mode, give a two- or three-line summary at each stop (what changed, verification result, what the next rule is). Finish with the full summary below in both modes. For size, rerun the scanner on the touched folders and compare its first line before and after.

```
Refactor summary
- Changes: <grouped list, e.g. "Removed 14 dead methods", "Split OrderService.cs (900 lines) into 4 files">
- Size: <files / lines / ~tokens before -> after for touched areas>
- Findability: <e.g. "largest file 900 -> 240 lines", "3 duplicate names made unique", "test output 400 -> 6 lines on success">
- Verification: <build/test commands run and results>
- Skipped / risky items: <what you did not do and why, including possibly dead code left in place, stale TODOs, and comments that contradict the code>
```

A lower token count is not the goal by itself. Splitting a file can add a few lines of imports and still be a win, because an agent then reads one small file instead of one large one.

## What not to do
- Don't shorten names into abbreviations to "save tokens". It usually costs more tokens and hurts clarity.
- Don't strip comments that explain *why*: business rules, workarounds, and constraints.
- Don't delete code only because a search or the scanner suggests it is unused.
- Don't remove license headers. Whether they are required is a legal decision for the user.
- Don't introduce abstractions for code that has a single use.
- Don't mix refactoring with feature changes or bug fixes. If you find a bug, report it separately.
- Don't reformat untouched files. It creates noisy diffs and wastes review effort.
