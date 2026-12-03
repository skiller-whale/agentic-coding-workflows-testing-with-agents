# Tests

The tests come in two layers.

| Layer  | Folder       | What it tests                                                          |
| ------ | ------------ | ---------------------------------------------------------------------- |
| Unit   | `tests/unit` | One module at a time: `split_bill`, and reading and writing files.     |
| CLI    | `tests/cli`  | Whole runs of `billsplit`: a bill file in, exactly what it prints out. |

## Which tests to run when

- While you're working on something, run the tests for the part you're changing, for example `uv run pytest tests/unit/test_split.py`.
- Before you finish, run them all: `uv run pytest`.

## Unit tests

Put the tests for `billsplit/<module>.py` in `tests/unit/test_<module>.py`.

## CLI tests

Each case in `tests/cli/cases/` is a pair of files: `<name>.txt` is a bill, and `<name>.out` is exactly what `billsplit` should print for it.
To add a case, add both files; `tests/cli/test_cli.py` picks it up automatically.
