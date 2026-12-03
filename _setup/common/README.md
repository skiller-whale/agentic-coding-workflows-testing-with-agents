# Bill Splitter

Works out who owes what after a meal out.

## The rules

- Each item's price is split equally between the people who shared it.
- The service charge is a percentage of the bill.
  Each person pays service in proportion to what they ate and drank.
- Everyone pays a whole number of pence, and the shares add up to exactly the bill total (the items plus service, rounded to the nearest penny, with halves rounding up).
  Any leftover pennies go one each to people in the order they're listed.

## Bill files

A bill is a text file, like this:

```
people: Ann, Ben, Cat
service: 12.5%

Pizza     12.50  Ann
Wine      24.00  Ann, Ben
Nachos     9.00  everyone
```

- `people:` lists everyone at the table, separated by commas.
  It has to come before the items.
- `service:` is the service charge, as a percentage (the `%` is optional).
  Leave it out if there's no service charge.
- Every other line is an item: its name, its price in pounds (`12.50`, or `12` for whole pounds), and who shared it.
  "Who shared it" is a list of names from the `people:` line, separated by commas, or `everyone` for the whole table.
- Blank lines are ignored, and so is anything after a `#`.

The output lists what each person pays, in the order of the `people:` line, then the total.

## Running it

- `uv run billsplit <bill file>` - split a bill.
- `uv run pytest` - run the tests (see `tests/README.md`).
