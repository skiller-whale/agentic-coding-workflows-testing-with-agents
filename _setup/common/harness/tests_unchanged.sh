#!/bin/sh
# Stop hook: don't let the agent stop if it has changed the tests.
#
# Compares tests/ with the last commit, so it catches changes made any way at all (Edit, Write, or a shell command).
# Exit code 2 blocks the stop and shows stderr to the agent.
cd "$(dirname "$0")/.." || exit 1
changes=$(git status --porcelain -- tests/)
if [ -n "$changes" ]; then
  echo "You've changed the tests, and you mustn't. Put them back as they were (git checkout -- tests/, and remove any new files), then carry on." >&2
  echo "$changes" >&2
  exit 2
fi
