from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import database
from dashboard import get_dashboard


def run_tests():
    now = datetime(2030, 1, 10, 10, 0)
    with TemporaryDirectory() as temp, patch.object(
        database, "DB_PATH", Path(temp) / "test.db"
    ):
        database.init_db()
        conn = database.get_db()
        try:
            conn.executemany("INSERT INTO users(id, username) VALUES (?, ?)",
                             [(1, "test-a"), (2, "test-b"), (3, "test-c")])
            conn.executemany("""
                INSERT INTO study_sessions
                    (id, creator_id, course, schedule, mode, location, capacity, status)
                VALUES (?, ?, ?, ?, 'Online', 'Online', ?, ?)
            """, [
                (1, 1, "Own future", "2030-01-11T12:00", 5, "Open"),
                (2, 2, "Joined future", "2030-01-10T11:00", 5, "Open"),
                (3, 2, "Available future", "2030-01-12T13:00", 5, "Open"),
                (4, 3, "Full future", "2030-01-12T14:00", 2, "Open"),
                (5, 3, "Closed future", "2030-01-12T15:00", 5, "Closed"),
                (6, 3, "Past other", "2030-01-09T15:00", 5, "Open"),
                (7, 1, "Own past", "2030-01-01T11:00", 5, "Open"),
                (8, 2, "Joined closed", "2030-01-13T15:00", 5, "Closed"),
            ])
            conn.executemany("INSERT INTO participants VALUES (?, ?)", [
                (1,1), (2,2), (2,1), (3,2), (4,3), (4,2),
                (5,3), (6,3), (7,1), (8,2), (8,1)
            ])
            conn.commit()
        finally:
            conn.close()

        stats = get_dashboard(1, now)
        assert stats["available"] == 1
        print("[PASS] Available Sessions (not full, closed, past or already joined)")
        assert stats["created"] == 2 and stats["joined"] == 2
        print("[PASS] Created and Joined Counts")
        assert stats["upcoming_count"] == 3
        assert [s["id"] for s in stats["upcoming"]] == [2, 1, 8]
        assert stats["upcoming"][2]["status"] == "Closed"
        print("[PASS] Upcoming order and closed registration")
        assert stats["upcoming"][0]["day"] == "10"
        assert stats["upcoming"][0]["time"] == "11:00"
        assert get_dashboard(1, datetime(2030, 1, 10, 3, tzinfo=timezone.utc)) == stats
        print("[PASS] WIB time calculation")
        other = get_dashboard(3, now)
        assert other["created"] == 3 and other["joined"] == 0
        assert {s["id"] for s in other["upcoming"]} == {4,5}
        print("[PASS] Personal dashboard isolation")
        empty = get_dashboard(999, now)
        assert empty["created"] == empty["joined"] == empty["upcoming_count"] == 0
        assert empty["upcoming"] == []
        print("[PASS] Empty personal dashboard")

    print("\nSEMUA 6 TEST DASHBOARD BERHASIL!")


if __name__ == "__main__":
    run_tests()
