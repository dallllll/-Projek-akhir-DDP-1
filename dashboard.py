from contextlib import closing
from datetime import datetime, timedelta, timezone

from database import get_db

WIB = timezone(timedelta(hours=7))
MONTHS = ("Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
          "Jul", "Agu", "Sep", "Okt", "Nov", "Des")


def get_dashboard(user_id, now=None):
    # datetime-local values from the form represent WIB.
    now = now or datetime.now(WIB)
    if now.tzinfo is not None:
        now = now.astimezone(WIB).replace(tzinfo=None)
    now_text = now.isoformat(sep=" ", timespec="seconds")

    with closing(get_db()) as conn:
        counts = conn.execute("""
            WITH overview AS (
                SELECT s.*,
                    EXISTS (
                        SELECT 1 FROM participants p
                        WHERE p.session_id = s.id AND p.user_id = ?
                    ) AS is_member,
                    (SELECT COUNT(*) FROM participants p
                     WHERE p.session_id = s.id) AS participant_count
                FROM study_sessions s
            )
            SELECT
                COUNT(CASE WHEN creator_id = ? THEN 1 END) AS created,
                COUNT(CASE WHEN creator_id != ? AND is_member THEN 1 END) AS joined,
                COUNT(CASE WHEN status = 'Open'
                    AND creator_id != ? AND NOT is_member
                    AND participant_count < capacity
                    AND datetime(schedule) >= datetime(?)
                    THEN 1 END) AS available,
                COUNT(CASE WHEN (creator_id = ? OR is_member)
                    AND datetime(schedule) >= datetime(?)
                    THEN 1 END) AS upcoming_count
            FROM overview
        """, (user_id, user_id, user_id, user_id, now_text,
              user_id, now_text)).fetchone()

        rows = conn.execute("""
            SELECT s.*, s.creator_id = ? AS is_creator
            FROM study_sessions s
            WHERE datetime(s.schedule) >= datetime(?)
              AND (s.creator_id = ? OR EXISTS (
                  SELECT 1 FROM participants p
                  WHERE p.session_id = s.id AND p.user_id = ?
              ))
            ORDER BY datetime(s.schedule), s.id
            LIMIT 5
        """, (user_id, now_text, user_id, user_id)).fetchall()

    result = dict(counts)
    result["upcoming"] = []
    for row in rows:
        study = dict(row)
        schedule = datetime.fromisoformat(study["schedule"])
        if schedule.tzinfo is not None:
            schedule = schedule.astimezone(WIB)
        study["day"] = schedule.strftime("%d")
        study["month"] = MONTHS[schedule.month - 1]
        study["time"] = schedule.strftime("%H:%M")
        result["upcoming"].append(study)

    return result
