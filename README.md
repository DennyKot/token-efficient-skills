# token-efficient-skills

# ⚠️ THE EFFECT OF THESE SKILLS IS PRETTY SMALL. YOU COULD JUST ASK AI TO REMOVE UNNEEDED COMMENTS, CODE DUPLICATION, AND REFACTOR BIG FILES.

Plugin marketplace for GitHub Copilot CLI, Claude Code, Cursor, Codex, and Antigravity, with language-agnostic skills for code that is cheap for AI agents to read, search, and edit, and still easy for humans to read.

## Plugins

| Plugin | Skills |
|---|---|
| `token-efficient-skills` | `token-efficient-code`: rules for writing new code<br>`token-efficient-refactor`: a safe workflow for refactoring existing code, with a `hotspots.py` scanner |

## Install

The skills use the open Agent Skills format (`SKILL.md`), so the same files work in every tool.

**GitHub Copilot CLI**
```shell
copilot plugin marketplace add DennyKot/token-efficient-skills
copilot plugin install token-efficient-skills@token-efficient-skills
```

**Claude Code**
```shell
/plugin marketplace add DennyKot/token-efficient-skills
/plugin install token-efficient-skills@token-efficient-skills
```

**Cursor, Codex, Antigravity, or any tool without a plugin marketplace**: copy the skills into the tool's skills folder:
```shell
python install.py cursor|codex|antigravity|claude|copilot|all   # user-level
python install.py antigravity --project path\to\repo            # project-level
```

| Tool | User folder | Project folder |
|---|---|---|
| Claude Code | `~/.claude/skills` | `.claude/skills` |
| Cursor | `~/.cursor/skills` | `.cursor/skills` |
| Codex | `~/.codex/skills` | `.agents/skills` |
| Antigravity | `~/.gemini/antigravity/skills` | `.agent/skills` |
| Copilot | `~/.copilot/skills` | `.github/skills` |

## Layout

```
.github/plugin/marketplace.json    # Copilot CLI
.claude-plugin/marketplace.json    # Claude Code
.cursor-plugin/marketplace.json    # Cursor
.agents/plugins/marketplace.json   # Codex
install.py                         # copies skills into any tool's skills folder
plugins/token-efficient-skills/
  plugin.json                      # Copilot CLI
  .claude-plugin/plugin.json
  .cursor-plugin/plugin.json
  .codex-plugin/plugin.json
  skills/token-efficient-code/SKILL.md
  skills/token-efficient-code/references/language-idioms.md
  skills/token-efficient-refactor/SKILL.md
  skills/token-efficient-refactor/scripts/hotspots.py
```

`hotspots.py` needs only Python (no packages). In a git repo it scans the files git does not ignore; its findings are heuristics with `path:line` locations, meant as leads to check rather than facts.

The skills are language-agnostic. Language-specific idioms live in `references/language-idioms.md`, which an agent reads only for the language in use.
