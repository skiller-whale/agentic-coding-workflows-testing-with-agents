#!/bin/sh
# PreToolUse hook (for Edit and Write): don't let the agent edit anything in tests/.
#
# Exit code 2 blocks the tool call and shows stderr to the agent.
# This only covers the file tools: a shell command could still change the tests, which is what tests_unchanged.sh is for.
file=$(python3 -c 'import json, sys; print(json.load(sys.stdin).get("tool_input", {}).get("file_path", ""))')
case "$file" in
  */tests/* | tests/*)
    echo "You can't edit the tests. Make the code pass them as they are." >&2
    exit 2 ;;
esac
