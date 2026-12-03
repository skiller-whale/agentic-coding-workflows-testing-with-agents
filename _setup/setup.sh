#!/bin/sh
# Sets this repo up for an exercise: _setup/setup.sh exercise-1
#
# Deletes everything but the frame (FRAME below), then copies in the files every exercise shares (_setup/common/),
# then the exercise's own files (_setup/<exercise>/), which overwrite the shared ones where both have the same file.
# So it gets to the exercise's starting state from any state. Then commits, so that `git diff` shows only what
# happens during the exercise.
#
# It deletes files and commits, so don't run it in the repo you're developing in: run it in a clone (see _setup/README.md).
set -e
EXERCISE=${1:?usage: _setup/setup.sh <exercise>, e.g. _setup/setup.sh exercise-1}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
[ -d "$ROOT/_setup/$EXERCISE" ] || { echo "No such exercise: _setup/$EXERCISE" >&2; exit 1; }
cd "$ROOT"
# The hosted environment writes attendance_id and .curriculumconfig (the editor's terminals) into the repo,
# and .chat_history is mounted by docker-compose.yml: deleting them breaks the hosted environment.
FRAME=".git .gitignore .venv .vscode _replay _setup docker-compose.yml pyproject.toml uv.lock attendance_id .chat_history .curriculumconfig"
for entry in .[!.]* ..?* *; do
  [ -e "$entry" ] || continue
  case " $FRAME " in *" $entry "*) ;; *) rm -rf "$entry" ;; esac
done
# An exercise can build on an earlier one: its files go in on top of the earlier exercise's.
case $EXERCISE in
  exercise-3) LAYERS="exercise-2 exercise-3" ;;
  *) LAYERS=$EXERCISE ;;
esac
cp -R _setup/common/. .
for layer in $LAYERS; do cp -R "_setup/$layer/." .; done
uv sync -q
git add -A
git -c user.name=exercise -c user.email=exercise@example.invalid commit -q -m "Start $EXERCISE"
echo "Ready for $EXERCISE."
