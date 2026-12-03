# Tests

The tests are unit tests, in `tests/unit`: one module at a time (`split_bill`, and reading and writing files).

## Which tests to run when

- While you're working on something, run the tests for the part you're changing, for example `uv run pytest tests/unit/test_split.py`.
- Before you finish, run them all: `uv run pytest`.

## Unit tests

Put the tests for `billsplit/<module>.py` in `tests/unit/test_<module>.py`.
