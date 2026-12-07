"""Profile and roster integration tests. Never touches production SQLite."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from flask import Flask
from jinja2 import ChoiceLoader, DictLoader

import database
from posts import posts_bp
from explore import explore_bp


def run_tests():
    with TemporaryDirectory() as tmp, patch.object(database, "DB_PATH", Path(tmp) / "test.db"):
        database.init_db()
        app = Flask(__name__)
        app.config.update(TESTING=True, SECRET_KEY="test-only")
        app.jinja_loader = ChoiceLoader([
            DictLoader({"base.html": "{% block content %}{% endblock %}"}),
            app.jinja_loader,
        ])
        app.register_blueprint(posts_bp)
        app.register_blueprint(explore_bp)

        @app.route("/")
        def home():
            return "Login"

        with database.get_db() as conn:
            conn.executemany("INSERT INTO users VALUES (?, ?)", [
                (1, "owner-sso"), (2, "member-private-sso"), (3, "outsider-sso")
            ])
            conn.execute("""
                INSERT INTO study_sessions
                    (id, creator_id, course, schedule, mode, location, capacity, description)
                VALUES (1, 1, 'Kalkulus', '2030-01-01T12:00', 'Online', 'Online', 5, '')
            """)
            conn.executemany("INSERT INTO participants VALUES (?, ?)", [(1, 1), (1, 2)])
        conn.close()

        def login(user_id, username):
            client = app.test_client()
            with client.session_transaction() as sess:
                sess["user_id"] = user_id
                sess["username"] = username
            return client

        def save(client, name, share=False, csrf=True):
            client.get("/profile")
            with client.session_transaction() as sess:
                token = sess["post_csrf"]
            data = {"csrf_token": token if csrf else "invalid", "display_name": name}
            if share:
                data["share_name"] = "1"
            return client.post("/profile", data=data)

        assert app.test_client().get("/profile").status_code == 302
        print("[PASS] Profile Login Required")
        owner = login(1, "owner-sso")
        member = login(2, "member-private-sso")
        outsider = login(3, "outsider-sso")

        assert b"member-private-sso" in member.get("/profile").data
        assert b"owner-sso" not in member.get("/profile").data
        assert b"Peserta anonim" in owner.get("/my-sessions").data
        assert b"member-private-sso" not in owner.get("/my-sessions").data
        print("[PASS] Private SSO and Anonymous Defaults")

        assert save(member, "Bintang", True, False).status_code == 403
        assert save(member, "123456789", True).status_code == 200
        assert save(member, "", True).status_code == 200
        assert b"Bintang" not in owner.get("/my-sessions").data
        print("[PASS] CSRF and Validation")

        assert save(member, "Bintang", True).status_code == 302
        assert b"Bintang" in member.get("/profile").data
        assert b"Bintang" in owner.get("/my-sessions").data
        assert b"member-private-sso" not in owner.get("/my-sessions").data
        assert b"Bintang" not in outsider.get("/my-sessions").data
        assert b"Bintang" not in member.get("/my-sessions?tab=joined").data
        print("[PASS] Opt-in Creator-only Names")

        assert save(member, "Bulan", True).status_code == 302
        response = owner.get("/my-sessions").data
        assert b"Bulan" in response and b"Bintang" not in response
        print("[PASS] Profile Update")

        assert save(member, "Bulan", False).status_code == 302
        assert b"Peserta anonim" in owner.get("/my-sessions").data
        assert b"Bulan" not in owner.get("/my-sessions").data
        print("[PASS] Withdraw Sharing")

        assert save(member, "Bulan", True).status_code == 302
        conn = database.get_db()
        with conn:
            conn.execute("DELETE FROM participants WHERE session_id=1 AND user_id=2")
        conn.close()
        assert b"Bulan" not in owner.get("/my-sessions").data
        print("[PASS] Roster Reflects Membership")

        database.init_db()
        conn = database.get_db()
        assert conn.execute("SELECT COUNT(*) FROM study_sessions").fetchone()[0] == 1
        assert conn.execute("SELECT COUNT(*) FROM user_profiles").fetchone()[0] == 1
        conn.close()
        print("[PASS] Non-destructive Initialization")
    print("SEMUA 8 TEST PROFILE BERHASIL!")


if __name__ == "__main__":
    run_tests()
