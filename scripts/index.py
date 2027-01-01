#!/usr/bin/env python3
"""Write index.json, the list Rexa finds plugins in.

usage: scripts/index.py [--worktree] [--check] [--out <file>]

Each plugin is listed at the commit that last changed its folder, so commit the
plugins first and the index after them. --worktree lists uncommitted files with
a rev of zeros, for a local test with REXA_PLUGINS_SOURCE=<checkout>. --check
writes nothing and fails when the file does not match. Needs Python 3.11.
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# What Rexa accepts.
PLAIN_PART = re.compile(r"[A-Za-z0-9_+-][A-Za-z0-9._+-]*")
MAX_FILE_BYTES = 32 * 1024 * 1024
MAX_PLUGIN_BYTES = 64 * 1024 * 1024
MAX_PLUGIN_FILES = 1000


def git(*arguments):
    return subprocess.run(
        ["git", "-C", str(ROOT), *arguments], check=True, capture_output=True, text=True
    ).stdout


def is_listed(path):
    """Whether Rexa installs `path`, relative to its plugin."""
    if any(part.startswith(".") for part in path.parts):
        return False
    return path.parts[0] != "samples" and not path.name.startswith("sample.")


def listed_files(folder):
    prefix = folder.relative_to(ROOT).as_posix()
    names = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", prefix)
    files, total = [], 0
    for name in sorted(filter(None, set(names.split("\0")))):
        file = ROOT / name
        path = file.relative_to(folder)
        # A file deleted but not yet committed is still in the git index.
        if not is_listed(path) or not (file.exists() or file.is_symlink()):
            continue
        if file.is_symlink() or not all(PLAIN_PART.fullmatch(part) for part in path.parts):
            sys.exit(f"{name}: a plugin holds its own files, with plain names")
        data = file.read_bytes()
        total += len(data)
        if len(data) > MAX_FILE_BYTES:
            sys.exit(f"{name}: too large")
        files.append(
            {"path": path.as_posix(), "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
        )
    if total > MAX_PLUGIN_BYTES or len(files) > MAX_PLUGIN_FILES:
        sys.exit(f"{prefix}: too large")
    return files


def revision(folder, worktree):
    if worktree:
        return "0" * 40
    rev = git("log", "-1", "--format=%H", "--", folder.relative_to(ROOT).as_posix()).strip()
    if not rev:
        sys.exit(f"{folder.name}: commit it first")
    return rev


def theme(folder, section):
    stated = json.loads((folder / section["path"]).read_text(encoding="utf-8"))
    return {"name": stated["name"], "appearance": stated["appearance"]}


def entry(folder, worktree):
    manifest = tomllib.loads((folder / "plugin.toml").read_text(encoding="utf-8"))
    return {
        "id": manifest["id"],
        "name": manifest["name"],
        "version": manifest["version"],
        "description": manifest.get("description", ""),
        "license": manifest["license"],
        "rev": revision(folder, worktree),
        "path": folder.relative_to(ROOT).as_posix(),
        "requires": manifest.get("requires", []),
        "offer_for": manifest.get("offer_for", []),
        "languages": [
            {
                "name": language["name"],
                "extensions": language.get("extensions", []),
                "filenames": language.get("filenames", []),
            }
            for language in manifest.get("language", [])
        ],
        "servers": [
            {
                "name": server["name"],
                "label": server.get("label", server["name"]),
                "languages": server["languages"],
                "sandbox": server["sandbox"],
            }
            for server in manifest.get("language_server", [])
        ],
        "themes": [theme(folder, section) for section in manifest.get("theme", [])],
        "files": listed_files(folder),
    }


def index(worktree):
    folders = sorted(path.parent for path in ROOT.glob("plugins/*/plugin.toml"))
    plugins = sorted((entry(folder, worktree) for folder in folders), key=lambda p: p["id"])
    ids = [plugin["id"] for plugin in plugins]
    if len(ids) != len(set(ids)):
        sys.exit("two plugins have one id")
    for plugin in plugins:
        for required in plugin["requires"]:
            if required not in ids:
                sys.exit(f"{plugin['id']} requires {required}, which is not here")
    return json.dumps({"api": "1", "plugins": plugins}, indent=2, ensure_ascii=False) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--worktree", action="store_true", help="list uncommitted files")
    parser.add_argument("--check", action="store_true", help="fail when the index is out of date")
    parser.add_argument("--out", type=Path, default=ROOT / "index.json")
    arguments = parser.parse_args()

    if not arguments.worktree and git("status", "--porcelain", "--", "plugins").strip():
        sys.exit("plugins/ has uncommitted changes; commit them, or pass --worktree")
    text = index(arguments.worktree)
    if arguments.check:
        if not arguments.out.is_file() or arguments.out.read_text(encoding="utf-8") != text:
            sys.exit(f"{arguments.out.name} is out of date; run scripts/index.py")
        return
    arguments.out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
