"""Copy the skills into an agent's skills folder: python install.py <tool> [--project DIR]"""
import argparse
import shutil
from pathlib import Path

SKILLS = Path(__file__).parent / "plugins" / "token-efficient-skills" / "skills"

# (user-level dir, project-level dir) per tool
TARGETS = {
    "claude": ("~/.claude/skills", ".claude/skills"),
    "cursor": ("~/.cursor/skills", ".cursor/skills"),
    "codex": ("~/.codex/skills", ".agents/skills"),
    "antigravity": ("~/.gemini/antigravity/skills", ".agent/skills"),
    "copilot": ("~/.copilot/skills", ".github/skills"),
}

parser = argparse.ArgumentParser()
parser.add_argument("tool", choices=[*TARGETS, "all"])
parser.add_argument("--project", type=Path, help="install into this project instead of the user folder")
args = parser.parse_args()

for tool in TARGETS if args.tool == "all" else [args.tool]:
    user_dir, project_dir = TARGETS[tool]
    dest = args.project / project_dir if args.project else Path(user_dir).expanduser()
    for skill in SKILLS.iterdir():
        shutil.copytree(skill, dest / skill.name, dirs_exist_ok=True)
    print(f"{tool}: {dest}")
