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

    with TemporaryDirectory() as tmp, patch.object(
        database, "DB_PATH", Path(tmp) / "test.db"
    ):

        database.init_db()

        app = Flask(__name__)
        app.config.update(
            TESTING=True,
            SECRET_KEY="advanced-explore-test"
        )

        app.register_blueprint(explore_bp)
        app.register_blueprint(posts_bp)

        app.jinja_loader = ChoiceLoader([
            DictLoader({
                "base.html": "{% block content %}{% endblock %}"
            }),
            app.jinja_loader
        ])

        with closing(database.get_db()) as conn, conn:

            conn.executemany(
                "INSERT INTO users(id, username) VALUES (?, ?)",
                [(1, "student-a"), (2, "student-b"), (3, "student-c")]
            )

            sessions = [
                (1, 2, "Kalkulus", "2090-01-01T08:00",
                 "Online", 5, "History session", "Closed"),

                (2, 2, "Kalkulus", "2090-01-05T09:00",
                 "Online", 4, "Recommended candidate", "Open"),

                (3, 2, "DDP", "2090-01-06T10:00",
                 "Offline", 9, "Largest capacity", "Open"),

                (4, 2, "Kalkulus", "2090-01-05T10:00",
                 "Online", 1, "Full candidate", "Open"),

                (5, 2, "Kalkulus", "2090-01-05T11:00",
                 "Online", 5, "Closed candidate", "Closed"),

                (6, 2, "PSD", "2090-01-04T19:00:00+00:00",
                 "Online", 3, "WIB rollover", "Open"),

                (7, 1, "Kalkulus", "2090-01-07T12:00",
                 "Online", 5, "Own candidate", "Open")
            ]

            conn.executemany("""
                INSERT INTO study_sessions(
                    id, creator_id, course, schedule,
                    mode, capacity, description, status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, sessions)

            conn.executemany("""
                INSERT INTO participants(session_id, user_id)
                VALUES (?, ?)
            """, [
                (1, 1), (1, 2), (2, 2),
                (3, 2), (4, 2), (5, 2),
                (6, 2), (7, 1)
            ])

        client = app.test_client()

        assert client.get("/explore?recommended=1").status_code == 302
        print("[PASS] Login Required")

        with client.session_transaction() as sess:
            sess["user_id"] = 1
            sess["username"] = "student-a"

        def page(query):
            response = client.get("/explore" + query)
            assert response.status_code == 200
            return response.data.decode()

        data = page("?study_date=2090-01-05")

        assert "Recommended candidate" in data
        assert "WIB rollover" in data
        assert "Largest capacity" not in data

        print("[PASS] Date Filter and WIB Conversion")

        assert client.get(
            "/explore?study_date=invalid"
        ).status_code == 200

        print("[PASS] Invalid Date Handling")

        data = page("?available=1")

        assert "Recommended candidate" in data
        assert "Full candidate" not in data
        assert "Closed candidate" not in data

        print("[PASS] Available Sessions Filter")

        data = page("?sort=soonest")

        assert data.index("Recommended candidate") < data.index(
            "Largest capacity"
        )

        print("[PASS] Sort by Nearest Schedule")

        data = page("?sort=spots")

        assert data.index("Largest capacity") < data.index(
            "Recommended candidate"
        )

        print("[PASS] Sort by Remaining Capacity")

        data = page(
            "?search=Kalkulus&mode=Online"
            "&study_date=2090-01-05&available=1"
        )

        assert "Recommended candidate" in data
        assert "Full candidate" not in data
        assert "Largest capacity" not in data

        print("[PASS] Combined Filters")

        data = page("?recommended=1")

        assert "Recommended candidate" in data
        assert "Largest capacity" not in data
        assert "Full candidate" not in data
        assert "Closed candidate" not in data
        assert "Own candidate" not in data

        print("[PASS] Personalized Recommendations")

        with client.session_transaction() as sess:
            sess["user_id"] = 3

        data = page("?recommended=1")

        assert "Recommended candidate" not in data

        print("[PASS] Recommendation User Isolation")

        print("SEMUA 9 TEST ADVANCED EXPLORE BERHASIL!")


if __name__ == "__main__":
    run_tests()
