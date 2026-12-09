import secrets
from study_time import format_schedule, schedule_input, validate_schedule

from flask import Blueprint, render_template
from flask import request, redirect, url_for, session, abort, flash

from database import get_db
from explore import prepare_csrf as prepare_explore_csrf

posts_bp = Blueprint("posts", __name__)
posts_bp.add_app_template_filter(format_schedule, "schedule_wib")
posts_bp.add_app_template_filter(schedule_input, "schedule_input")


def prepare_csrf():
    if "post_csrf" not in session:
        session["post_csrf"] = secrets.token_urlsafe(32)


def check_csrf():
    expected = session.get("post_csrf")
    received = request.form.get("csrf_token", "")

    if not expected or not secrets.compare_digest(
        expected.encode(), received.encode()
    ):
        abort(403)


def validate_form(previous_schedule=None):

    data = {
        "course": request.form.get("course", "").strip(),
        "schedule": request.form.get("schedule", ""),
        "mode": request.form.get("mode", ""),
        "location": request.form.get("location", "").strip(),
        "description": request.form.get("description", "").strip()
    }

    try:
        data["capacity"] = int(
            request.form.get("capacity", "")
        )
    except ValueError:
        data["capacity"] = 0

    if not data["course"] or len(data["course"]) > 100:
        return data, "Mata kuliah tidak valid."

    if not data["schedule"]:
        return data, "Jadwal wajib diisi."

    try:
        data["schedule"] = validate_schedule(data["schedule"], previous_schedule)
    except (ValueError, OverflowError) as exc:
        if str(exc) == "Jadwal tidak boleh berada di masa lalu.":
            return data, str(exc)
        return data, "Format jadwal tidak valid."

    if data["mode"] not in ["Online", "Offline"]:
        return data, "Mode belajar tidak valid."

    if data["mode"] == "Online":
        data["location"] = "Online"

    elif (
        not data["location"]
        or len(data["location"]) > 100
        or data["location"].casefold() == "online"
    ):
        return data, "Isi nama lokasi offline yang valid (maksimal 100 karakter)."

    if not 2 <= data["capacity"] <= 20:
        return data, "Kuota harus antara 2 dan 20."

    if len(data["description"]) > 500:
        return data, "Deskripsi maksimal 500 karakter."

    return data, None


def get_owned_session(conn, session_id):

    study = conn.execute("""
        SELECT * FROM study_sessions
        WHERE id = ?
    """, (session_id,)).fetchone()

    if study is None:
        abort(404)

    if study["creator_id"] != session["user_id"]:
        abort(403)

    return study


@posts_bp.route("/create", methods=["GET", "POST"])
def create_post():

    if "user_id" not in session:
        return redirect(url_for("home"))

    prepare_csrf()
    error = None

    if request.method == "POST":

        check_csrf()

        data, error = validate_form()

        if error is None:

            conn = get_db()

            try:
                with conn:
                    cursor = conn.execute("""
                        INSERT INTO study_sessions (
                            creator_id, course, schedule,
                            mode, location, capacity,
                            description, status
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        session["user_id"],
                        data["course"],
                        data["schedule"],
                        data["mode"],
                        data["location"],
                        data["capacity"],
                        data["description"],
                        "Open"
                    ))

                    conn.execute("""
                        INSERT INTO participants (
                            session_id, user_id
                        )
                        VALUES (?, ?)
                    """, (
                        cursor.lastrowid,
                        session["user_id"]
                    ))

            finally:
                conn.close()

            flash("Sesi belajar berhasil dibuat!", "success")
            return redirect(
                url_for("posts.create_post", created="1")
            )

    return render_template(
        "create.html",
        error=error,
        success=request.args.get("created") == "1"
    )


@posts_bp.route("/my-sessions")
def my_sessions():

    if "user_id" not in session:
        return redirect(url_for("home"))

    prepare_csrf()
    prepare_explore_csrf()

    user_id = session["user_id"]
    active_tab = request.args.get("tab", "created")
    if active_tab not in ("created", "joined"):
        active_tab = "created"

    query = """
        SELECT s.*, (
            SELECT COUNT(*) FROM participants p
            WHERE p.session_id = s.id
        ) AS participant_count
        FROM study_sessions s
    """

    conn = get_db()
    try:
        created_sessions = conn.execute(
            query + " WHERE s.creator_id = ? ORDER BY s.id DESC",
            (user_id,)
        ).fetchall()

        joined_sessions = conn.execute(
            query + """
                WHERE s.creator_id != ?
                AND EXISTS (
                    SELECT 1 FROM participants p
                    WHERE p.session_id = s.id AND p.user_id = ?
                )
                ORDER BY s.id DESC
            """,
            (user_id, user_id)
        ).fetchall()
        # Only the creator can read the roster for their own sessions.
        rosters = {study["id"]: [] for study in created_sessions}
        for member in conn.execute("""
            SELECT p.session_id, a.display_name
            FROM participants p
            JOIN study_sessions s ON s.id = p.session_id
            LEFT JOIN user_profiles a
              ON a.user_id = p.user_id AND a.share_name = 1
            WHERE s.creator_id = ? AND p.user_id != s.creator_id
            ORDER BY p.session_id, p.user_id
        """, (user_id,)):
            if member["session_id"] in rosters:
                rosters[member["session_id"]].append(member["display_name"])

    finally:
        conn.close()

    return render_template(
        "my_sessions.html",
        sessions=created_sessions,
        created_sessions=created_sessions,
        joined_sessions=joined_sessions,
        active_tab=active_tab,
        rosters=rosters
    )


@posts_bp.route("/profile", methods=["GET", "POST"])
def profile():
    if "user_id" not in session:
        return redirect(url_for("home"))

    prepare_csrf()
    user_id = session["user_id"]
    error = None
    conn = get_db()
    try:
        account = conn.execute(
            "SELECT username FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        if account is None:
            abort(403)

        profile_data = conn.execute("""
            SELECT display_name, share_name
            FROM user_profiles WHERE user_id = ?
        """, (user_id,)).fetchone()
        display_name = profile_data["display_name"] if profile_data else ""
        share_name = bool(profile_data["share_name"]) if profile_data else False

        if request.method == "POST":
            check_csrf()
            display_name = request.form.get("display_name", "").strip()
            share_name = request.form.get("share_name") == "1"

            if display_name and (
                len(display_name) > 24
                or not all(char.isalpha() or char in " -" for char in display_name)
                or not any(char.isalpha() for char in display_name)
            ):
                error = "Nama akun maksimal 24 karakter, hanya huruf, spasi, dan tanda hubung."
            elif share_name and not display_name:
                error = "Isi nama akun terlebih dahulu jika ingin membagikannya."
            else:
                with conn:
                    conn.execute("""
                        INSERT INTO user_profiles (user_id, display_name, share_name)
                        VALUES (?, ?, ?)
                        ON CONFLICT(user_id) DO UPDATE SET
                            display_name = excluded.display_name,
                            share_name = excluded.share_name
                    """, (user_id, display_name, int(share_name)))
                flash("Profil berhasil diperbarui.", "success")
                return redirect(url_for("posts.profile"))

        return render_template(
            "profile.html", account=account, display_name=display_name,
            share_name=share_name, error=error
        )
    finally:
        conn.close()


@posts_bp.route("/edit/<int:session_id>",
                methods=["GET", "POST"])
def edit_post(session_id):

    if "user_id" not in session:
        return redirect(url_for("home"))

    prepare_csrf()
    error = None
    conn = get_db()

    try:

        if request.method == "POST":

            check_csrf()

            with conn:
                conn.execute("BEGIN IMMEDIATE")
                study = get_owned_session(conn, session_id)

                data, error = validate_form(study["schedule"])
                data["id"] = session_id

                participant_count = conn.execute("""
                    SELECT COUNT(*) FROM participants
                    WHERE session_id = ?
                """, (session_id,)).fetchone()[0]

                if error is None:
                    if data["capacity"] < participant_count:
                        error = (
                            "Kuota tidak boleh lebih kecil "
                            "dari jumlah peserta."
                        )

                if error is None:

                    conn.execute("""
                        UPDATE study_sessions
                        SET course = ?,
                            schedule = ?,
                            mode = ?,
                            location = ?,
                            capacity = ?,
                            description = ?
                        WHERE id = ?
                    """, (
                        data["course"],
                        data["schedule"],
                        data["mode"],
                        data["location"],
                        data["capacity"],
                        data["description"],
                        session_id
                    ))

            if error is None:
                flash("Perubahan sesi berhasil disimpan.", "success")
                return redirect(url_for("posts.my_sessions"))

        else:
            data = dict(
                get_owned_session(conn, session_id)
            )

    finally:
        conn.close()

    return render_template(
        "edit.html",
        study=data,
        error=error
    )


@posts_bp.route("/toggle/<int:session_id>",
                methods=["POST"])
def toggle_post(session_id):

    if "user_id" not in session:
        return redirect(url_for("home"))

    check_csrf()

    conn = get_db()

    try:
        with conn:
            conn.execute("BEGIN IMMEDIATE")

            study = get_owned_session(conn, session_id)

            if study["status"] == "Open":
                new_status = "Closed"
            else:
                new_status = "Open"

            conn.execute("""
                UPDATE study_sessions
                SET status = ?
                WHERE id = ?
            """, (new_status, session_id))

    finally:
        conn.close()

    flash(
        "Sesi belajar berhasil ditutup." if new_status == "Closed"
        else "Sesi belajar berhasil dibuka kembali.",
        "success"
    )
    return redirect(url_for("posts.my_sessions"))


@posts_bp.route("/delete/<int:session_id>",
                methods=["POST"])
def delete_post(session_id):

    if "user_id" not in session:
        return redirect(url_for("home"))

    check_csrf()

    conn = get_db()

    try:
        with conn:
            conn.execute("BEGIN IMMEDIATE")

            get_owned_session(conn, session_id)

            conn.execute("""
                DELETE FROM study_sessions
                WHERE id = ?
            """, (session_id,))

    finally:
        conn.close()

    flash("Sesi belajar berhasil dihapus.", "success")
    return redirect(url_for("posts.my_sessions"))


@posts_bp.route("/calendar")
def study_calendar():
    from calendar import Calendar
    from datetime import date, datetime
    from contextlib import closing
    from study_time import WIB, MONTHS, parse_schedule

    if not session.get("user_id"):
        return redirect("/")

    today = datetime.now(WIB).date()

    try:
        selected = datetime.strptime(
            request.args.get("month", today.strftime("%Y-%m")),
            "%Y-%m"
        ).date()

        if not 1901 <= selected.year <= 9998:
            raise ValueError

    except ValueError:
        selected = today.replace(day=1)

    previous = date(
        selected.year - (selected.month == 1),
        12 if selected.month == 1 else selected.month - 1,
        1
    )

    following = date(
        selected.year + (selected.month == 12),
        1 if selected.month == 12 else selected.month + 1,
        1
    )

    uid = session["user_id"]

    with closing(get_db()) as conn:
        rows = conn.execute("""
            SELECT s.* FROM study_sessions s
            WHERE s.creator_id = ? OR EXISTS (
                SELECT 1 FROM participants p
                WHERE p.session_id = s.id AND p.user_id = ?
            )
        """, (uid, uid)).fetchall()

    events = []

    for row in rows:
        try:
            dt = parse_schedule(row["schedule"])
        except (ValueError, TypeError, OverflowError):
            continue

        if (dt.year, dt.month) == (selected.year, selected.month):
            events.append((dt, row))

    events.sort(key=lambda item: (item[0], item[1]["id"]))

    by_day = {}

    for dt, row in events:
        by_day.setdefault(dt.day, []).append((dt, row))

    return render_template(
        "calendar.html",
        weeks=Calendar().monthdayscalendar(selected.year, selected.month),
        by_day=by_day,
        events=events,
        month_label=f"{MONTHS[selected.month - 1]} {selected.year}",
        previous=previous.strftime("%Y-%m"),
        following=following.strftime("%Y-%m"),
        current=today.strftime("%Y-%m"),
        today_day=today.day if (selected.year, selected.month) == (today.year, today.month) else 0
    )
