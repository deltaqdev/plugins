#!/usr/bin/env python3
"""Write the theme plugins from scripts/themes/*.json and check them.

usage: scripts/theme.py --app <rexa checkout> [<plugin> ...]

A spec holds each theme's colors by the project's own names, and roles that say
which name each of Rexa's colors takes. A role is a name, `name@aa` to give it
an opacity, or a list of names of which the first the theme has wins. A role
the theme has no name for is left out, so Rexa's own rules fill it.

The app checkout is where the token names come from: an unknown one fails.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPECS = ROOT / "scripts/themes"
ASSETS = "crates/rexa/assets/themes"
UI = "crates/rexa-ui/src"

SWIMLANE = {
    "local": "blue", "remote": "purple", "base": "orange", "branch_1": "yellow", "branch_2": "pink",
    "branch_3": "red", "branch_4": "teal", "branch_5": "cyan", "dim": "muted",
}
SYNTAX_FOLLOWS = {
    "type.builtin": "type", "constant.builtin": "constant", "boolean": "constant",
    "function.builtin": "function", "variable.parameter": "parameter", "parameter": "variable.parameter",
    "namespace": "module", "embedded": "variable", "markup": "variable", "text": "variable",
    "text.title": "markup.heading", "text.literal": "markup.raw", "text.uri": "markup.link",
    "text.reference": "markup.link",
}


def resolve(value, palette):
    for name in value if isinstance(value, list) else [value]:
        name, _, opacity = name.partition("@")
        if name in palette:
            color = palette[name]
            return color[:7] + opacity if opacity else color
    return None


def pruned(value):
    if isinstance(value, dict):
        out = {key: pruned(item) for key, item in value.items()}
        return {key: item for key, item in out.items() if item not in (None, {}, [])}
    return value


def theme(spec, entry):
    palette = entry["palette"]
    roles = {**spec.get("roles", {}), **entry.get("roles", {})}
    names = {**spec.get("syntax", {}), **entry.get("syntax", {})}
    c = {role: resolve(value, palette) for role, value in roles.items() if role != "ansi"}
    ansi = [resolve(name, palette) for name in roles.get("ansi", [])]
    faded = lambda role, opacity: c[role][:7] + opacity if c.get(role) else None
    apart = lambda role, other: c.get(role) if c.get(role) != c.get(other) else None
    surface = {"background": apart("panel", "page")}

    syntax = {capture: resolve(name, palette) for capture, name in names.items()}
    for capture, followed in SYNTAX_FOLLOWS.items():
        if not syntax.get(capture):
            syntax[capture] = syntax.get(followed)

    return pruned({
        "name": entry["name"],
        "appearance": entry["appearance"],
        "colors": {
            "background": c.get("page"),
            "background_elevated": c.get("raised"),
            "background_selected": c.get("selected"),
            "panel": surface,
            "status_bar": surface,
            "tab_bar": surface,
            "comment_mark": faded("purple", "40"),
            "hunk_line": faded("blue", "26"),
            "hunk_gutter_hover": c.get("blue"),
            "hunk_gutter_hover_glyph": c.get("page"),
            "drive_accent": c.get("orange"),
            "text": {key: c.get(key) for key in ("primary", "secondary", "subtle", "muted")},
            "accent": {key: c.get(key) for key in ("green", "red", "yellow", "blue")},
            "border": {"default": c.get("border")},
            "editor": {
                key: c.get(key)
                for key in ("cursor", "selection", "line_number", "line_number_active", "indent_guide")
            },
            "terminal": {
                "background": apart("term_bg", "page"),
                "foreground": apart("term_fg", "primary"),
                "cursor": c.get("term_cursor") or c.get("cursor"),
                "ansi": ansi if ansi and all(ansi) else None,
            },
            "swimlane": {key: c.get(role) for key, role in SWIMLANE.items()},
            "syntax": syntax,
        },
    })


def manifest(plugin, spec):
    lines = [
        f'id = "rexa.{plugin}"',
        f'name = "{spec["name"]}"',
        'version = "0.1.0"',
        'api = "1"',
        f'description = "{spec["description"]}"',
        f'license = "{spec["license"]}"',
        'repository = "https://github.com/deltaqdev/plugins"',
    ]
    for entry in spec["themes"]:
        lines += ["", "[[theme]]", f'path = "themes/{entry["file"]}.json"']
    return "\n".join(lines) + "\n"


def leaves(value, prefix=""):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from leaves(item, f"{prefix}.{key}" if prefix else key)
    else:
        yield prefix, value


def known_tokens(app):
    """Every color token and syntax capture the app names."""
    source = (app / UI / "theme.rs").read_text()
    structs = dict(re.findall(r"ThemeTokens[^\n]*\n(?:#\[[^\n]*\n)*pub struct (\w+) \{(.*?)\n\}", source, re.S))

    def walk(name, prefix):
        skipped = False
        for line in structs.get(name, "").splitlines():
            line = line.strip()
            if line == "#[tokens(skip)]":
                skipped = True
            field = re.match(r"pub (\w+): (.+),$", line)
            if not field:
                continue
            token, kind = prefix + field[1], field[2]
            if not skipped and kind == "Hsla":
                yield token
            elif not skipped and kind == "[Hsla; 16]":
                yield token
            elif not skipped:
                yield from walk(kind, token + ".")
            skipped = False

    tokens = set(walk("RexaTheme", ""))
    tokens |= set(re.findall(r'"((?:markdown|chat|diff)\.[\w.]+)",\s*&mut self', source))
    follows = (app / UI / "theme_file.rs").read_text()
    follows = follows[follows.index("const FOLLOWS"):follows.index("const STATUS_PARTS")]
    captures = set()
    for name in ("deep-space", "first-light"):
        colors = json.loads((app / ASSETS / f"{name}.json").read_text())["colors"]
        captures |= set(colors.pop("syntax"))
        tokens |= {token for token, _ in leaves(colors)}
    tokens |= {token for token, _ in re.findall(r'\("([\w.]+)",\s*"([\w.]+)"', follows)}
    return tokens, captures


def rgba(color):
    parts = [int(color[i:i + 2], 16) / 255 for i in range(1, len(color), 2)]
    return parts[:3], parts[3] if len(parts) == 4 else 1.0


def over(color, ground):
    (rgb, alpha), (base, _) = rgba(color), rgba(ground)
    mixed = [alpha * top + (1 - alpha) * bottom for top, bottom in zip(rgb, base)]
    return "#" + "".join(f"{round(part * 255):02x}" for part in mixed)


def luminance(color):
    linear = [p / 12.92 if p <= 0.04045 else ((p + 0.055) / 1.055) ** 2.4 for p in rgba(color)[0]]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(color, ground):
    high, low = sorted((luminance(over(color, ground)), luminance(ground)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def check(label, data, tokens, captures):
    """Returns what fails the theme and what is only worth saying."""
    colors = dict(data["colors"])
    syntax = colors.pop("syntax", {})
    errors = [f"{label}: unknown token {t}" for t, _ in leaves(colors) if t not in tokens]
    errors += [f"{label}: unknown capture {t}" for t in syntax if t not in captures]
    values = list(leaves(colors)) + list(syntax.items())
    for token, value in values:
        for item in value if isinstance(value, list) else [value]:
            if not re.fullmatch(r"#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?", item):
                errors.append(f"{label}: {token} is no color: {item}")
    page = colors["background"]
    if (luminance(page) > 0.4) != (data["appearance"] == "light"):
        errors.append(f"{label}: appearance says {data['appearance']}")

    notes = []
    text = colors["text"]
    pairs = [("primary", text.get("primary"), 4.5), ("secondary", text.get("secondary"), 3),
             ("comment", syntax.get("comment"), 3)]
    for what, color, least in pairs:
        if color and contrast(color, page) < least:
            notes.append(f"{label}: {what} {contrast(color, page):.2f}:1, under {least}")
    flat = dict(leaves(colors))
    panel = flat.get("panel.background", page)
    grounds = [("background_selected", page), ("background_selected", panel), ("background_selected", flat.get("background_elevated", page)), ("editor.selection", page)]
    for token, ground in grounds:
        if token in flat and contrast(flat[token], ground) < 1.08:
            notes.append(f"{label}: {token} is hard to see, {contrast(flat[token], ground):.2f}:1")
    return errors, notes


def main():
    arguments = sys.argv[1:]
    if len(arguments) < 2 or arguments[0] != "--app":
        sys.exit(__doc__)
    tokens, captures = known_tokens(Path(arguments[1]))
    errors, notes, written = [], [], 0
    for path in sorted(SPECS.glob("*.json")):
        plugin, spec = path.stem, json.loads(path.read_text())
        if arguments[2:] and plugin not in arguments[2:]:
            continue
        folder = ROOT / "plugins" / plugin
        (folder / "themes").mkdir(parents=True, exist_ok=True)
        (folder / "plugin.toml").write_text(manifest(plugin, spec))
        for entry in spec["themes"]:
            data = theme(spec, entry)
            found = check(f"{plugin}/{entry['file']}", data, tokens, captures)
            errors += found[0]
            notes += found[1]
            text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
            (folder / "themes" / f"{entry['file']}.json").write_text(text)
            written += 1
        if not (folder / "LICENSE").exists():
            errors.append(f"{plugin}: no LICENSE")
    for line in notes:
        print("note ", line)
    for line in errors:
        print("error", line)
    print(f"{written} themes, {len(tokens)} tokens known, {len(errors)} errors, {len(notes)} notes")
    sys.exit(1 if errors else 0)


main()
