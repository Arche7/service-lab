"""One workshop, one day. Times are local minutes since midnight."""
from dataclasses import dataclass
import sqlite3

OPEN, CLOSE = 9 * 60, 18 * 60
LUNCH = (13 * 60, 14 * 60)
STEP = 30


@dataclass(frozen=True)
class Decision:
    status: int
    reason: str


def overlaps(start: int, end: int, other_start: int, other_end: int) -> bool:
    # Half-open intervals: a job can start as soon as the previous one ends.
    return start < other_end and other_start < end


def connect(*, same_thread: bool = True) -> sqlite3.Connection:
    db = sqlite3.connect(":memory:", check_same_thread=same_thread)
    db.executescript("""
        PRAGMA foreign_keys = ON;
        CREATE TABLE masters(id INTEGER PRIMARY KEY, name TEXT NOT NULL);
        CREATE TABLE bookings(
          id INTEGER PRIMARY KEY, master INTEGER NOT NULL REFERENCES masters(id),
          start INTEGER NOT NULL, finish INTEGER NOT NULL CHECK (finish > start)
        );
        INSERT INTO masters VALUES (1,'A'), (2,'B'), (3,'C');
        INSERT INTO bookings(master, start, finish) VALUES
          (1,660,720), (1,900,930), (2,600,660);
    """)
    return db


def check(db: sqlite3.Connection, payload: object) -> Decision:
    if not isinstance(payload, dict) or set(payload) != {"master", "start", "duration"}:
        return Decision(400, "fields")
    master, start, duration = (payload[k] for k in ("master", "start", "duration"))
    if any(type(n) is not int for n in (master, start, duration)):
        return Decision(400, "type")
    if duration not in (30, 60, 90, 120) or start % STEP:
        return Decision(400, "step")
    if not 1 <= master <= 3:
        return Decision(404, "master")
    end = start + duration
    if start < OPEN or end > CLOSE:
        return Decision(409, "hours")
    if overlaps(start, end, *LUNCH):
        return Decision(409, "lunch")
    busy = db.execute("SELECT start, finish FROM bookings WHERE master = ?", (master,))
    if any(overlaps(start, end, a, b) for a, b in busy):
        return Decision(409, "busy")
    return Decision(200, "available")
