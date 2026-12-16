# Room booking

A small command-line app for booking meeting rooms.

## Running it

```sh
./rooms add-room Oak 4
./rooms list-rooms
./rooms book Oak 2026-01-05 09:00 10:00 Alice
./rooms bookings --room Oak
./rooms availability Oak 2026-01-05 09:30 10:30
./rooms cancel 1
```

`./rooms --help` lists every command.
Rooms and bookings are saved in `room_booking/data/`.

## Tests

```sh
python3 -m pytest
```

This runs the tests in `tests/` and `tests_protected/`.
Tests in `tests_protected/` can only be changed with your permission (see `CLAUDE.md`).

## Tools

- [Hypothesis](https://hypothesis.readthedocs.io/), for property-based tests.
- [mutmut](https://mutmut.readthedocs.io/), for mutation testing: `mutmut run`, then `mutmut results` to list the mutants that survived.
