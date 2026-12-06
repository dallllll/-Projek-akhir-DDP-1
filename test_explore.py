import os
import tempfile

from pathlib import Path
from contextlib import closing

import database


def run_tests():

    with tempfile.TemporaryDirectory() as temp_dir:

        database.DB_PATH = Path(temp_dir) / "test.db"

        os.environ["SECRET_KEY"] = "testing-only-secret-key"
        os.environ["SSO_SERVICE_URL"] = (
            "http://127.0.0.1:5000/sso/callback"
        )

        from app import app

        app.config["TESTING"] = True
        database.init_db()

        # Membuat pengguna khusus testing
        with closing(database.get_db()) as conn:
            with conn:

                user1 = conn.execute(
                    "INSERT INTO users (username) VALUES (?)",
                    ("test_creator",)
                ).lastrowid

                user2 = conn.execute(
                    "INSERT INTO users (username) VALUES (?)",
                    ("test_member",)
                ).lastrowid

                user3 = conn.execute(
                    "INSERT INTO users (username) VALUES (?)",
                    ("test_other",)
                ).lastrowid

        creator = app.test_client()
        member = app.test_client()
        other = app.test_client()
        guest = app.test_client()

        # Login khusus pengujian
        def login(client, user_id, username):

            with client.session_transaction() as sess:
                sess["user_id"] = user_id
                sess["username"] = username

            client.get("/explore")

            with client.session_transaction() as sess:
                return sess["explore_csrf"]

        creator_token = login(
            creator, user1, "test_creator"
        )

        member_token = login(
            member, user2, "test_member"
        )

        other_token = login(
            other, user3, "test_other"
        )

        creator.get("/create")

        with creator.session_transaction() as sess:
            post_token = sess["post_csrf"]

        # Fungsi membuat sesi belajar
        def create_study(course, mode, capacity):

            response = creator.post(
                "/create",
                data={
                    "course": course,
                    "schedule": "2030-01-15T10:00",
                    "mode": mode,
                    "location": (
                        "Online" if mode == "Online"
                        else "Fasilkom UI"
                    ),
                    "capacity": str(capacity),
                    "description": "Data pengujian",
                    "csrf_token": post_token
                }
            )

            assert response.status_code in (302, 303)

            with closing(database.get_db()) as conn:

                study = conn.execute(
                    """
                    SELECT id FROM study_sessions
                    WHERE course = ?
                    """,
                    (course,)
                ).fetchone()

                assert study is not None
                return study["id"]

        # Memeriksa judul kartu, bukan seluruh tulisan
        def has_course(response, course):

            assert response.status_code == 200

            heading = f"<h2>{course}</h2>"

            return heading.encode("utf-8") in response.data

        # Menghitung peserta
        def count_participants(session_id):

            with closing(database.get_db()) as conn:

                return conn.execute(
                    """
                    SELECT COUNT(*) FROM participants
                    WHERE session_id = ?
                    """,
                    (session_id,)
                ).fetchone()[0]

        # Memeriksa keanggotaan
        def is_participant(session_id, user_id):

            with closing(database.get_db()) as conn:

                result = conn.execute(
                    """
                    SELECT * FROM participants
                    WHERE session_id = ?
                    AND user_id = ?
                    """,
                    (session_id, user_id)
                ).fetchone()

                return result is not None

        # Membuat data sesi pengujian
        kalkulus = create_study(
            "Kalkulus", "Online", 2
        )

        diskrit = create_study(
            "Matematika Diskrit", "Offline", 5
        )

        ddp = create_study(
            "DDP 1", "Online", 5
        )

        closed_study = create_study(
            "Sesi Tertutup", "Online", 5
        )

        response = creator.post(
            f"/toggle/{closed_study}",
            data={"csrf_token": post_token}
        )

        assert response.status_code in (302, 303)

        # TEST 1: Login Required
        assert guest.get("/explore").status_code == 302

        assert guest.post(
            f"/explore/{kalkulus}/join"
        ).status_code == 302

        assert guest.post(
            f"/explore/{kalkulus}/leave"
        ).status_code == 302

        print("[PASS] Login Required")

        # TEST 2: Explore Sessions
        response = member.get("/explore")

        assert has_course(response, "Kalkulus")
        assert has_course(response, "Matematika Diskrit")
        assert has_course(response, "DDP 1")
        assert not has_course(response, "Sesi Tertutup")

        print("[PASS] Explore Sessions")

        # TEST 3: Search Feature
        response = member.get(
            "/explore?search=KALKULUS"
        )

        assert has_course(response, "Kalkulus")
        assert not has_course(response, "Matematika Diskrit")
        assert not has_course(response, "DDP 1")

        print("[PASS] Search Feature")

        # TEST 4: Online Filter
        response = member.get("/explore?mode=Online")

        assert has_course(response, "Kalkulus")
        assert has_course(response, "DDP 1")
        assert not has_course(response, "Matematika Diskrit")

        print("[PASS] Online Filter")

        # TEST 5: Offline Filter
        response = member.get("/explore?mode=Offline")

        assert has_course(response, "Matematika Diskrit")
        assert not has_course(response, "Kalkulus")
        assert not has_course(response, "DDP 1")

        print("[PASS] Offline Filter")

        # TEST 6: Combined Search and Filter
        response = member.get(
            "/explore?search=Kalkulus&mode=Offline"
        )

        assert response.status_code == 200
        assert b"Tidak ada sesi ditemukan" in response.data
        assert not has_course(response, "Kalkulus")

        print("[PASS] Combined Search and Filter")

        # TEST 7: Join Session
        assert count_participants(kalkulus) == 1

        response = member.post(
            f"/explore/{kalkulus}/join",
            data={"csrf_token": member_token}
        )

        assert response.status_code in (302, 303)
        assert count_participants(kalkulus) == 2
        assert is_participant(kalkulus, user2)

        print("[PASS] Join Session")

        # TEST 8: Duplicate Join Protection
        member.post(
            f"/explore/{kalkulus}/join",
            data={"csrf_token": member_token}
        )

        assert count_participants(kalkulus) == 2

        print("[PASS] Duplicate Join Protection")

        # TEST 9: Capacity Protection
        other.post(
            f"/explore/{kalkulus}/join",
            data={"csrf_token": other_token}
        )

        assert count_participants(kalkulus) == 2
        assert not is_participant(kalkulus, user3)

        print("[PASS] Capacity Protection")

        # TEST 10: Closed Session Protection
        other.post(
            f"/explore/{closed_study}/join",
            data={"csrf_token": other_token}
        )

        assert not is_participant(closed_study, user3)

        print("[PASS] Closed Session Protection")

        # TEST 11: Creator Leave Protection
        creator.post(
            f"/explore/{kalkulus}/leave",
            data={"csrf_token": creator_token}
        )

        assert is_participant(kalkulus, user1)
        assert count_participants(kalkulus) == 2

        print("[PASS] Creator Leave Protection")

        # TEST 12: Leave Session
        response = member.post(
            f"/explore/{kalkulus}/leave",
            data={"csrf_token": member_token}
        )

        assert response.status_code in (302, 303)
        assert count_participants(kalkulus) == 1
        assert not is_participant(kalkulus, user2)

        print("[PASS] Leave Session")

        # TEST 13: Leave Closed Session
        member.post(
            f"/explore/{diskrit}/join",
            data={"csrf_token": member_token}
        )

        assert is_participant(diskrit, user2)

        creator.post(
            f"/toggle/{diskrit}",
            data={"csrf_token": post_token}
        )

        response = member.get("/explore")

        assert has_course(response, "Matematika Diskrit")

        response = member.post(
            f"/explore/{diskrit}/leave",
            data={"csrf_token": member_token}
        )

        assert response.status_code in (302, 303)
        assert not is_participant(diskrit, user2)

        response = member.get("/explore")

        assert not has_course(response, "Matematika Diskrit")

        print("[PASS] Leave Closed Session")

        # TEST 14: CSRF Protection
        response = member.post(
            f"/explore/{ddp}/join",
            data={"csrf_token": "invalid-token"}
        )

        assert response.status_code == 403
        assert not is_participant(ddp, user2)

        member.post(
            f"/explore/{ddp}/join",
            data={"csrf_token": member_token}
        )

        assert is_participant(ddp, user2)

        response = member.post(
            f"/explore/{ddp}/leave",
            data={"csrf_token": "invalid-token"}
        )

        assert response.status_code == 403
        assert is_participant(ddp, user2)

        print("[PASS] CSRF Protection")

        # TEST 15: Session Not Found
        response = member.post(
            "/explore/999999/join",
            data={"csrf_token": member_token}
        )

        assert response.status_code == 404

        response = member.post(
            "/explore/999999/leave",
            data={"csrf_token": member_token}
        )

        assert response.status_code == 404

        print("[PASS] Session Not Found")

        print("\nSEMUA 15 TEST BERHASIL!")


if __name__ == "__main__":
    run_tests()