"""Integration tests for Created/Joined Sessions, using an isolated SQLite DB."""
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit, parse_qs
from unittest.mock import patch

from flask import Flask
from jinja2 import ChoiceLoader, DictLoader

import database
from posts import posts_bp
from explore import explore_bp


def run_tests():
    with TemporaryDirectory() as temp, patch.object(
        database, "DB_PATH", Path(temp) / "test.db"
    ):
        database.init_db()
        app = Flask(__name__)
        app.config.update(TESTING=True, SECRET_KEY="isolated-test-key")
        # The actual my_sessions.html is rendered, but use a minimal base
        # so the tests do not depend on SSO or unrelated layout context.
        app.jinja_loader = ChoiceLoader([
            DictLoader({"base.html": "{% block content %}{% endblock %}"}),
            app.jinja_loader,
        ])
        app.register_blueprint(posts_bp)
        app.register_blueprint(explore_bp)

        @app.route("/")
        def home():
            return "Login"

        conn = database.get_db()
        try:
            conn.executemany("INSERT INTO users(id, username) VALUES (?, ?)",
                             [(1, "test-a"), (2, "test-b"), (3, "test-c")])
            conn.executemany("""
                INSERT INTO study_sessions
                    (id, creator_id, course, schedule, mode, location,
                     capacity, description, status)
                VALUES (?, ?, ?, '2030-01-01T12:00', 'Online', 'Online',
                        8, '', ?)
            """, [(1, 1, "OWN-COURSE", "Open"),
                  (2, 2, "JOINED-COURSE", "Open"),
                  (3, 2, "CLOSED-JOINED", "Closed"),
                  (4, 3, "UNRELATED-COURSE", "Open")])
            conn.executemany("INSERT INTO participants VALUES (?, ?)",
                             [(1, 1), (2, 2), (2, 1), (3, 2),
                              (3, 1), (4, 3)])
            conn.commit()
        finally:
            conn.close()

        client = app.test_client()
        assert client.get("/my-sessions?tab=joined").status_code == 302
        print("[PASS] Login Required")

        with client.session_transaction() as sess:
            sess["user_id"] = 1
            sess["username"] = "test-a"

        response = client.get("/my-sessions")
        assert response.status_code == 200
        assert b"OWN-COURSE" in response.data
        assert b"JOINED-COURSE" not in response.data
        assert b"UNRELATED-COURSE" not in response.data
        assert b"/edit/1" in response.data
        print("[PASS] Created Sessions")

        response = client.get("/my-sessions?tab=joined")
        assert response.status_code == 200
        assert b"JOINED-COURSE" in response.data
        assert b"CLOSED-JOINED" in response.data
        assert b"OWN-COURSE" not in response.data
        assert b"UNRELATED-COURSE" not in response.data
        assert b"/edit/" not in response.data
        assert b"/explore/2/leave" in response.data
        print("[PASS] Joined Sessions and Closed Sessions")

        response = client.get("/my-sessions?tab=invalid")
        assert response.status_code == 200 and b"OWN-COURSE" in response.data
        print("[PASS] Invalid Tab Fallback")

        response = client.post("/explore/2/leave",
                               data={"return_to": "my-sessions"})
        assert response.status_code == 403
        print("[PASS] Leave CSRF Protection")

        with client.session_transaction() as sess:
            token = sess["explore_csrf"]

        response = client.post("/explore/2/leave",
                               data={"return_to": "my-sessions",
                                     "csrf_token": token})
        assert response.status_code == 302
        location = urlsplit(response.location)
        assert location.path == "/my-sessions"
        assert parse_qs(location.query) == {"tab": ["joined"]}
        assert b"JOINED-COURSE" not in client.get(response.location).data
        print("[PASS] Leave and Return to Joined Tab")

        response = client.post("/explore/3/leave",
                               data={"csrf_token": token})
        assert response.status_code == 302
        assert urlsplit(response.location).path == "/explore"
        assert b"CLOSED-JOINED" not in client.get("/my-sessions?tab=joined").data
        print("[PASS] Explore Leave Compatibility")

        client.post("/explore/1/leave",
                    data={"return_to": "my-sessions", "csrf_token": token})
        conn = database.get_db()
        try:
            assert conn.execute("""
                SELECT 1 FROM participants
                WHERE session_id = 1 AND user_id = 1
            """).fetchone() is not None
        finally:
            conn.close()
        print("[PASS] Creator Membership Protection")

    print("\nSEMUA 8 TEST MY SESSIONS BERHASIL!")


if __name__ == "__main__":
    run_tests()
