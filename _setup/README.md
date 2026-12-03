# Setting up an exercise

The repo starts as a frame with no app in it: this folder, `_replay/`, `pyproject.toml` and `uv.lock`. Each exercise's code is put in place by one command, run from anywhere:

```sh
_setup/setup.sh exercise-1
```

It deletes everything in the repo root apart from the frame (and `.git`, `.venv`, and the hosted environment's `attendance_id`, `.curriculumconfig` and `.chat_history/`), copies in everything in `common/`, then everything in the exercise's own folder, which overwrites the shared files where both have one. Exercise 3 builds on exercise 2, so it gets `exercise-2/` before its own folder (see `LAYERS` in `setup.sh`). Then it runs `uv sync` and commits, so that `git diff` shows only what happens during the exercise. So it gets to an exercise's starting state from any state, in any order, and learners stay in the same folder throughout. Anything they made in the root (a bill file to try, say) goes.

| Folder        | What's in it                                                                                     |
| ------------- | ------------------------------------------------------------------------------------------------ |
| `common/`     | Everything the exercises share: the app (apart from `split.py`), the unit tests, the harness scripts, the agents and the `loophole` skill. |
| `exercise-1/` | `split_bill` left to implement, and the sneaky `implement` skill.                                  |
| `exercise-2/` | A correct `split_bill`, the CLI tests, a `tests/README.md` that covers them, and settings with the `tests_pass` Stop hook and a deny on editing `.claude/`. |
| `exercise-3/` | Exercise 2's files, plus four proposed CLI cases for the birthday treat (`tests/cli/cases/birthday*`), for learners to review. Two are deliberately wrong (see the module's instructor notes). There's no recording: nothing runs. |

## Trying an exercise out, or recording it

`setup.sh` deletes files and commits, so don't run it in the repo you're developing in.
`copy.sh` copies the working tree (uncommitted changes included) into a fresh repo, to set up there instead:

```sh
_setup/copy.sh /tmp/try && /tmp/try/_setup/setup.sh exercise-1
```

A replay only works if the files the recorded run reads and edits are exactly as they were when it was recorded. So once an exercise is recorded, change its files (and the shared ones it uses) only with care, and replay it again afterwards.
