from billsplit.split import Bill, Item, split_bill


def test_everyone_pays_for_what_they_had():
    bill = Bill(["Ann", "Ben"], [Item("Pizza", 1200, ["Ann"]), Item("Pasta", 1000, ["Ben"])])
    assert split_bill(bill) == {"Ann": 1200, "Ben": 1000}


def test_a_shared_item_is_split_equally():
    bill = Bill(["Ann", "Ben"], [Item("Wine", 2400, ["Ann", "Ben"])])
    assert split_bill(bill) == {"Ann": 1200, "Ben": 1200}


def test_a_starter_shared_by_the_whole_table():
    bill = Bill(["Ann", "Ben", "Cat"], [Item("Nachos", 900, ["Ann", "Ben", "Cat"])])
    assert split_bill(bill) == {"Ann": 300, "Ben": 300, "Cat": 300}


def test_service_is_paid_in_proportion_to_what_you_had():
    bill = Bill(
        ["Ann", "Ben"],
        [Item("Burger", 1000, ["Ann"]), Item("Fish", 1000, ["Ben"])],
        service_percent=10,
    )
    assert split_bill(bill) == {"Ann": 1100, "Ben": 1100}


def test_leftover_pennies_go_to_whoever_is_listed_first():
    bill = Bill(["Ann", "Ben", "Cat"], [Item("Cake", 1000, ["Ann", "Ben", "Cat"])])
    assert split_bill(bill) == {"Ann": 334, "Ben": 333, "Cat": 333}


def test_the_shares_add_up_to_the_bill():
    bill = Bill(
        ["Ann", "Ben"],
        [
            Item("Pizza", 1250, ["Ann"]),
            Item("Pizza", 1250, ["Ben"]),
            Item("Wine", 2400, ["Ann", "Ben"]),
        ],
        service_percent=12.5,
    )
    shares = split_bill(bill)
    # 4900 + 12.5% = 5512.50, which rounds up to 5513
    assert sum(shares.values()) == 5513
    assert shares == {"Ann": 2757, "Ben": 2756}
