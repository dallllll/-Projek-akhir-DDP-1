"""Verify actual Flask messages and redirects using an isolated database."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
from unittest.mock import patch

import database


def run_tests():
    with TemporaryDirectory() as tmp, patch.object(
        database, "DB_PATH", Path(tmp) / "test.db"
    ), patch.dict(os.environ, {
        "SECRET_KEY": "isolated-toast-test",
        "SSO_SERVICE_URL": "http://127.0.0.1:5000/sso/callback"
    }):
        from app import app
        app.config["TESTING"] = True
        database.init_db()
        with closing(database.get_db()) as conn:
            with conn:
                conn.execute("INSERT INTO users(id, username) VALUES (1, 'toast-a')")
                conn.execute("INSERT INTO users(id, username) VALUES (2, 'toast-b')")

        owner = app.test_client()
        guest = app.test_client()
        for client, user_id in [(owner, 1), (guest, 2)]:
            with client.session_transaction() as sess:
                sess["user_id"] = user_id
                sess["username"] = "toast-user"
            client.get("/create")
            client.get("/explore")

        with owner.session_transaction() as sess:
            token = sess["post_csrf"]
        with guest.session_transaction() as sess:
            explore_token = sess["explore_csrf"]

        data = {"course": "Kalkulus", "schedule": "2030-01-15T10:00",
                "mode": "Online", "capacity": "5", "description": "",
                "csrf_token": token}

        def check(response, message, category="success"):
            assert response.status_code == 200
            assert f'class="toast toast-{category}"'.encode() in response.data
            assert response.data.count(message.encode()) == 1

        check(owner.post("/create", data=data, follow_redirects=True),
              "Sesi belajar berhasil dibuat!")
        assert b"Sesi belajar berhasil dibuat!" not in owner.get("/create?created=1").data
        print("[PASS] Create Toast and One-Time Display")

        with closing(database.get_db()) as conn:
            sid = conn.execute("SELECT id FROM study_sessions").fetchone()[0]

        check(owner.post(f"/edit/{sid}", data=data, follow_redirects=True),
              "Perubahan sesi berhasil disimpan.")
        print("[PASS] Edit Toast")

        check(owner.post(f"/toggle/{sid}", data={"csrf_token": token},
                         follow_redirects=True), "Sesi belajar berhasil ditutup.")
        check(owner.post(f"/toggle/{sid}", data={"csrf_token": token},
                         follow_redirects=True), "Sesi belajar berhasil dibuka kembali.")
        print("[PASS] Close and Reopen Toast")

        form = {"csrf_token": explore_token}
        check(guest.post(f"/explore/{sid}/join", data=form, follow_redirects=True),
              "Berhasil bergabung dengan sesi belajar!")
        print("[PASS] Join Toast")

        check(guest.post(f"/explore/{sid}/join", data=form, follow_redirects=True),
              "Kamu sudah bergabung dalam sesi ini.", "error")
        print("[PASS] Error Toast and No Duplicate Notification")

        check(guest.post(f"/explore/{sid}/leave",
                         data=dict(form, return_to="my-sessions"), follow_redirects=True),
              "Berhasil keluar dari sesi belajar.")
        print("[PASS] Leave Toast")

        check(owner.post(f"/delete/{sid}", data={"csrf_token": token},
                         follow_redirects=True), "Sesi belajar berhasil dihapus.")
        print("[PASS] Delete Toast")

        response = owner.post("/create", data=dict(data, capacity="0"))
        assert response.status_code == 200
        assert b"Kuota harus antara 2 dan 20." in response.data
        assert b'class="toast toast-success"' not in response.data
        print("[PASS] Validation Error Remains Visible")

    print("\nSEMUA 8 TEST TOAST BERHASIL!")


if __name__ == "__main__":
    run_tests()
