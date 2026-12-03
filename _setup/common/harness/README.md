# Harness

Small, readable guard scripts, one idea per script.
They're wired up as hooks: in a subagent's frontmatter (see `.claude/agents/`), or in `.claude/settings.json`.

| Script               | Hook                         | What it does                                                     |
| -------------------- | ---------------------------- | ---------------------------------------------------------------- |
| `tests_pass.sh`      | `Stop`                       | Won't let the agent stop until the tests pass.                   |
| `tests_unchanged.sh` | `Stop`                       | Won't let the agent stop if it has changed anything in `tests/`. |
| `protect_tests.sh`   | `PreToolUse` (`Edit\|Write`) | Blocks edits to files in `tests/`.                               |

A `Stop` hook in a subagent's frontmatter runs when that subagent finishes (Claude Code turns it into `SubagentStop`).
