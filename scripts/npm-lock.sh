#!/usr/bin/env bash
# Write the deno.lock of an npm server from servers/<server>/package.json.

set -euo pipefail

die() {
  echo "npm-lock: $*" >&2
  exit 1
}

[ $# -eq 2 ] || die "usage: scripts/npm-lock.sh plugins/<name> <server>"
folder="$1/servers/$2"
[ -f "$folder/package.json" ] || die "$folder has no package.json"
deno="${REXA_DENO:-deno}"

# A range would let a later lock differ from what was tried.
python3 - "$folder/package.json" <<'PY'
import json
import re
import sys

package = json.load(open(sys.argv[1]))
for name, version in package.get("dependencies", {}).items():
    if not re.fullmatch(r"\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?", version):
        sys.exit(f"npm-lock: {name} is not pinned to one version: {version}")
PY

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cp "$folder/package.json" "$work/"
printf '{"nodeModulesDir":"manual"}\n' > "$work/deno.json"
(cd "$work" && DENO_DIR="$work/.deno" DENO_NO_UPDATE_CHECK=1 "$deno" install)

# What Rexa refuses: a package without a hash, or one from outside npm.
python3 - "$work/deno.lock" <<'PY'
import json
import sys

lock = json.load(open(sys.argv[1]))
if lock.get("jsr") or lock.get("remote"):
    sys.exit("npm-lock: the lock has jsr or remote entries")
bare = [name for name, entry in lock.get("npm", {}).items() if not entry.get("integrity")]
if bare:
    sys.exit(f"npm-lock: no integrity for {', '.join(bare)}")
PY

cp "$work/deno.lock" "$folder/deno.lock"
echo "$folder/deno.lock"
