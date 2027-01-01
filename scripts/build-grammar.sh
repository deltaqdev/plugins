#!/usr/bin/env bash
# Build the wasm grammars a plugin's plugin.toml pins, and write their hashes.

set -euo pipefail

# The CLI that builds them. Rexa runs tree-sitter 0.25, which loads grammars of
# language version 13 to 15.
TREE_SITTER_CLI="tree-sitter-cli@0.26.13"

# TREE_SITTER names a CLI of that version already on disk.
cli() {
  if [ -n "${TREE_SITTER:-}" ]; then
    "$TREE_SITTER" "$@"
  else
    npx --yes "$TREE_SITTER_CLI" "$@"
  fi
}

die() {
  echo "build-grammar: $*" >&2
  exit 1
}

[ $# -eq 1 ] || die "usage: scripts/build-grammar.sh plugins/<name>"
plugin="$1"
[ -f "$plugin/plugin.toml" ] || die "$plugin has no plugin.toml"

# One line for each [[grammar]]: name, path, repository, rev.
pinned() {
  python3 - "$plugin/plugin.toml" <<'PY'
import sys
import tomllib

with open(sys.argv[1], "rb") as file:
    for grammar in tomllib.load(file).get("grammar", []):
        print(*(grammar[key] for key in ("name", "path", "repository", "rev")))
PY
}

write_hash() {
  python3 - "$plugin/plugin.toml" "$1" "$2" <<'PY'
import re
import sys

path, name, sha256 = sys.argv[1:]
text = open(path).read()
section = re.compile(
    r'(\[\[grammar\]\]\nname = "' + re.escape(name) + r'"\n(?:(?!\[).*\n)*?sha256 = ")[^"]*'
)
text, count = section.subn(lambda found: found.group(1) + sha256, text)
if count != 1:
    sys.exit(f"build-grammar: no sha256 line for {name}")
open(path, "w").write(text)
PY
}

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

pinned | while read -r name path repository rev; do
  echo "==> $name from $repository at $rev"
  source="$work/$name"
  mkdir -p "$source"
  curl -fsSL "$repository/archive/$rev.tar.gz" | tar xz --strip-components 1 -C "$source"
  # A repository with several grammars holds each in a folder of its name.
  for folder in "$source/dialects/$name" "$source/$name" "$source/tree-sitter-$name"; do
    if [ -f "$folder/grammar.js" ]; then
      source="$folder"
      break
    fi
  done
  # The CLI refuses a grammar whose tree-sitter.json lists none.
  printf '{"grammars":[{"name":"%s","scope":"source.%s","path":"."}],"metadata":{"version":"0.0.0","license":"see repository","description":"%s","links":{"repository":"%s"}}}' \
    "$name" "$name" "$name" "$repository" > "$source/tree-sitter.json"
  mkdir -p "$(dirname "$plugin/$path")"
  if [ ! -f "$source/src/parser.c" ]; then
    (cd "$source" && cli generate --js-runtime native < /dev/null)
  fi
  cli build --wasm -o "$PWD/$plugin/$path" "$source" < /dev/null
  sha256="$(shasum -a 256 "$plugin/$path" | cut -d' ' -f1)"
  write_hash "$name" "$sha256"
  echo "    $path $sha256"
done
