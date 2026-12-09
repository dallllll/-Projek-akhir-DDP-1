import secrets
from datetime import date
from study_time import parse_schedule

from flask import (
    Blueprint,
    render_template,
    request,
    session,
    redirect,
    url_for,
    flash,
    abort
)

from contextlib import closing
from database import get_db


from study_time import format_schedule

explore_bp = Blueprint("explore", __name__)
explore_bp.add_app_template_filter(format_schedule, "schedule_wib")


# Membuat token keamanan formulir
def prepare_csrf():
    if "explore_csrf" not in session:
        session["explore_csrf"] = secrets.token_urlsafe(32)


# Memeriksa token keamanan
def check_csrf():
    expected = session.get("explore_csrf", "")
    received = request.form.get("csrf_token", "")

    if not expected or not secrets.compare_digest(
        expected.encode(),
        received.encode()
    ):
        abort(403)


# Halaman Explore
@explore_bp.route("/bookmarks", endpoint="bookmarks")
@explore_bp.route("/explore")
def explore():

    if not session.get("user_id"):
        return redirect("/")

    prepare_csrf()

    user_id = session["user_id"]

    search = request.args.get("search", "").strip()
    mode = request.args.get("mode", "").strip()
    study_date = request.args.get("study_date", "").strip()

    try:
        study_date = date.fromisoformat(study_date).isoformat() if study_date else ""
    except ValueError:
        study_date = ""
    only_available = request.args.get("available", "").strip() == "1"
    sort = request.args.get("sort", "").strip()

    query = """
        SELECT s.*,

        (
            SELECT COUNT(*)
            FROM participants p
            WHERE p.session_id = s.id
        ) AS participant_count,

        EXISTS (
            SELECT 1
            FROM participants p
            WHERE p.session_id = s.id
            AND p.user_id = ?
        ) AS is_joined

        FROM study_sessions s

        WHERE (
            s.status = 'Open'
            OR (
                s.creator_id != ?
                AND EXISTS (
                    SELECT 1
                    FROM participants p
                    WHERE p.session_id = s.id
                    AND p.user_id = ?
                )
            )
        )
    """

    saved_only = request.endpoint == "explore.bookmarks"
    params = [user_id, user_id, user_id]

    if saved_only:
        # Saved sessions remain visible even after registration closes.
        query = query[:query.rindex("WHERE (")] + """
            WHERE EXISTS (
                SELECT 1 FROM bookmarks b
                WHERE b.session_id = s.id AND b.user_id = ?
            )
        """
        params = [user_id, user_id]

    # Search berdasarkan mata kuliah
    if search:
        query += """
            AND INSTR(LOWER(s.course), LOWER(?)) > 0
        """
        params.append(search)

    # Filter mode belajar
    if mode in ["Online", "Offline"]:
        query += " AND s.mode = ?"
        params.append(mode)
    else:
        mode = ""

    # Filter hanya sesi yang masih memiliki slot kosong
    if only_available:
        query += """
            AND s.status = 'Open'
            AND (
                SELECT COUNT(*)
                FROM participants p
                WHERE p.session_id = s.id
            ) < s.capacity
        """

    # Urutkan sesi belajar
    if sort == "soonest":
        query += " ORDER BY datetime(s.schedule) ASC, s.id DESC"
    elif sort == "spots":
        query += """
            ORDER BY (
                s.capacity - (
                    SELECT COUNT(*)
                    FROM participants p
                    WHERE p.session_id = s.id
                )
            ) DESC, s.id DESC
        """
    else:
        sort = ""
        query += " ORDER BY s.id DESC"

    with closing(get_db()) as conn:
        studies = conn.execute(
            query,
            params
        ).fetchall()
        saved_ids = {
            row["session_id"] for row in conn.execute(
                "SELECT session_id FROM bookmarks WHERE user_id = ?", (user_id,)
            )
        }

    # Filter tanggal menggunakan zona waktu WIB
    if study_date:
        filtered = []

        for study in studies:
            try:
                schedule = parse_schedule(study["schedule"])
            except (ValueError, TypeError, OverflowError):
                continue

            if schedule.date().isoformat() == study_date:
                filtered.append(study)

        studies = filtered

    # Rekomendasi berdasarkan riwayat mata kuliah pengguna
    recommended_only = request.args.get("recommended") == "1"

    with closing(get_db()) as conn:
        history = conn.execute("""
            SELECT DISTINCT s.course
            FROM study_sessions s
            WHERE s.creator_id = ? OR EXISTS (
                SELECT 1 FROM participants p
                WHERE p.session_id = s.id AND p.user_id = ?
            )
        """, (user_id, user_id)).fetchall()

    interests = {
        row["course"].strip().casefold()
        for row in history
    }

    recommended_ids = {
        study["id"]
        for study in studies
        if study["course"].strip().casefold() in interests
        and study["creator_id"] != user_id
        and not study["is_joined"]
        and study["status"] == "Open"
        and study["participant_count"] < study["capacity"]
    }

    if recommended_only:
        studies = [
            study for study in studies
            if study["id"] in recommended_ids
        ]

    return render_template(
        "explore.html",
        recommended_ids=recommended_ids,
        recommended_only=recommended_only,
        study_date=study_date,
        saved_only=saved_only,
        saved_ids=saved_ids,
        listing_endpoint="explore.bookmarks" if saved_only else "explore.explore",
        studies=studies,
        search=search,
        mode=mode,
        only_available=only_available,
        sort=sort
    )


# Bergabung dengan sesi belajar
@explore_bp.route(
    "/explore/<int:session_id>/join",
    methods=["POST"]
)
def join_session(session_id):

    if not session.get("user_id"):
        return redirect("/")

    check_csrf()

    user_id = session["user_id"]

    with closing(get_db()) as conn:

        with conn:

            conn.execute("BEGIN IMMEDIATE")

            study = conn.execute(
                """
                SELECT *
                FROM study_sessions
                WHERE id = ?
                """,
                (session_id,)
            ).fetchone()

            if study is None:
                abort(404)

            existing = conn.execute(
                """
                SELECT *
                FROM participants
                WHERE session_id = ?
                AND user_id = ?
                """,
                (session_id, user_id)
            ).fetchone()

            # Mencegah pengguna bergabung dua kali
            if existing:
                flash(
                    "Kamu sudah bergabung dalam sesi ini.",
                    "error"
                )
                return redirect(url_for("explore.explore"))

            # Memeriksa apakah sesi masih dibuka
            if study["status"] != "Open":
                flash(
                    "Sesi belajar sudah ditutup.",
                    "error"
                )
                return redirect(url_for("explore.explore"))

            # Menghitung jumlah peserta
            participant_count = conn.execute(
                """
                SELECT COUNT(*)
                FROM participants
                WHERE session_id = ?
                """,
                (session_id,)
            ).fetchone()[0]

            # Memeriksa kapasitas peserta
            if participant_count >= study["capacity"]:
                flash(
                    "Sesi belajar sudah penuh.",
                    "error"
                )
                return redirect(url_for("explore.explore"))

            # Menambahkan pengguna sebagai peserta
            conn.execute(
                """
                INSERT INTO participants (
                    session_id,
                    user_id
                )
                VALUES (?, ?)
                """,
                (session_id, user_id)
            )

    flash(
        "Berhasil bergabung dengan sesi belajar!",
        "success"
    )

    return redirect(url_for("explore.explore"))


# Keluar dari sesi belajar
@explore_bp.route(
    "/explore/<int:session_id>/leave",
    methods=["POST"]
)
def leave_session(session_id):

    if not session.get("user_id"):
        return redirect("/")

    check_csrf()

    return_target = (
        url_for("posts.my_sessions", tab="joined")
        if request.form.get("return_to") == "my-sessions"
        else url_for("explore.explore")
    )

    user_id = session["user_id"]

    with closing(get_db()) as conn:

        with conn:

            conn.execute("BEGIN IMMEDIATE")

            study = conn.execute(
                """
                SELECT *
                FROM study_sessions
                WHERE id = ?
                """,
                (session_id,)
            ).fetchone()

            if study is None:
                abort(404)

            # Pembuat sesi tidak boleh keluar
            if study["creator_id"] == user_id:
                flash(
                    "Pembuat sesi tidak dapat keluar "
                    "dari sesinya sendiri.",
                    "error"
                )
                return redirect(return_target)

            # Menghapus pengguna dari daftar peserta
            result = conn.execute(
                """
                DELETE FROM participants
                WHERE session_id = ?
                AND user_id = ?
                """,
                (session_id, user_id)
            )

            if result.rowcount == 0:
                flash(
                    "Kamu belum bergabung dalam sesi ini.",
                    "error"
                )
                return redirect(return_target)

    flash(
        "Berhasil keluar dari sesi belajar.",
        "success"
    )

    return redirect(return_target)


# Bookmark is personal and never changes participant membership.
@explore_bp.route("/explore/<int:session_id>/bookmark", methods=["POST"])
def bookmark_session(session_id):
    if not session.get("user_id"):
        return redirect("/")
    check_csrf()
    user_id = session["user_id"]
    action = request.form.get("bookmark_action")
    if action not in ("save", "remove"):
        abort(400)

    with closing(get_db()) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        if conn.execute("SELECT 1 FROM study_sessions WHERE id = ?", (session_id,)).fetchone() is None:
            abort(404)
        if action == "save":
            conn.execute(
                "INSERT OR IGNORE INTO bookmarks (user_id, session_id) VALUES (?, ?)",
                (user_id, session_id)
            )
        else:
            conn.execute(
                "DELETE FROM bookmarks WHERE user_id = ? AND session_id = ?",
                (user_id, session_id)
            )

    flash("Sesi berhasil disimpan." if action == "save" else "Bookmark dihapus.", "success")
    endpoint = "explore.bookmarks" if request.form.get("return_to") == "bookmarks" else "explore.explore"
    return redirect(url_for(endpoint, search=request.form.get("search", ""), mode=request.form.get("mode", ""), study_date=request.form.get("study_date", ""), recommended=request.form.get("recommended", "")))

