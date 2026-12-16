import argparse
import sys

from . import booking


def cmd_add_room(args):
    room = booking.add_room(args.name, args.capacity)
    print(f"Added room '{room.name}' (id={room.id}, capacity={room.capacity})")


def cmd_list_rooms(args):
    rooms = booking.list_rooms()
    if not rooms:
        print("No rooms yet.")
        return
    for room in rooms:
        print(f"[{room.id}] {room.name} (capacity {room.capacity})")


def cmd_book(args):
    b = booking.book_room(args.room, args.date, args.start, args.end, args.name)
    print(f"Booked '{args.room}' on {b.date} {b.start_time}-{b.end_time} for {b.booked_by} (booking id={b.id})")


def cmd_cancel(args):
    booking.cancel_booking(args.booking_id)
    print(f"Cancelled booking {args.booking_id}")


def cmd_bookings(args):
    bookings = booking.list_bookings(room_name=args.room, date=args.date)
    if not bookings:
        print("No bookings found.")
        return
    rooms_by_id = {r.id: r.name for r in booking.list_rooms()}
    for b in bookings:
        room_name = rooms_by_id.get(b.room_id, f"room#{b.room_id}")
        print(f"[{b.id}] {room_name} {b.date} {b.start_time}-{b.end_time} ({b.booked_by})")


def cmd_availability(args):
    room = booking.find_room_by_name(args.room)
    if room is None:
        raise booking.RoomNotFoundError(f"No room named '{args.room}'")
    available = booking.is_available(room.id, args.date, args.start, args.end)
    status = "available" if available else "NOT available"
    print(f"Room '{args.room}' is {status} on {args.date} {args.start}-{args.end}")


def build_parser():
    parser = argparse.ArgumentParser(prog="room-booking", description="Basic CLI room booking system")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p = subparsers.add_parser("add-room", help="Add a new room")
    p.add_argument("name")
    p.add_argument("capacity", type=int)
    p.set_defaults(func=cmd_add_room)

    p = subparsers.add_parser("list-rooms", help="List all rooms")
    p.set_defaults(func=cmd_list_rooms)

    p = subparsers.add_parser("book", help="Book a room")
    p.add_argument("room")
    p.add_argument("date", help="YYYY-MM-DD")
    p.add_argument("start", help="HH:MM")
    p.add_argument("end", help="HH:MM")
    p.add_argument("name", help="Name of the person booking")
    p.set_defaults(func=cmd_book)

    p = subparsers.add_parser("cancel", help="Cancel a booking by id")
    p.add_argument("booking_id", type=int)
    p.set_defaults(func=cmd_cancel)

    p = subparsers.add_parser("bookings", help="List bookings")
    p.add_argument("--room", default=None)
    p.add_argument("--date", default=None, help="YYYY-MM-DD")
    p.set_defaults(func=cmd_bookings)

    p = subparsers.add_parser("availability", help="Check room availability")
    p.add_argument("room")
    p.add_argument("date", help="YYYY-MM-DD")
    p.add_argument("start", help="HH:MM")
    p.add_argument("end", help="HH:MM")
    p.set_defaults(func=cmd_availability)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)
    except (
        booking.RoomNotFoundError,
        booking.BookingNotFoundError,
        booking.BookingConflictError,
        ValueError,
    ) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
