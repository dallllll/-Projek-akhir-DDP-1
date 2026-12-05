import secrets
from datetime import datetime

from flask import Blueprint, render_template
from flask import request, redirect, url_for, session, abort

from database import get_db

posts_bp = Blueprint("posts", __name__)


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


def validate_form():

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
        datetime.fromisoformat(data["schedule"])
    except ValueError:
        return data, "Format jadwal tidak valid."

    if data["mode"] not in ["Online", "Offline"]:
        return data, "Mode belajar tidak valid."

    if data["mode"] == "Online":
        data["location"] = "Online"

    elif data["location"] not in [
        "Fasilkom UI",
        "Perpustakaan UI"
    ]:
        return data, "Pilih lokasi yang tersedia."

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

    conn = get_db()

    try:
        sessions = conn.execute("""
            SELECT s.*,
                (
                    SELECT COUNT(*)
                    FROM participants p
                    WHERE p.session_id = s.id
                ) AS participant_count

            FROM study_sessions s
            WHERE s.creator_id = ?
            ORDER BY s.id DESC
        """, (session["user_id"],)).fetchall()

    finally:
        conn.close()

    return render_template(
        "my_sessions.html",
        sessions=sessions
    )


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

                data, error = validate_form()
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

                    return redirect(
                        url_for("posts.my_sessions")
                    )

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

    return redirect(url_for("posts.my_sessions"))