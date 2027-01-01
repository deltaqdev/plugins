#!/usr/bin/env python3
"""Write a language plugin from nvim-treesitter's pins and queries.

    scripts/language.py --nvim <clone of nvim-treesitter> <name>... [--as <plugin>]
    scripts/language.py --nvim <clone> --all

A name is nvim-treesitter's. `scripts/languages.toml` holds what nvim-treesitter does
not say. The script writes plugin.toml, the highlight and injection queries and the
licence files. outline.scm, sample files and samples/ are written by hand and kept.
The grammar hashes come from `scripts/build-grammar.sh`, which runs afterwards.
"""

import argparse
import io
import json
import re
import subprocess
import sys
import tarfile
import tomllib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / "scripts" / "languages.toml"
ZERO_HASH = "0" * 64
BRACKETS = {"c": ["()", "[]", "{}", '""', "''"], "lisp": ["()", "[]", "{}", '""']}
AUTOCLOSE_BEFORE = ";:.,=}])> \n\t"

# Predicates Rexa's tree-sitter applies. A pattern with any other one would match too much.
KEPT = {
    "eq?", "not-eq?", "any-eq?", "match?", "not-match?", "any-match?", "any-of?", "not-any-of?",
}
LUA = {"lua-match?": "match?", "not-lua-match?": "not-match?", "any-lua-match?": "any-match?"}
# Predicate languages an injection may name: Rexa's built-ins. Plugins add their own.
BUILT_IN = set(
    "rust python go javascript jsx typescript tsx c cpp csharp java ruby php scala swift elixir "
    "haskell ocaml lua zig bash html astro css xml json jsonc toml yaml hcl markdown sql graphql "
    "proto make cmake dockerfile gitignore gitcommit git_rebase vue svelte kotlin dart prisma nix "
    "diff".split()
)
# Captures that only mark spelling or hide text.
DROPPED = ("spell", "nospell", "conceal", "conceal_lines", "error", "markup.italic",
           "markup.strong", "markup.underline", "markup.strikethrough")
# nvim's capture name, or its start before a dot, to Rexa's.
CAPTURES = {
    "none": "embedded",
    "character.special": "string.special",
    "character": "string",
    "number.float": "number",
    "module": "namespace",
    "variable.member": "property",
    "string.escape": "escape",
    "string.regexp": "string.special",
    "string.documentation": "string",
    "tag.attribute": "attribute",
    "tag.delimiter": "punctuation.delimiter",
    "tag.builtin": "tag",
    "conditional": "keyword",
    "repeat": "keyword",
    "include": "keyword",
    "import": "keyword",
    "exception": "keyword",
    "define": "keyword",
    "preproc": "keyword",
    "float": "number",
    "field": "property",
    "method": "function",
    "parameter": "variable.parameter",
    "markup.heading": "markup.heading",
    "markup.link": "markup.link",
    "markup.raw": "markup.raw",
    "markup.math": "markup.raw",
}


class Refused(Exception):
    pass


def tokens(text):
    """`(kind, start, end)` for each token of a query; comments and spaces are left out."""
    out, at, size = [], 0, len(text)
    while at < size:
        char = text[at]
        if char == ";":
            end = text.find("\n", at)
            at = size if end < 0 else end
        elif char.isspace():
            at += 1
        elif char == '"':
            end = at + 1
            while end < size and text[end] != '"':
                end += 2 if text[end] == "\\" else 1
            out.append(("string", at, end + 1))
            at = end + 1
        elif char in "([":
            out.append(("open", at, at + 1))
            at += 1
        elif char in ")]":
            out.append(("close", at, at + 1))
            at += 1
        else:
            end = at
            while end < size and not text[end].isspace() and text[end] not in '()[]";':
                end += 1
            out.append(("atom", at, end))
            at = end
    return out


def patterns(text, found):
    """The top-level patterns as index ranges of `found`, quantifiers and captures included."""
    out, at = [], 0
    while at < len(found):
        first, depth = at, 0
        while True:
            kind = found[at][0]
            depth += {"open": 1, "close": -1}.get(kind, 0)
            at += 1
            if depth <= 0 or at >= len(found):
                break
        while at < len(found) and found[at][0] == "atom":
            word = text[found[at][1] : found[at][2]]
            if not (word.startswith("@") or word in "?*+"):
                break
            at += 1
        out.append((first, at))
    return out


def predicates(text, found, first, last):
    """`(name, open index, close index)` for each predicate or directive of a pattern."""
    out = []
    for index in range(first, last - 1):
        if found[index][0] != "open" or found[index + 1][0] != "atom":
            continue
        word = text[found[index + 1][1] : found[index + 1][2]]
        if not word.startswith("#"):
            continue
        depth, at = 0, index
        while True:
            depth += {"open": 1, "close": -1}.get(found[at][0], 0)
            if depth == 0:
                break
            at += 1
        out.append((word[1:], index, at))
    return out


def lua_set(pattern, at):
    """A Lua `[...]` starting at `at` as a regex class, and where it ends."""
    out, at = "[", at + 1
    if pattern[at] == "^":
        out, at = out + "^", at + 1
    first = True
    while at < len(pattern) and (pattern[at] != "]" or first):
        char, first = pattern[at], False
        if char == "%":
            at += 1
            out += lua_class(pattern[at], inside=True)
        elif char in "[&~\\" or char == "]":
            out += "\\" + char
        else:
            out += char
        at += 1
    if at >= len(pattern):
        raise Refused(f"unclosed set in {pattern!r}")
    return out + "]", at + 1


def lua_class(letter, inside=False):
    classes = {
        "a": "a-zA-Z", "d": "0-9", "l": "a-z", "u": "A-Z", "w": "a-zA-Z0-9",
        "s": " \\t\\n\\r", "x": "0-9a-fA-F", "c": "\\x00-\\x1f", "p": "!-/:-@\\[-`{-~",
    }
    if letter.lower() in classes:
        body = classes[letter.lower()]
        if letter.isupper():
            return f"[^{body}]"
        return body if inside else f"[{body}]"
    if letter.isalnum():
        raise Refused(f"%{letter}")
    return "\\" + letter if not letter.isalnum() else letter


def regex_of(pattern):
    """A Lua pattern as a Rust regex, or `Refused`."""
    out, at = "", 0
    while at < len(pattern):
        char = pattern[at]
        if char == "%":
            out += lua_class(pattern[at + 1])
            at += 2
            continue
        if char == "[":
            body, at = lua_set(pattern, at)
            out += body
            continue
        if char == "-" and out and at > 0:
            out += "*?"
        elif char == "^" and at != 0:
            out += "\\^"
        elif char == "$" and at != len(pattern) - 1:
            out += "\\$"
        elif char in "{}|\\":
            out += "\\" + char
        else:
            out += char
        at += 1
    return out


def unquote(literal):
    escapes = {"n": "\n", "t": "\t", "r": "\r", "0": "\0"}
    return re.sub(r"\\(.)", lambda m: escapes.get(m.group(1), m.group(1)), literal[1:-1])


def quote(value):
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\t", "\\t") + '"'


def rename(capture):
    """Rexa's name for an nvim capture, or None for one Rexa has no use for."""
    if capture.startswith("_") or capture.startswith("injection."):
        return capture
    if any(capture == name or capture.startswith(name + ".") for name in DROPPED):
        return None
    for name, new in CAPTURES.items():
        if capture == name:
            return new
    for name, new in CAPTURES.items():
        if capture.startswith(name + "."):
            return new if name.startswith("markup") or name in ("module", "character") else new + capture[len(name) :]
    return capture


def convert_pattern(text, found, first, last, kind, known, counts):
    """One pattern rewritten, with its priority, or None when it is left out."""
    edits, priority = [], 100
    spans = []
    for name, opened, closed in predicates(text, found, first, last):
        spans.append((opened, closed))
        words = [text[s:e] for _, s, e in found[opened + 2 : closed]]
        remove = (found[opened][1], found[closed][2], "")
        if name in KEPT:
            if name in ("match?", "not-match?", "any-match?") and "\\v" in words[-1]:
                counts["#match? (vim regex)"] += 1
                return None
        elif name in LUA:
            try:
                regex = regex_of(unquote(words[-1]))
            except (Refused, IndexError) as error:
                counts[f"#{name} {error}"] += 1
                return None
            edits.append((found[opened + 1][1], found[opened + 1][2], "#" + LUA[name]))
            edits.append((found[closed - 1][1], found[closed - 1][2], quote(regex)))
        elif name == "set!":
            keys = [word for word in words if not word.startswith("@")]
            if keys and keys[0] == "priority":
                priority = int(keys[1].strip('"'))
                edits.append(remove)
            elif kind == "injections" and keys and keys[0].startswith("injection."):
                if keys[0] == "injection.language" and keys[1].strip('"') not in known:
                    counts["injection of a language Rexa lacks"] += 1
                    return None
            else:
                edits.append(remove)
        elif name in ("offset!", "trim!") and kind == "highlights":
            edits.append(remove)
        elif name == "trim!":
            edits.append(remove)
        else:
            counts["#" + name] += 1
            return None

    referenced = {
        text[s:e][1:]
        for opened, closed in spans
        for _, s, e in found[opened + 2 : closed]
        if text[s:e].startswith("@")
    }
    inside = {index for opened, closed in spans for index in range(opened, closed + 1)}
    kept = []
    for index in range(first, last):
        _, start, end = found[index]
        word = text[start:end]
        # Rexa refuses `supertype/subtype`: its tree-sitter crashes on one.
        supertype = re.match(r"[A-Za-z_]\w*/", word)
        if supertype:
            edits.append((start, start + supertype.end(), ""))
        if not word.startswith("@") or len(word) < 2:
            continue
        capture = word[1:]
        if capture == "injection.filename":
            counts["injection by file name"] += 1
            return None
        new = rename(capture)
        if new is None and capture in referenced:
            new = "_" + capture.replace(".", "_")
        if new != capture:
            edits.append((start, end, "" if new is None else "@" + new))
        if new is not None and index not in inside:
            kept.append(new)
    if not any(not capture.startswith("_") for capture in kept):
        return None

    begin, end = found[first][1], found[last - 1][2]
    removed = [(a, b) for a, b, new in edits if new == "" and text[a] == "("]
    edits = [e for e in edits if not any(a <= e[0] and e[1] <= b and (a, b) != e[:2] for a, b in removed)]
    out, at = "", begin
    for start, stop, replacement in sorted(edits):
        out += text[at:start] + replacement
        at = stop
    out += text[at:end]
    lines = (line.rstrip() for line in out.split("\n"))
    return priority, "\n".join(line for line in lines if line)


def convert(text, kind, known, counts):
    """A whole query file. A comment stays with the pattern it precedes."""
    found = tokens(text)
    chunks, previous = [], 0
    for first, last in patterns(text, found):
        lead = text[previous : found[first][1]]
        previous = found[last - 1][2]
        converted = convert_pattern(text, found, first, last, kind, known, counts)
        if converted is None:
            continue
        comment = "\n".join(
            line.strip() for line in lead.split("\n")
            if line.strip().startswith(";") and not re.match(r";+\s*(inherits|extends)\b", line.strip())
        )
        chunks.append((converted[0], (comment + "\n" if comment else "") + converted[1]))
    # Rexa has no priorities: among patterns on one node the later one wins.
    chunks.sort(key=lambda chunk: chunk[0])
    return "\n\n".join(chunk for _, chunk in chunks) + "\n" if chunks else ""


def with_parents(queries, name, kind, seen):
    """The text of `name`'s query, after the texts it inherits."""
    path = queries / name / f"{kind}.scm"
    if name in seen or not path.is_file():
        return ""
    seen.add(name)
    text = path.read_text()
    out = ""
    for line in text.split("\n"):
        inherited = re.match(r";+\s*inherits:\s*(.+)", line)
        if inherited:
            for parent in inherited.group(1).split(","):
                out += with_parents(queries, parent.strip().strip("()"), kind, seen)
    return out + text + "\n"


def pin(nvim, name):
    """The repository, revision and subfolder nvim-treesitter pins for `name`."""
    text = (nvim / "lua/nvim-treesitter/parsers.lua").read_text()
    found = re.search(r"^  " + re.escape(name) + r" = \{\n(.*?)^  \},", text, re.S | re.M)
    if not found:
        sys.exit(f"language: nvim-treesitter has no parser {name}")
    value = lambda key: re.search(key + r" = '([^']*)'", found.group(1))
    return value("url").group(1), value("revision").group(1)


def licence_of(text):
    head = text.upper()
    if re.search(r"GNU (AFFERO |LESSER |LIBRARY )?(GENERAL )?PUBLIC", head):
        return None
    for name, mark in (
        ("MPL-2.0", "MOZILLA PUBLIC LICENSE"),
        ("Apache-2.0", "APACHE LICENSE"),
        ("CC0-1.0", "CC0 1.0"),
        ("Unlicense", "UNENCUMBERED SOFTWARE"),
        ("ISC", "PERMISSION TO USE, COPY, MODIFY"),
        ("MIT", "PERMISSION IS HEREBY GRANTED, FREE OF CHARGE"),
        ("BSD", "REDISTRIBUTION AND USE IN SOURCE"),
    ):
        if mark in " ".join(head.split()):
            return name
    return None


def licence(repository, revision):
    """The commit of `revision`, and the licence its repository states there."""
    request = urllib.request.Request(
        f"{repository}/archive/{revision}.tar.gz", headers={"User-Agent": "rexa-plugins"}
    )
    with urllib.request.urlopen(request) as response:
        data = response.read()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        commit = archive.pax_headers.get("comment", revision)
        texts = []
        for member in archive.getmembers():
            parts = member.name.split("/")
            if member.isfile() and len(parts) == 2 and re.match(r"(?i)(licen[cs]e|copying|unlicense)", parts[1]):
                texts.append((parts[1], archive.extractfile(member).read().decode("utf-8", "replace")))
    if not texts:
        sys.exit(f"language: {repository} states no licence")
    for _, text in texts:
        if licence_of(text) is None:
            sys.exit(f"language: {repository} has a licence this repository refuses")
    return commit, licence_of(texts[0][1]), texts[0][1]


def toml_value(value):
    if isinstance(value, list):
        return "[" + ", ".join(toml_value(item) for item in value) + "]"
    return json.dumps(value, ensure_ascii=False)


def language_table(entry):
    lines = ["[[language]]", f'name = {toml_value(entry["name"])}']
    for key in ("extensions", "filenames", "first_line", "line_comments", "block_comment"):
        if key in entry:
            lines.append(f"{key} = {toml_value(entry[key])}")
    lines.append(f'tab_size = {entry.get("tab_size", 4)}')
    if entry.get("hard_tabs"):
        lines.append("hard_tabs = true")
    brackets = entry.get("brackets", "c")
    brackets = BRACKETS.get(brackets, brackets) if isinstance(brackets, str) else brackets
    lines.append("brackets = [")
    for pair in brackets:
        opened, closed = (pair[: len(pair) // 2], pair[len(pair) // 2 :]) if isinstance(pair, str) else pair
        lines.append(f"  {{ open = {toml_value(opened)}, close = {toml_value(closed)} }},")
    lines.append("]")
    lines.append(f'autoclose_before = {toml_value(entry.get("autoclose_before", AUTOCLOSE_BEFORE))}')
    lines.append(f'grammar = {toml_value(entry["grammar"])}')
    lines.append(f'queries = "languages/{entry["name"]}"')
    return "\n".join(lines) + "\n"


def old_hashes(manifest):
    if not manifest.is_file():
        return {}
    with manifest.open("rb") as file:
        return {(g["name"], g["rev"]): g["sha256"] for g in tomllib.load(file).get("grammar", [])}


def write_plugin(nvim, commit, plugin, known):
    folder = ROOT / "plugins" / plugin["name"]
    (folder / "grammars").mkdir(parents=True, exist_ok=True)
    manifest = folder / "plugin.toml"
    hashes = old_hashes(manifest)
    header = [
        f'id = "rexa.{plugin["name"]}"',
        f'name = {toml_value(plugin["label"])}',
        f'version = {toml_value(plugin.get("version", "0.1.0"))}',
        'api = "1"',
        f'description = {toml_value(plugin["description"])}',
        'license = "Apache-2.0"',
        'repository = "https://github.com/deltaqdev/plugins"',
    ]
    parts = ["\n".join(header) + "\n"]
    grammars = {}
    for entry in plugin["language"]:
        parts.append(language_table(entry))
        grammar = entry["grammar"]
        repository, revision = pin(nvim, grammar)
        revision, name, text = licence(repository, revision)
        (folder / "grammars" / f"LICENSE-tree-sitter-{grammar}").write_text(text)
        grammars[grammar] = (
            "[[grammar]]\n"
            f'name = "{grammar}"\n'
            f'path = "grammars/{grammar}.wasm"\n'
            f'sha256 = "{hashes.get((grammar, revision), ZERO_HASH)}"\n'
            f'repository = "{repository}"\n'
            f'rev = "{revision}"\n'
        )
        queries = folder / "languages" / entry["name"]
        queries.mkdir(parents=True, exist_ok=True)
        counts = __import__("collections").Counter()
        for kind in ("highlights", "injections"):
            source = with_parents(nvim / "runtime/queries", grammar, kind, set())
            body = convert(source, kind, known, counts)
            body = body.replace("injection.self", f'injection.language "{entry["name"]}"')
            target = queries / f"{kind}.scm"
            if not body:
                target.unlink(missing_ok=True)
                continue
            first = f"; Adapted from nvim-treesitter (Apache-2.0), commit {commit}: queries/{grammar}/{kind}.scm\n"
            target.write_text(first + "\n" + body + entry.get(f"append_{kind}", ""))
        left_out = ", ".join(f"{key}: {value}" for key, value in sorted(counts.items()))
        print(f"{plugin['name']}/{entry['name']}: {name} {revision[:12]}; left out: {left_out or 'none'}")
    (folder / "LICENSE-nvim-treesitter").write_text((nvim / "LICENSE").read_text())
    parts.extend(grammars.values())
    if "server" in plugin:
        parts.append(plugin["server"].strip("\n") + "\n")
    manifest.write_text("\n".join(parts))


def main():
    arguments = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    arguments.add_argument("names", nargs="*", help="nvim-treesitter parser names")
    arguments.add_argument("--nvim", type=Path, required=True, help="clone of nvim-treesitter")
    arguments.add_argument("--all", action="store_true")
    arguments.add_argument("--as", dest="plugin", help="the plugin folder, when it is not the table's")
    given = arguments.parse_args()

    commit = subprocess.run(
        ["git", "-C", str(given.nvim), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    with TABLE.open("rb") as file:
        table = tomllib.load(file)["plugin"]
    known = BUILT_IN | {entry["name"] for plugin in table for entry in plugin["language"]}
    wanted = [
        plugin for plugin in table
        if given.all or any(entry["grammar"] in given.names for entry in plugin["language"])
    ]
    missing = set(given.names) - {entry["grammar"] for plugin in wanted for entry in plugin["language"]}
    if missing or not wanted:
        sys.exit(f"language: not in {TABLE.name}: {', '.join(sorted(missing)) or 'no name given'}")
    if given.plugin:
        if len(wanted) != 1:
            sys.exit("language: --as takes the names of one plugin")
        wanted = [{**wanted[0], "name": given.plugin}]
    print(f"nvim-treesitter {commit}")
    for plugin in wanted:
        write_plugin(given.nvim, commit, plugin, known)


if __name__ == "__main__":
    main()
