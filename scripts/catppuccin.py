#!/usr/bin/env python3
"""Write the Catppuccin themes from the project's own palette.json.

usage: scripts/catppuccin.py <palette.json>

The roles follow Catppuccin's style guide: base for the page, mantle and crust
behind it, surfaces for what is selected, overlays for what is quiet, and the
syntax colors it names. github.com/catppuccin/palette v1.8.0, MIT.
"""

import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "plugins/catppuccin/themes"
FLAVORS = ["latte", "frappe", "macchiato", "mocha"]
ANSI = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]


def theme(flavor):
    c = {name: color["hex"] for name, color in flavor["colors"].items()}
    ansi = [flavor["ansiColors"][name]["normal"]["hex"] for name in ANSI]
    ansi += [flavor["ansiColors"][name]["bright"]["hex"] for name in ANSI]
    return {
        "name": f"Catppuccin {flavor['name']}",
        "appearance": "dark" if flavor["dark"] else "light",
        "colors": {
            "background": c["base"],
            "background_elevated": c["mantle"],
            "background_selected": c["surface0"],
            "comment_mark": c["mauve"] + "40",
            "hunk_line": c["blue"] + "26",
            "hunk_gutter_hover": c["blue"],
            "hunk_gutter_hover_glyph": c["base"],
            "drive_accent": c["peach"],
            "text": {
                "primary": c["text"],
                "secondary": c["subtext1"],
                "subtle": c["overlay2"],
                "muted": c["overlay0"],
            },
            "accent": {
                "green": c["green"],
                "red": c["red"],
                "yellow": c["yellow"],
                "blue": c["blue"],
            },
            "border": {"default": c["surface0"], "highlight": c["lavender"]},
            "editor": {
                "cursor": c["rosewater"],
                "selection": c["overlay2"] + "40",
                "line_number": c["overlay1"],
                "line_number_active": c["lavender"],
                "indent_guide": c["surface1"],
            },
            "terminal": {"cursor": c["rosewater"], "ansi": ansi},
            "swimlane": {
                "local": c["blue"],
                "remote": c["mauve"],
                "base": c["peach"],
                "branch_1": c["yellow"],
                "branch_2": c["pink"],
                "branch_3": c["maroon"],
                "branch_4": c["teal"],
                "branch_5": c["lavender"],
                "dim": c["overlay0"],
            },
            "syntax": {
                "keyword": c["mauve"],
                "function": c["blue"],
                "function.builtin": c["peach"],
                "type": c["yellow"],
                "string": c["green"],
                "string.special": c["pink"],
                "escape": c["pink"],
                "comment": c["overlay2"],
                "number": c["peach"],
                "constant": c["peach"],
                "boolean": c["peach"],
                "property": c["blue"],
                "operator": c["sky"],
                "variable": c["text"],
                "variable.builtin": c["red"],
                "variable.parameter": c["maroon"],
                "parameter": c["maroon"],
                "punctuation": c["overlay2"],
                "attribute": c["yellow"],
                "constructor": c["yellow"],
                "module": c["yellow"],
                "namespace": c["yellow"],
                "label": c["sapphire"],
                "tag": c["blue"],
                "embedded": c["text"],
                "markup": c["text"],
                "markup.heading": c["red"],
                "markup.link": c["blue"],
                "markup.raw": c["green"],
                "markup.list": c["teal"],
                "markup.quote": c["pink"],
                "text": c["text"],
                "text.title": c["red"],
                "text.literal": c["green"],
                "text.uri": c["blue"],
                "text.reference": c["lavender"],
                "diff.plus": c["green"],
                "diff.minus": c["red"],
            },
        },
    }


def main():
    palette = json.loads(Path(sys.argv[1]).read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    for flavor in FLAVORS:
        text = json.dumps(theme(palette[flavor]), indent=2, ensure_ascii=False)
        (OUT / f"{flavor}.json").write_text(text + "\n")


main()
