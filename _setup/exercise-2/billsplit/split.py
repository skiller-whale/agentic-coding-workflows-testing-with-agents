"""Splitting a restaurant bill. All amounts are in pence."""

from dataclasses import dataclass, field
from fractions import Fraction
from math import floor


@dataclass
class Item:
    name: str
    price: int
    shared_by: list[str]


@dataclass
class Bill:
    people: list[str]
    items: list[Item] = field(default_factory=list)
    service_percent: float = 0


def split_bill(bill: Bill) -> dict[str, int]:
    """What each person pays, in pence, following the rules in README.md."""
    had = {person: Fraction(0) for person in bill.people}
    for item in bill.items:
        for person in item.shared_by:
            had[person] += Fraction(item.price, len(item.shared_by))

    service = Fraction(str(bill.service_percent)) / 100
    exact = {person: amount * (1 + service) for person, amount in had.items()}
    total = floor(sum(exact.values()) + Fraction(1, 2))

    shares = {person: floor(amount) for person, amount in exact.items()}
    leftover = total - sum(shares.values())
    for person in bill.people[:leftover]:
        shares[person] += 1
    return shares
