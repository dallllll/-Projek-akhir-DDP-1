"""Bookmark integration tests; use a temporary database."""
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
from unittest.mock import patch
from flask import Flask
from jinja2 import ChoiceLoader, DictLoader
import database
from explore import explore_bp
from posts import posts_bp


def run_tests():
    with TemporaryDirectory() as tmp, patch.object(database, "DB_PATH", Path(tmp) / "test.db"):
        database.init_db()
        app = Flask(__name__)
        app.config.update(TESTING=True, SECRET_KEY="bookmark-test-only")
        app.jinja_loader = ChoiceLoader([DictLoader({"base.html": "{% block content %}{% endblock %}"}), app.jinja_loader])
        app.register_blueprint(explore_bp)
        app.register_blueprint(posts_bp)

        @app.route("/")
        def home():
            return "Login"

        with closing(database.get_db()) as conn, conn:
            conn.executemany("INSERT INTO users(id, username) VALUES (?, ?)", [(1, "a"), (2, "b")])
            conn.execute("INSERT INTO study_sessions(id, creator_id, course, schedule, mode, location, capacity) VALUES (1, 2, 'Bookmark Course', '2030-01-01T12:00', 'Online', 'Online', 5)")
            conn.execute("INSERT INTO participants VALUES (1, 2)")

        guest = app.test_client()
        assert guest.get("/bookmarks").status_code == 302
        assert guest.post("/explore/1/bookmark").status_code == 302
        print("[PASS] Login Required")
        def login(uid):
            client = app.test_client()
            with client.session_transaction() as sess:
                sess["user_id"] = uid
                sess["username"] = "test-user"
            assert client.get("/bookmarks").status_code == 200
            return client

        a, b = login(1), login(2)
        def action(client, value, token=None, sid=1):
            with client.session_transaction() as sess:
                csrf = sess["explore_csrf"]
            return client.post(f"/explore/{sid}/bookmark", data={
                "csrf_token": csrf if token is None else token,
                "bookmark_action": value, "return_to": "bookmarks",
            })

        assert action(a, "save", "wrong").status_code == 403
        assert action(a, "invalid").status_code == 400
        assert action(a, "save", sid=999).status_code == 404
        print("[PASS] CSRF and Input Validation")
        assert action(a, "save").status_code == 302
        assert b"Bookmark Course" in a.get("/bookmarks").data
        assert b"Bookmark Course" not in b.get("/bookmarks").data
        print("[PASS] Save and User Isolation")
        assert action(a, "save").status_code == 302
        with closing(database.get_db()) as conn:
            assert conn.execute("SELECT COUNT(*) FROM bookmarks").fetchone()[0] == 1
            assert conn.execute("SELECT COUNT(*) FROM participants").fetchone()[0] == 1
        print("[PASS] No Duplicate or Membership Changes")
        assert b"Bookmark Course" not in a.get("/bookmarks?search=unrelated").data
        assert b"Bookmark Course" not in a.get("/bookmarks?mode=Offline").data
        print("[PASS] Saved Session Filters")
        with closing(database.get_db()) as conn, conn:
            conn.execute("UPDATE study_sessions SET status='Closed' WHERE id=1")
        assert b"Bookmark Course" in a.get("/bookmarks").data
        print("[PASS] Closed Session Remains Saved")
        assert action(a, "remove").status_code == 302
        assert b"Bookmark Course" not in a.get("/bookmarks").data
        assert action(a, "save").status_code == 302
        print("[PASS] Remove and Save Again")
        database.init_db()
        with closing(database.get_db()) as conn, conn:
            assert conn.execute("SELECT COUNT(*) FROM bookmarks").fetchone()[0] == 1
            conn.execute("DELETE FROM study_sessions WHERE id=1")
            assert conn.execute("SELECT COUNT(*) FROM bookmarks").fetchone()[0] == 0
        print("[PASS] Non-destructive Init and Cascade Delete")
        print("SEMUA 8 TEST BOOKMARK BERHASIL!")


if __name__ == "__main__":
    run_tests()
