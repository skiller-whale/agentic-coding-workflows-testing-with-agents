import json
from pathlib import Path

from .models import Room, Booking

DATA_DIR = Path(__file__).parent / "data"
ROOMS_FILE = DATA_DIR / "rooms.json"
BOOKINGS_FILE = DATA_DIR / "bookings.json"


def _load(path):
    if not path.exists():
        return []
    with open(path) as f:
        return json.load(f)


def _save(path, items):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(items, f, indent=2)


def load_rooms():
    return [Room.from_dict(r) for r in _load(ROOMS_FILE)]


def save_rooms(rooms):
    _save(ROOMS_FILE, [r.to_dict() for r in rooms])


def load_bookings():
    return [Booking.from_dict(b) for b in _load(BOOKINGS_FILE)]


def save_bookings(bookings):
    _save(BOOKINGS_FILE, [b.to_dict() for b in bookings])


def next_id(items):
    return max((item.id for item in items), default=0) + 1
