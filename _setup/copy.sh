#!/bin/sh
# Copies this repo's working tree (uncommitted changes included, ignored files left out) into a new git repo,
# for trying out or recording an exercise without touching this one:
#
#     _setup/copy.sh /tmp/try && /tmp/try/_setup/setup.sh exercise-1
set -e
DEST=${1:?usage: _setup/copy.sh <dest>}
SRC=$(cd "$(dirname "$0")/.." && pwd)
[ ! -e "$DEST" ] || { echo "$DEST already exists" >&2; exit 1; }
mkdir -p "$DEST"
cd "$SRC"
git ls-files -co --exclude-standard | while read -r f; do
  [ -e "$f" ] && mkdir -p "$DEST/$(dirname "$f")" && cp -p "$f" "$DEST/$f"
done
cd "$DEST"
git init -q && git add -A && git -c user.name=exercise -c user.email=exercise@example.invalid commit -q -m "Exercise repo"
