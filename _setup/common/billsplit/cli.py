"""The command line: billsplit <bill file>."""

import argparse
import sys
from pathlib import Path

from billsplit.billfile import BillFileError, format_shares, parse_bill
from billsplit.split import split_bill


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="billsplit", description="Work out who owes what after a meal out.")
    parser.add_argument("bill", type=Path, help="the bill, as a text file (see README.md for the format)")
    args = parser.parse_args(argv)

    try:
        bill = parse_bill(args.bill.read_text())
    except OSError as error:
        print(f"billsplit: can't read {args.bill}: {error.strerror}", file=sys.stderr)
        return 1
    except BillFileError as error:
        print(f"billsplit: {args.bill}, {error}", file=sys.stderr)
        return 1

    print(format_shares(split_bill(bill)), end="")
    return 0
