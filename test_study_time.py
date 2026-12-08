from datetime import datetime, timezone
from study_time import format_schedule, schedule_input, validate_schedule


def run_tests():
    assert format_schedule("2026-12-08T00:57") == "8 Desember 2026, 00:57 WIB"
    assert format_schedule("2026-12-08 00:57:00") == "8 Desember 2026, 00:57 WIB"
    print("[PASS] Indonesian Schedule Format")
    assert format_schedule("2026-12-07T17:57:00+00:00") == "8 Desember 2026, 00:57 WIB"
    print("[PASS] WIB Conversion and Date Rollover")
    assert schedule_input("2026-12-07T17:57:00Z") == "2026-12-08T00:57"
    print("[PASS] Edit Input Format")
    assert format_schedule("invalid") == "Jadwal tidak valid"
    assert schedule_input(None) == ""
    print("[PASS] Invalid Legacy Schedule")
    now = datetime(2026, 12, 7, 17, 57, tzinfo=timezone.utc)
    assert validate_schedule("2026-12-08T01:00", now=now) == "2026-12-08T01:00"
    assert validate_schedule("2026-12-07T18:00:00Z", now=now) == "2026-12-08T01:00"
    print("[PASS] Future Schedule")
    for bad in ["2026-12-08T00:56", "2026-12-08", "bad"]:
        try:
            validate_schedule(bad, now=now)
        except ValueError:
            pass
        else:
            raise AssertionError(bad)
    print("[PASS] Reject Invalid and Past Schedules")
    assert validate_schedule("2026-12-08T00:56",
                             previous="2026-12-08 00:56:00", now=now) == "2026-12-08T00:56"
    print("[PASS] Preserve Unchanged Historic Schedule")
    print("SEMUA 7 TEST STUDY TIME BERHASIL!")


if __name__ == "__main__":
    run_tests()
