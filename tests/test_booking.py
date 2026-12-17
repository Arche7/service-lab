from pathlib import Path
import unittest
from booking import Decision, check, connect

SQL = Path(__file__).resolve().parents[1] / "sql"


class BookingTest(unittest.TestCase):
    def setUp(self):
        self.db = connect()
        self.addCleanup(self.db.close)

    def test_intervals(self):
        for start, duration, reason in [
            (510, 30, "hours"), (540, 30, "available"), (600, 60, "available"),
            (630, 60, "busy"), (660, 30, "busy"), (720, 60, "available"),
            (750, 60, "lunch"), (780, 30, "lunch"), (840, 30, "available"),
            (870, 120, "busy"), (1020, 60, "available"), (1050, 60, "hours")
        ]:
            with self.subTest(start=start, duration=duration):
                result = check(self.db, dict(master=1, start=start, duration=duration))
                self.assertEqual(result, Decision(200 if reason == "available" else 409, reason))

    def test_input(self):
        for payload in [{}, None, [], dict(master=True, start=540, duration=30),
                        dict(master=1, start=555, duration=30), dict(master=1, start=540, duration=0)]:
            with self.subTest(payload=payload):
                self.assertEqual(check(self.db, payload).status, 400)

    def test_load(self):
        rows = self.db.execute((SQL / 'load.sql').read_text()).fetchall()
        self.assertEqual(rows, [('A', 2, 90, 18.75, 1), ('B', 1, 60, 12.5, 2), ('C', 0, 0, 0, 3)])

    def test_conflict_pairs(self):
        sql = (SQL / 'conflicts.sql').read_text()
        self.assertEqual(self.db.execute(sql).fetchall(), [])
        self.db.execute("INSERT INTO bookings VALUES(4,1,630,690)")
        self.assertEqual(self.db.execute(sql).fetchall(), [(1, 1, 4)])
