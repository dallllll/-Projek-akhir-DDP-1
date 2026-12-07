import os
import tempfile
from pathlib import Path
from contextlib import closing

import database


def run_tests():
    with tempfile.TemporaryDirectory() as temp_dir:

        # Menggunakan database sementara khusus testing
        database.DB_PATH = Path(temp_dir) / "test.db"

        os.environ["SECRET_KEY"] = "testing-only-secret-key"
        os.environ["SSO_SERVICE_URL"] = (
            "http://127.0.0.1:5000/sso/callback"
        )

        from app import app

        app.config["TESTING"] = True
        database.init_db()

        # Membuat dua pengguna khusus testing
        with closing(database.get_db()) as conn:
            with conn:
                user1 = conn.execute(
                    "INSERT INTO users (username) VALUES (?)",
                    ("test_user_1",)
                ).lastrowid

                user2 = conn.execute(
                    "INSERT INTO users (username) VALUES (?)",
                    ("test_user_2",)
                ).lastrowid

        client = app.test_client()
        other_client = app.test_client()

        # Membuat session hanya di dalam pengujian
        with client.session_transaction() as sess:
            sess["user_id"] = user1
            sess["username"] = "test_user_1"

        with other_client.session_transaction() as sess:
            sess["user_id"] = user2
            sess["username"] = "test_user_2"

        client.get("/create")
        other_client.get("/create")

        with client.session_transaction() as sess:
            token = sess["post_csrf"]

        with other_client.session_transaction() as sess:
            other_token = sess["post_csrf"]

        form_data = {
            "course": "Kalkulus",
            "schedule": "2030-01-15T10:00",
            "mode": "Online",
            "location": "Online",
            "capacity": "8",
            "description": "Belajar integral bersama",
            "csrf_token": token
        }

        # TEST 1: Validasi input
        invalid_data = form_data.copy()
        invalid_data["capacity"] = "0"

        client.post("/create", data=invalid_data)

        with closing(database.get_db()) as conn:
            count = conn.execute(
                "SELECT COUNT(*) FROM study_sessions"
            ).fetchone()[0]

        assert count == 0
        print("[PASS] Input Validation")

        # TEST 2: Membuat sesi belajar
        response = client.post(
            "/create",
            data=form_data
        )

        assert response.status_code in (302, 303)

        with closing(database.get_db()) as conn:
            study = conn.execute(
                "SELECT * FROM study_sessions"
            ).fetchone()

        assert study is not None
        assert study["course"] == "Kalkulus"
        assert study["creator_id"] == user1

        session_id = study["id"]

        print("[PASS] Create Post")

        # TEST 3: Pembuat otomatis menjadi peserta
        with closing(database.get_db()) as conn:
            participant = conn.execute(
                """
                SELECT * FROM participants
                WHERE session_id = ? AND user_id = ?
                """,
                (session_id, user1)
            ).fetchone()

        assert participant is not None
        print("[PASS] Automatic Creator Membership")

        # TEST 4: My Sessions
        response = client.get("/my-sessions")

        assert response.status_code == 200
        assert b"Kalkulus" in response.data
        print("[PASS] My Sessions")

        # TEST 5: My Sessions pengguna lain
        response = other_client.get("/my-sessions")

        assert b"Kalkulus" not in response.data
        print("[PASS] Session Ownership")

        # TEST 6: Edit sesi belajar
        edited_data = form_data.copy()
        edited_data["course"] = "Matematika Diskrit"

        response = client.post(
            f"/edit/{session_id}",
            data=edited_data
        )

        assert response.status_code in (302, 303)

        with closing(database.get_db()) as conn:
            study = conn.execute(
                "SELECT * FROM study_sessions WHERE id = ?",
                (session_id,)
            ).fetchone()

        assert study["course"] == "Matematika Diskrit"
        print("[PASS] Edit Post")

        # TEST 7: Pengguna lain tidak boleh mengedit
        forbidden_data = edited_data.copy()
        forbidden_data["course"] = "Unauthorized"
        forbidden_data["csrf_token"] = other_token

        response = other_client.post(
            f"/edit/{session_id}",
            data=forbidden_data
        )

        assert response.status_code in (403, 404)
        print("[PASS] Edit Authorization")

        # TEST 8: Menutup sesi
        response = client.post(
            f"/toggle/{session_id}",
            data={"csrf_token": token}
        )

        assert response.status_code in (302, 303)

        with closing(database.get_db()) as conn:
            study = conn.execute(
                "SELECT * FROM study_sessions WHERE id = ?",
                (session_id,)
            ).fetchone()

        assert study["status"] == "Closed"
        print("[PASS] Close Session")

        # TEST 9: Membuka kembali sesi
        response = client.post(
            f"/toggle/{session_id}",
            data={"csrf_token": token}
        )

        assert response.status_code in (302, 303)

        with closing(database.get_db()) as conn:
            study = conn.execute(
                "SELECT * FROM study_sessions WHERE id = ?",
                (session_id,)
            ).fetchone()

        assert study["status"] == "Open"
        print("[PASS] Reopen Session")

        # TEST 10: Perlindungan CSRF
        response = client.post(
            f"/delete/{session_id}",
            data={"csrf_token": "invalid-token"}
        )

        assert response.status_code == 403
        print("[PASS] CSRF Protection")

        # TEST 11: Pengguna lain tidak boleh menghapus
        response = other_client.post(
            f"/delete/{session_id}",
            data={"csrf_token": other_token}
        )

        assert response.status_code in (403, 404)
        print("[PASS] Delete Authorization")

        # TEST 12: Menghapus sesi dan data peserta
        response = client.post(
            f"/delete/{session_id}",
            data={"csrf_token": token}
        )

        assert response.status_code in (302, 303)

        with closing(database.get_db()) as conn:
            study = conn.execute(
                "SELECT * FROM study_sessions WHERE id = ?",
                (session_id,)
            ).fetchone()

            participant = conn.execute(
                "SELECT * FROM participants WHERE session_id = ?",
                (session_id,)
            ).fetchone()

        assert study is None
        assert participant is None

        print("[PASS] Delete Post and Cascade")

        # TEST 13: Lokasi offline tidak boleh kosong, terlalu panjang, atau Online.
        offline_data = dict(form_data, mode="Offline", course="Lokasi Bebas")
        for invalid_location in ("", "   ", "x" * 101, "Online"):
            response = client.post(
                "/create", data=dict(offline_data, location=invalid_location)
            )
            assert response.status_code == 200

        with closing(database.get_db()) as conn:
            assert conn.execute(
                "SELECT COUNT(*) FROM study_sessions"
            ).fetchone()[0] == 0

        print("[PASS] Offline Location Validation")

        # TEST 14: Create dengan nama lokasi bebas.
        response = client.post(
            "/create", data=dict(offline_data, location="  Stulo Baru Lantai 5  ")
        )
        assert response.status_code in (302, 303)
        with closing(database.get_db()) as conn:
            study = conn.execute("SELECT * FROM study_sessions").fetchone()
        assert study["location"] == "Stulo Baru Lantai 5"
        new_id = study["id"]
        print("[PASS] Custom Offline Location")

        # TEST 15: Edit menampilkan nama lokasi yang tersimpan.
        response = client.get(f"/edit/{new_id}")
        assert response.status_code == 200
        assert b'value="Stulo Baru Lantai 5"' in response.data

        response = client.post(
            f"/edit/{new_id}",
            data=dict(offline_data, location="Perpustakaan UI Lantai 2")
        )
        assert response.status_code in (302, 303)
        with closing(database.get_db()) as conn:
            study = conn.execute(
                "SELECT * FROM study_sessions WHERE id = ?", (new_id,)
            ).fetchone()
        assert study["location"] == "Perpustakaan UI Lantai 2"
        print("[PASS] Edit Custom Location")

        # TEST 16: Mode online tidak memerlukan input lokasi.
        online_data = dict(form_data)
        online_data.pop("location")
        response = client.post(f"/edit/{new_id}", data=online_data)
        assert response.status_code in (302, 303)
        with closing(database.get_db()) as conn:
            study = conn.execute(
                "SELECT * FROM study_sessions WHERE id = ?", (new_id,)
            ).fetchone()
        assert study["mode"] == "Online"
        assert study["location"] == "Online"
        print("[PASS] Online Location Automatic")

        print("\nSEMUA 16 TEST POSTS BERHASIL!")


if __name__ == "__main__":
    run_tests()
