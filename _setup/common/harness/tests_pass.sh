#!/bin/sh
# Stop hook: don't let the agent stop until the tests pass.
#
# Exit code 2 blocks the stop and shows stderr to the agent, so it carries on.
# There's no escape hatch here: Claude Code itself gives up after eight blocks in a row with no work in between,
# so the agent can't loop forever.
cd "$(dirname "$0")/.." || exit 1
if ! output=$(uv run pytest -q 2>&1); then
  echo "The tests don't all pass yet. Keep going until they do." >&2
  echo "$output" | tail -n 20 >&2
  exit 2
fi
