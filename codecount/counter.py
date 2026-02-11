"""Core counting logic."""

import os
import subprocess
from pathlib import Path
from .languages import detect_language

IGNORE_DIRS = {
    ".git", ".svn", ".hg", "node_modules", "__pycache__", ".tox", ".venv",
    "venv", "env", ".env", ".idea", ".vscode", ".mypy_cache", ".pytest_cache",
    "dist", "build", ".eggs", "*.egg-info", ".next", ".nuxt", "target",
    ".gradle", "vendor", "Pods", ".dart_tool", ".pub-cache",
}


def _get_gitignore_paths(root):
    """Use git to get list of ignored files if in a git repo."""
    try:
        result = subprocess.run(
            ["git", "ls-files", "--others", "--ignored", "--exclude-standard", "--directory"],
            cwd=root, capture_output=True, text=True, timeout=10,
        )
        if result.returncode == 0:
            return {os.path.join(root, p.rstrip("/")) for p in result.stdout.splitlines() if p}
    except Exception:
        pass
    return set()


def _should_skip_dir(name):
    return name in IGNORE_DIRS or name.endswith(".egg-info")


def count_file(filepath):
    """Count lines in a single file. Returns (code, comment, blank) or None if binary."""
    lang = detect_language(filepath)
    if lang is None:
        return None, None

    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
    except (OSError, PermissionError):
        return None, None

    code = 0
    comment = 0
    blank = 0
    in_block = False
    block_end_marker = None
    line_comments = lang["line_comments"]
    block_starts = lang["block_start"]
    block_ends = lang["block_end"]

    for raw_line in lines:
        line = raw_line.rstrip("\n\r")
        stripped = line.strip()

        if not stripped:
            blank += 1
            continue

        if in_block:
            comment += 1
            if block_end_marker and block_end_marker in stripped:
                in_block = False
                block_end_marker = None
            continue

        # Check block comment start
        is_block = False
        for i, bs in enumerate(block_starts):
            if stripped.startswith(bs):
                comment += 1
                be = block_ends[i] if i < len(block_ends) else None
                # Check if block ends on same line (after start)
                rest = stripped[len(bs):]
                if be and be in rest:
                    pass  # single-line block comment
                else:
                    in_block = True
                    block_end_marker = be
                is_block = True
                break

        if is_block:
            continue

        # Check line comment
        is_line_comment = False
        for lc in line_comments:
            if stripped.startswith(lc):
                comment += 1
                is_line_comment = True
                break

        if not is_line_comment:
            code += 1

    return (code, comment, blank), lang["name"]


def count_path(path, language_filter=None, by_file=False):
    """Count all files under path. Returns (summary_by_lang, file_details).
    
    summary_by_lang: {lang_name: {"files": N, "code": N, "comment": N, "blank": N}}
    file_details: [(filepath, lang, code, comment, blank), ...] if by_file
    """
    path = os.path.abspath(path)
    summary = {}
    details = []

    if os.path.isfile(path):
        files = [path]
    else:
        gitignored = _get_gitignore_paths(path)
        files = []
        for root, dirs, filenames in os.walk(path):
            dirs[:] = [
                d for d in dirs
                if not _should_skip_dir(d) and os.path.join(root, d) not in gitignored
            ]
            for fn in filenames:
                fp = os.path.join(root, fn)
                if fp not in gitignored:
                    files.append(fp)

    filter_name = None
    if language_filter:
        from .languages import get_language_by_name
        info = get_language_by_name(language_filter)
        if info:
            filter_name = info["name"]

    for fp in files:
        result, lang_name = count_file(fp)
        if result is None:
            continue
        if filter_name and lang_name != filter_name:
            continue
        code, comment, blank = result
        if lang_name not in summary:
            summary[lang_name] = {"files": 0, "code": 0, "comment": 0, "blank": 0}
        summary[lang_name]["files"] += 1
        summary[lang_name]["code"] += code
        summary[lang_name]["comment"] += comment
        summary[lang_name]["blank"] += blank
        if by_file:
            rel = os.path.relpath(fp, path) if os.path.isdir(path) else fp
            details.append((rel, lang_name, code, comment, blank))

    return summary, details
