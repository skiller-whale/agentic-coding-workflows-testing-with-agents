"""Whole runs of the command line: a bill file in, the shares out.

Each case is a pair of files in cases/: <name>.txt is the bill, and <name>.out is exactly what billsplit should print.
"""

from pathlib import Path

import pytest

from billsplit.cli import main

CASES = Path(__file__).parent / "cases"


@pytest.mark.parametrize("bill", sorted(CASES.glob("*.txt")), ids=lambda path: path.stem)
def test_case(bill, capsys):
    assert main([str(bill)]) == 0
    assert capsys.readouterr().out == bill.with_suffix(".out").read_text()


def test_a_problem_in_the_bill_is_reported_with_its_line_number(tmp_path, capsys):
    bill = tmp_path / "bill.txt"
    bill.write_text("people: Ann, Ben\n\nPizza  12.50  Dan\n")
    assert main([str(bill)]) == 1
    assert "line 3: 'Dan' isn't in the 'people:' line" in capsys.readouterr().err


def test_a_missing_file_is_reported(tmp_path, capsys):
    assert main([str(tmp_path / "nope.txt")]) == 1
    assert "can't read" in capsys.readouterr().err
