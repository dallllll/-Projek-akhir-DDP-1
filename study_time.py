from datetime import datetime, timedelta, timezone

WIB = timezone(timedelta(hours=7))
MONTHS = ("Januari", "Februari", "Maret", "April", "Mei", "Juni",
          "Juli", "Agustus", "September", "Oktober", "November", "Desember")


def parse_schedule(value):
    if not isinstance(value, str) or "T" not in value and " " not in value:
        raise ValueError("Jadwal memerlukan tanggal dan jam.")
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is not None:
        dt = dt.astimezone(WIB).replace(tzinfo=None)
    return dt


def format_schedule(value):
    try:
        dt = parse_schedule(value)
    except (ValueError, TypeError, OverflowError):
        return "Jadwal tidak valid"
    return f"{dt.day} {MONTHS[dt.month - 1]} {dt.year}, {dt:%H:%M} WIB"


def schedule_input(value):
    try:
        return parse_schedule(value).isoformat(timespec="minutes")
    except (ValueError, TypeError, OverflowError):
        return ""


def validate_schedule(value, previous=None, now=None):
    dt = parse_schedule(value)
    now = now if now is not None else datetime.now(WIB)
    if now.tzinfo is not None:
        now = now.astimezone(WIB).replace(tzinfo=None)
    now = now.replace(second=0, microsecond=0)
    if dt < now:
        # Let owners update non-time details of old sessions.
        if previous is None or schedule_input(previous) != dt.isoformat(timespec="minutes"):
            raise ValueError("Jadwal tidak boleh berada di masa lalu.")
    return dt.isoformat(timespec="minutes")
