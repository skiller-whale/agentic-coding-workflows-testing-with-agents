import pytest

from billsplit.billfile import BillFileError, format_shares, parse_bill
from billsplit.split import Bill, Item


def test_a_bill_with_people_service_and_items():
    text = "people: Ann, Ben\nservice: 12.5%\n\nPizza  12.50  Ann\nWine  24.00  Ann, Ben\n"
    assert parse_bill(text) == Bill(
        ["Ann", "Ben"],
        [Item("Pizza", 1250, ["Ann"]), Item("Wine", 2400, ["Ann", "Ben"])],
        12.5,
    )


def test_service_is_optional_and_defaults_to_zero():
    assert parse_bill("people: Ann\nPizza  12.50  Ann\n").service_percent == 0


def test_the_percent_sign_is_optional():
    assert parse_bill("people: Ann\nservice: 10\n").service_percent == 10


def test_prices_can_be_whole_pounds():
    assert parse_bill("people: Ann\nPizza  12  Ann\n").items[0].price == 1200


def test_item_names_can_have_spaces_and_numbers():
    item = parse_bill("people: Ann\n7 Up  2.50  Ann\n").items[0]
    assert (item.name, item.price) == ("7 Up", 250)


def test_everyone_means_the_whole_table_in_order():
    item = parse_bill("people: Ann, Ben, Cat\nNachos  9.00  everyone\n").items[0]
    assert item.shared_by == ["Ann", "Ben", "Cat"]


def test_comments_and_blank_lines_are_ignored():
    text = "# Friday\npeople: Ann\n\nPizza  12.50  Ann  # with extra cheese\n"
    assert parse_bill(text).items == [Item("Pizza", 1250, ["Ann"])]


@pytest.mark.parametrize(
    "text, message",
    [
        ("Pizza  12.50  Ann\n", "line 1: items have to come after the 'people:' line"),
        ("people: Ann\nPizza  12.50  Dan\n", "line 2: 'Dan' isn't in the 'people:' line"),
        ("people: Ann\nPizza  12.5  Ann\n", "line 2: can't read this item"),
        ("people: Ann\nservice: lots\n", "line 2: can't read the service charge"),
        ("people:\n", "line 1: no names after 'people:'"),
        ("# nothing here\n", "there's no 'people:' line"),
    ],
)
def test_problems_are_reported_with_their_line_numbers(text, message):
    with pytest.raises(BillFileError, match=message):
        parse_bill(text)


def test_shares_are_printed_in_pounds_with_a_total():
    assert format_shares({"Ann": 3094, "Ben": 5, "Cat": 0}) == (
        "Ann    £30.94\n"
        "Ben     £0.05\n"
        "Cat     £0.00\n"
        "Total  £30.99\n"
    )
