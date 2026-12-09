import secrets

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
@explore_bp.route("/explore")
def explore():

    if not session.get("user_id"):
        return redirect("/")

    prepare_csrf()

    user_id = session["user_id"]

    search = request.args.get("search", "").strip()
    mode = request.args.get("mode", "").strip()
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

    params = [user_id, user_id, user_id]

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

    return render_template(
        "explore.html",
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