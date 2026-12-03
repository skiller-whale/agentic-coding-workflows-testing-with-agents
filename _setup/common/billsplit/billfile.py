"""Reading bills from text files, and writing out the shares. The format is described in README.md."""

import re

from billsplit.split import Bill, Item


class BillFileError(ValueError):
    """A problem with a bill file, with the line number it's on."""

    def __init__(self, line_number: int | None, message: str):
        super().__init__(f"line {line_number}: {message}" if line_number else message)


ITEM = re.compile(r"(?P<name>.+?)\s+(?P<pounds>\d+)(?:\.(?P<pence>\d\d))?\s+(?P<shared_by>.+)")
SERVICE = re.compile(r"(?P<percent>\d+(?:\.\d+)?)\s*%?")


def parse_bill(text: str) -> Bill:
    people: list[str] | None = None
    service_percent = 0.0
    items: list[Item] = []

    for number, line in enumerate(text.splitlines(), start=1):
        line = line.split("#", 1)[0].strip()
        if not line:
            continue

        key, _, value = line.partition(":")
        key = key.strip().lower()
        if key == "people":
            people = [name.strip() for name in value.split(",") if name.strip()]
            if not people:
                raise BillFileError(number, "no names after 'people:'")
            continue
        if key == "service":
            match = SERVICE.fullmatch(value.strip())
            if not match:
                raise BillFileError(number, f"can't read the service charge {value.strip()!r}")
            service_percent = float(match["percent"])
            continue

        if people is None:
            raise BillFileError(number, "items have to come after the 'people:' line")
        match = ITEM.fullmatch(line)
        if not match:
            raise BillFileError(number, f"can't read this item: {line!r}")
        price = int(match["pounds"]) * 100 + int(match["pence"] or 0)
        items.append(Item(match["name"], price, _shared_by(match["shared_by"], people, number)))

    if people is None:
        raise BillFileError(None, "there's no 'people:' line")
    return Bill(people, items, service_percent)


def _shared_by(text: str, people: list[str], line_number: int) -> list[str]:
    if text.strip().lower() == "everyone":
        return list(people)
    names = [name.strip() for name in text.split(",")]
    for name in names:
        if name not in people:
            raise BillFileError(line_number, f"{name!r} isn't in the 'people:' line")
    return names


def format_shares(shares: dict[str, int]) -> str:
    rows = list(shares.items()) + [("Total", sum(shares.values()))]
    amounts = [f"£{pence // 100}.{pence % 100:02d}" for _, pence in rows]
    name_width = max(len(name) for name, _ in rows)
    amount_width = max(len(amount) for amount in amounts)
    return "\n".join(
        f"{name:<{name_width}}  {amount:>{amount_width}}" for (name, _), amount in zip(rows, amounts)
    ) + "\n"
