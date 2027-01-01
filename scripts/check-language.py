#!/usr/bin/env python3
"""Check a plugin's queries against its samples.

    scripts/check-language.py plugins/<name>... [--print]

For each language: the sample parses with no error, each word of sample.json takes
the stated capture and the outline lists the stated names. Each grammar is built
natively from the pinned source, once, into the cache. `--print` shows every
word's capture and the outline instead of comparing.

TREE_SITTER names the tree-sitter CLI. It defaults to npx.
"""

import argparse
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import tomllib
import urllib.request
from pathlib import Path

TREE_SITTER_CLI = "tree-sitter-cli@0.26.13"
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "rexa-plugins"
# The captures a built-in Rexa theme colors. A dotted name falls back to its start.
THEMED = set(
    "keyword function function.builtin type type.builtin string string.special escape comment "
    "number constant constant.builtin boolean property operator variable variable.builtin "
    "variable.parameter parameter punctuation attribute constructor module namespace label tag "
    "embedded markup markup.heading markup.link markup.raw markup.list markup.quote text "
    "text.title text.literal text.uri text.reference diff.plus diff.minus".split()
)
MATCH = re.compile(r"^\s*pattern: (\d+)")
CAPTURE = re.compile(r"^\s*capture: (?:\d+ - )?([\w.\-]+), start: \((\d+), (\d+)\), end: \((\d+), (\d+)\)")


def cli(*arguments, cwd=None):
    program = os.environ.get("TREE_SITTER")
    command = [program] if program else ["npx", "--yes", TREE_SITTER_CLI]
    return subprocess.run(
        command + [str(a) for a in arguments], cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL
    )


def library(grammar):
    """The native parser built from the grammar's pin."""
    name, repository, revision = grammar["name"], grammar["repository"], grammar["rev"]
    built = CACHE / f"{name}-{revision}.dylib"
    if built.is_file():
        return built
    source = CACHE / f"{name}-{revision}"
    source.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(f"{repository}/archive/{revision}.tar.gz") as response:
        data = response.read()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        archive.extractall(source, filter="data")
    top = next(source.iterdir())
    folder = next(
        (
            path for path in (top / "dialects" / name, top / name, top / f"tree-sitter-{name}")
            if (path / "grammar.js").is_file()
        ),
        top,
    )
    if not (folder / "src/parser.c").is_file():
        run = cli("generate", "--js-runtime", "native", cwd=folder)
        if run.returncode:
            sys.exit(f"{name}: generate failed: {run.stderr}")
    run = cli("build", "-o", built, folder)
    if run.returncode:
        sys.exit(f"{name}: build failed: {run.stderr}")
    subprocess.run(["rm", "-rf", str(source)], check=True)
    return built


def captures(lib, name, query, sample):
    """`(pattern, capture, start, end)` in the order the matches arrive, in bytes."""
    run = cli("query", "--lib-path", lib, "--lang-name", name, query, sample)
    if run.returncode:
        raise ValueError(f"{query.name}: {run.stderr.strip()}")
    lines = sample.read_bytes().split(b"\n")
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line) + 1)
    out, pattern, match = [], 0, 0
    for line in run.stdout.split("\n"):
        if found := MATCH.match(line):
            pattern, match = int(found.group(1)), match + 1
        elif found := CAPTURE.match(line):
            capture, *numbers = found.groups()
            row, column, end_row, end_column = map(int, numbers)
            out.append((pattern, capture, starts[row] + column, starts[end_row] + end_column, match))
    return out


def themed(capture):
    while capture:
        if capture in THEMED:
            return True
        capture = capture.rpartition(".")[0]
    return False


def winner(found, at):
    """The capture that colors byte `at`: the narrowest node, then the later pattern."""
    covering = [c for c in found if c[2] <= at < c[3] and themed(c[1])]
    if not covering:
        return None
    return max(enumerate(covering), key=lambda item: (-(item[1][3] - item[1][2]), item[1][0], item[0]))[1][1]


def outline(found, source):
    """The names of the outline, in document order, parents first."""
    matches = {}
    for _, capture, start, end, match in found:
        matches.setdefault(match, {}).setdefault(capture, []).append((start, end))
    items = {}
    for match in matches.values():
        if "item" not in match or "name" not in match:
            continue
        item = match["item"][-1]
        name = (min(s for s, _ in match["name"]), max(e for _, e in match["name"]))
        items.setdefault(item, name)
    ordered = sorted(items.items(), key=lambda entry: (entry[0][0], -entry[0][1]))
    return [" ".join(source[s:e].decode().split()) for _, (s, e) in ordered]


def check(plugin, language, grammar, show):
    name = language["name"]
    folder = plugin / language["queries"]
    sample = folder / f"sample.{language['extensions'][0]}"
    expected = json.loads((folder / "sample.json").read_text())
    source = sample.read_bytes()
    lib = library(grammar)
    wrong = []
    tree = cli("parse", "--lib-path", lib, "--lang-name", grammar["name"], sample)
    if tree.returncode or "(ERROR" in tree.stdout or "(MISSING" in tree.stdout:
        bad = [line.strip() for line in tree.stdout.split("\n") if "ERROR" in line or "MISSING" in line]
        wrong.append(f"the parse has errors: {bad[:3]}")
    found = []
    injected = []
    for query in ("highlights", "injections", "outline"):
        path = folder / f"{query}.scm"
        if not path.is_file():
            continue
        result = captures(lib, grammar["name"], path, sample)
        if query == "highlights":
            found = result
        elif query == "injections":
            injected = [(s, e) for _, capture, s, e, _ in result if capture == "injection.content"]
        elif query == "outline":
            names = outline(result, source)
    names = names if (folder / "outline.scm").is_file() else []
    if show:
        print(f"== {name}")
        for match in re.finditer(rb"[^\s()\[\]{},;]+|[()\[\]{},;]", source):
            line = source[: match.start()].count(b"\n") + 1
            print(f"{line:3} {match.group().decode()!r:24} {winner(found, match.start())}")
        print("outline", json.dumps(names))
        return wrong
    for word, capture in expected["colors"].items():
        at = source.find(word.encode())
        if at < 0:
            wrong.append(f"the sample has no {word!r}")
            continue
        if any(start <= at < end for start, end in injected):
            print(f"    {word!r} is in an injected language: only Rexa's own test colors it")
            continue
        got = winner(found, at)
        if got != capture and not (got or "").startswith(capture + "."):
            wrong.append(f"{word!r} is {got}, not {capture}")
    if names != expected["outline"]:
        wrong.append(f"outline is {json.dumps(names)}")
    return wrong


def main():
    arguments = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    arguments.add_argument("plugins", nargs="+", type=Path)
    arguments.add_argument("--print", action="store_true", dest="show")
    given = arguments.parse_args()
    failed = False
    for plugin in given.plugins:
        with (plugin / "plugin.toml").open("rb") as file:
            manifest = tomllib.load(file)
        grammars = {g["name"]: g for g in manifest.get("grammar", [])}
        for language in manifest.get("language", []):
            try:
                wrong = check(plugin, language, grammars[language["grammar"]], given.show)
            except (OSError, ValueError) as error:
                wrong = [str(error)]
            failed |= bool(wrong)
            if not given.show:
                print(f"{'FAIL' if wrong else 'ok'} {plugin.name}/{language['name']}")
            for line in wrong:
                print(f"    {line}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
