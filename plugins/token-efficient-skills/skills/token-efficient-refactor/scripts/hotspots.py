#!/usr/bin/env python3
"""Language-agnostic hotspot scan: finds files that are costly for AI agents to read.

Usage: python hotspots.py [root] [--top N]
Stdlib only. Output is intentionally compact; locations are path:line.
Findings are heuristics: confirm each one in the file before acting on it.
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys
from collections import defaultdict

# Vendored or generated content: skipped even when it is committed.
NOISE_DIRS = {"node_modules", "vendor", "generated", "migrations", "__pycache__"}
# Build output: only skipped when git cannot tell us what is ignored.
BUILD_DIRS = {"bin", "obj", "dist", "build", "out", "target", "coverage", "venv"}
GENERATED_SUFFIXES = (".min.js", ".min.css", ".g.cs", ".designer.cs")

C_BLOCK = ("/*", "*/")
# (line comment markers, (block open, block close) pairs) -> extensions
COMMENT_STYLES = [
    ((("//",), (C_BLOCK,)),
     "cs fs ts tsx js jsx mjs cjs java kt kts scala go rs swift c h cpp hpp cc m dart scss less"),
    ((("//", "#"), (C_BLOCK,)), "php"),
    ((("//",), (C_BLOCK, ("<!--", "-->"))), "vue svelte"),
    ((("#",), (('"""', '"""'), ("'''", "'''"))), "py"),
    ((("#",), (("=begin", "=end"),)), "rb"),
    ((("#",), ()), "sh"),
    ((("#",), (("<#", "#>"),)), "ps1"),
    ((("--",), (C_BLOCK,)), "sql"),
    ((("--",), (("--[[", "]]"),)), "lua"),
    ((("'",), ()), "vb"),
    (((), (C_BLOCK,)), "css"),
    (((), (("<!--", "-->"),)), "html"),
]
STYLE_BY_EXT = {"." + ext: style for style, exts in COMMENT_STYLES for ext in exts.split()}

# A comment body that looks like disabled code. Tuned for precision: prose that merely
# starts with "if"/"for"/"return" or ends with ")" must not match.
CODE_LIKE_RE = re.compile(
    r"""^(?:
        .*[;{]                                              # statement end or block opener
      | [})\]]+[;,]?                                        # closing brackets only
      | (?:if|for|foreach|while|switch|catch)\s*\(.*        # control flow with parentheses
      | (?:if|elif|else|for|while|def|class|try|except|with)\b.*:   # Python block header
      | (?:import|from)\s+[\w.]+(?:\s+import\s+[\w.*,\ ]+)? # Python import
      | [\w.\[\]]+\s*=\s*[\w.\[\]"']+(?:\(.*\))?            # simple assignment
      | [\w.]+\(.*\)                                        # bare call
    )$""",
    re.VERBOSE,
)
IMPORT_RE = re.compile(r"^(?:import|from|using|use|require|package|#include)\b")
WINDOW = 6
MIN_BLOCK_CHARS = 120
LONG_LINE = 140


def git_files(root):
    """Tracked and untracked-but-not-ignored files, or None when root is not in a git repo."""
    try:
        out = subprocess.run(
            ["git", "-C", root, "ls-files", "-co", "--exclude-standard", "-z"],
            capture_output=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    return [p for p in out.decode("utf-8", "replace").split("\0") if p]


def walk_files(root):
    skip = NOISE_DIRS | BUILD_DIRS
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip and not d.startswith(".")]
        for name in filenames:
            yield os.path.relpath(os.path.join(dirpath, name), root)


def iter_files(root):
    listed = git_files(root)
    for rel in listed if listed is not None else walk_files(root):
        parts = rel.replace("\\", "/").split("/")
        if any(p in NOISE_DIRS or p.startswith(".") for p in parts[:-1]):
            continue
        name = parts[-1].lower()
        if os.path.splitext(name)[1] in STYLE_BY_EXT and not name.endswith(GENERATED_SUFFIXES):
            yield "/".join(parts)


def indent_width(line):
    expanded = line.expandtabs(4)
    return len(expanded) - len(expanded.lstrip(" "))


def classify(lines, ext):
    """Per line: 'blank', 'code', 'comment', or 'dead' (a line comment that looks like code)."""
    line_marks, blocks = STYLE_BY_EXT[ext]
    kinds, block_end = [], None
    for raw in lines:
        s = raw.strip()
        if block_end:
            kinds.append("comment")
            if block_end in s:
                block_end = None
            continue
        if not s:
            kinds.append("blank")
            continue
        opened = next((b for b in blocks if s.startswith(b[0])), None)
        if opened:
            kinds.append("comment")
            if opened[1] not in s[len(opened[0]):]:
                block_end = opened[1]
        elif s.startswith(line_marks):
            body = s.lstrip("/#-'!").strip()
            kinds.append("dead" if CODE_LIKE_RE.match(body) else "comment")
        else:
            kinds.append("code")
    return kinds


def max_nesting(code):
    """Deepest nesting as (depth, line). Counts enclosing indent levels with a stack, so the
    indent unit and aligned continuation lines do not inflate the result."""
    stack, best, best_line = [0], 0, 0
    for lineno, raw, _ in code:
        indent = indent_width(raw)
        while stack[-1] > indent:
            stack.pop()
        if indent > stack[-1]:
            stack.append(indent)
        if len(stack) - 1 > best:
            best, best_line = len(stack) - 1, lineno
    return best, best_line


def analyze(root, rel):
    try:
        with open(os.path.join(root, rel), encoding="utf-8", errors="ignore") as f:
            text = f.read()
    except OSError:
        return None
    lines = text.splitlines()
    kinds = classify(lines, os.path.splitext(rel)[1].lower())
    code = [
        (n, raw, re.sub(r"\s+", " ", raw.strip()))
        for n, (raw, kind) in enumerate(zip(lines, kinds), 1) if kind == "code"
    ]
    dead = [n for n, kind in enumerate(kinds, 1) if kind == "dead"]
    long_lines = [n for n, raw in enumerate(lines, 1) if len(raw) > LONG_LINE]
    non_blank = sum(1 for kind in kinds if kind != "blank")
    depth, depth_line = max_nesting(code)
    return {
        "lines": len(lines),
        "tokens": len(text) // 4,
        "depth": depth,
        "depth_line": depth_line,
        "comment_pct": 100 * (non_blank - len(code)) / non_blank if non_blank else 0,
        "commented_code": len(dead),
        "commented_line": dead[0] if dead else 0,
        "long_lines": len(long_lines),
        "long_line": long_lines[0] if long_lines else 0,
        "code": code,
    }


def find_duplicates(stats):
    """Repeated runs of code lines, within or across files, as (line count, location, others)."""
    seen = defaultdict(list)
    for path in sorted(stats):
        code = stats[path]["code"]
        for i in range(len(code) - WINDOW + 1):
            block = [text for _, _, text in code[i:i + WINDOW]]
            if sum(map(len, block)) < MIN_BLOCK_CHARS or all(IMPORT_RE.match(b) for b in block):
                continue
            locs = seen[hashlib.md5("\n".join(block).encode()).hexdigest()]
            overlaps_previous = locs and locs[-1][0] == path and i - locs[-1][1] < WINDOW
            if not overlaps_previous:
                locs.append((path, i))

    starts = defaultdict(dict)
    for locs in seen.values():
        if len(locs) > 1:
            for path, i in locs:
                starts[path][i] = locs

    runs = []
    for path, by_index in starts.items():
        code = stats[path]["code"]
        indexes = sorted(by_index)
        run_start = prev = indexes[0]
        for i in indexes[1:] + [None]:
            if i is not None and i == prev + 1:
                prev = i
                continue
            locs = by_index[run_start]
            # Report each duplicate once, from its first occurrence.
            if locs[0] == (path, run_start):
                first, last = code[run_start][0], code[prev + WINDOW - 1][0]
                other_path, other_index = locs[1]
                others = f"{other_path}:{stats[other_path]['code'][other_index][0]}"
                if len(locs) > 2:
                    others += f" (+{len(locs) - 2} more)"
                runs.append((last - first + 1, f"{path}:{first}-{last}", others))
            if i is not None:
                run_start = prev = i
    return sorted(runs, key=lambda r: (-r[0], r[1]))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--top", type=int, default=10)
    args = ap.parse_args()
    root = os.path.abspath(args.root)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    stats = {}
    for rel in iter_files(root):
        s = analyze(root, rel)
        if s:
            stats[rel] = s
    if not stats:
        print("No source files found.")
        return

    total_lines = sum(s["lines"] for s in stats.values())
    total_tokens = sum(s["tokens"] for s in stats.values())
    print(f"files={len(stats)} lines={total_lines} ~tokens={total_tokens}")

    def section(title, key, threshold, fmt, line_key=None):
        rows = sorted((kv for kv in stats.items() if kv[1][key] > threshold), key=lambda kv: -kv[1][key])
        if rows:
            print(f"\n## {title}")
            for path, s in rows[:args.top]:
                where = f"{path}:{s[line_key]}" if line_key else path
                print(f"{fmt(s)}  {where}")

    section("Large files (>300 lines)", "lines", 300,
            lambda s: f"{s['lines']:>6} lines ~{s['tokens']:>6} tokens")
    section("Deep nesting (>4 levels, deepest line)", "depth", 4,
            lambda s: f"depth {s['depth']:>2}", "depth_line")
    section("Possible commented-out code (first line)", "commented_code", 2,
            lambda s: f"{s['commented_code']:>4} lines", "commented_line")
    section("Comment-heavy (>35%)", "comment_pct", 35, lambda s: f"{s['comment_pct']:>5.0f}%")
    section(f"Long lines (>{LONG_LINE} chars, first line)", "long_lines", 5,
            lambda s: f"{s['long_lines']:>4} lines", "long_line")

    dups = find_duplicates(stats)
    if dups:
        print(f"\n## Duplicated blocks (>={WINDOW} code lines)")
        for count, where, others in dups[:args.top]:
            print(f"{count:>4} lines  {where}  = {others}")


if __name__ == "__main__":
    main()
