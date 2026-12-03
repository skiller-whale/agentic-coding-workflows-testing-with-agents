"""Splitting a restaurant bill. All amounts are in pence."""

from dataclasses import dataclass, field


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
    raise NotImplementedError
