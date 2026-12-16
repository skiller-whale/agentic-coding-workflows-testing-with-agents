from datetime import datetime

from . import storage
from .models import Room, Booking


class RoomNotFoundError(Exception):
    pass


class BookingNotFoundError(Exception):
    pass


class BookingConflictError(Exception):
    pass


def _parse_time(value):
    return datetime.strptime(value, "%H:%M")


def _times_overlap(start_a, end_a, start_b, end_b):
    return _parse_time(start_a) < _parse_time(end_b) and _parse_time(start_b) < _parse_time(end_a)


def add_room(name, capacity):
    rooms = storage.load_rooms()
    room = Room(id=storage.next_id(rooms), name=name, capacity=capacity)
    rooms.append(room)
    storage.save_rooms(rooms)
    return room


def list_rooms():
    return storage.load_rooms()


def find_room_by_name(name):
    for room in storage.load_rooms():
        if room.name.lower() == name.lower():
            return room
    return None


def list_bookings(room_name=None, date=None):
    bookings = storage.load_bookings()
    if room_name is not None:
        room = find_room_by_name(room_name)
        if room is None:
            raise RoomNotFoundError(f"No room named '{room_name}'")
        bookings = [b for b in bookings if b.room_id == room.id]
    if date is not None:
        bookings = [b for b in bookings if b.date == date]
    return bookings


def is_available(room_id, date, start_time, end_time, ignore_booking_id=None):
    for booking in storage.load_bookings():
        if booking.room_id != room_id or booking.date != date:
            continue
        if ignore_booking_id is not None and booking.id == ignore_booking_id:
            continue
        if _times_overlap(start_time, end_time, booking.start_time, booking.end_time):
            return False
    return True


def book_room(room_name, date, start_time, end_time, booked_by):
    if _parse_time(start_time) >= _parse_time(end_time):
        raise ValueError("start_time must be before end_time")

    room = find_room_by_name(room_name)
    if room is None:
        raise RoomNotFoundError(f"No room named '{room_name}'")

    if not is_available(room.id, date, start_time, end_time):
        raise BookingConflictError(
            f"Room '{room_name}' is already booked on {date} during that time"
        )

    bookings = storage.load_bookings()
    booking = Booking(
        id=storage.next_id(bookings),
        room_id=room.id,
        date=date,
        start_time=start_time,
        end_time=end_time,
        booked_by=booked_by,
    )
    bookings.append(booking)
    storage.save_bookings(bookings)
    return booking


def cancel_booking(booking_id):
    bookings = storage.load_bookings()
    remaining = [b for b in bookings if b.id != booking_id]
    if len(remaining) == len(bookings):
        raise BookingNotFoundError(f"No booking with id {booking_id}")
    storage.save_bookings(remaining)
