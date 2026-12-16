import pytest

from room_booking import booking, storage


@pytest.fixture(autouse=True)
def isolated_storage(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    monkeypatch.setattr(storage, "ROOMS_FILE", tmp_path / "rooms.json")
    monkeypatch.setattr(storage, "BOOKINGS_FILE", tmp_path / "bookings.json")
    yield


def test_add_and_list_rooms():
    booking.add_room("Oak", 4)
    booking.add_room("Pine", 8)
    rooms = booking.list_rooms()
    assert [r.name for r in rooms] == ["Oak", "Pine"]


def test_book_room_success():
    booking.add_room("Oak", 4)
    b = booking.book_room("Oak", "2026-01-05", "09:00", "10:00", "Alice")
    assert b.booked_by == "Alice"
    assert booking.list_bookings()[0].id == b.id


def test_book_room_unknown_room_raises():
    with pytest.raises(booking.RoomNotFoundError):
        booking.book_room("Nonexistent", "2026-01-05", "09:00", "10:00", "Alice")


def test_book_room_rejects_bad_time_range():
    booking.add_room("Oak", 4)
    with pytest.raises(ValueError):
        booking.book_room("Oak", "2026-01-05", "10:00", "09:00", "Alice")


def test_overlapping_booking_rejected():
    booking.add_room("Oak", 4)
    booking.book_room("Oak", "2026-01-05", "09:00", "10:00", "Alice")
    with pytest.raises(booking.BookingConflictError):
        booking.book_room("Oak", "2026-01-05", "09:30", "10:30", "Bob")


def test_adjacent_booking_allowed():
    booking.add_room("Oak", 4)
    booking.book_room("Oak", "2026-01-05", "09:00", "10:00", "Alice")
    b2 = booking.book_room("Oak", "2026-01-05", "10:00", "11:00", "Bob")
    assert b2.booked_by == "Bob"


def test_different_room_same_time_allowed():
    booking.add_room("Oak", 4)
    booking.add_room("Pine", 8)
    booking.book_room("Oak", "2026-01-05", "09:00", "10:00", "Alice")
    b2 = booking.book_room("Pine", "2026-01-05", "09:00", "10:00", "Bob")
    assert b2.booked_by == "Bob"


def test_cancel_booking():
    booking.add_room("Oak", 4)
    b = booking.book_room("Oak", "2026-01-05", "09:00", "10:00", "Alice")
    booking.cancel_booking(b.id)
    assert booking.list_bookings() == []


def test_cancel_unknown_booking_raises():
    with pytest.raises(booking.BookingNotFoundError):
        booking.cancel_booking(999)


def test_list_bookings_filters_by_room_and_date():
    booking.add_room("Oak", 4)
    booking.add_room("Pine", 8)
    booking.book_room("Oak", "2026-01-05", "09:00", "10:00", "Alice")
    booking.book_room("Pine", "2026-01-06", "09:00", "10:00", "Bob")

    assert len(booking.list_bookings(room_name="Oak")) == 1
    assert len(booking.list_bookings(date="2026-01-06")) == 1
    assert len(booking.list_bookings(room_name="Pine", date="2026-01-05")) == 0


def test_is_available():
    booking.add_room("Oak", 4)
    booking.book_room("Oak", "2026-01-05", "09:00", "10:00", "Alice")
    room = booking.find_room_by_name("Oak")
    assert booking.is_available(room.id, "2026-01-05", "10:00", "11:00") is True
    assert booking.is_available(room.id, "2026-01-05", "09:30", "09:45") is False
