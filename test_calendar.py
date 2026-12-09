from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
from unittest.mock import patch
from flask import Flask
from jinja2 import ChoiceLoader, DictLoader
import database
from posts import posts_bp

with TemporaryDirectory() as tmp, patch.object(database, "DB_PATH", Path(tmp) / "test.db"):

    database.init_db()

    app = Flask(__name__)
    app.config.update(TESTING=True, SECRET_KEY="calendar-test-only")
    app.register_blueprint(posts_bp)

    app.jinja_loader = ChoiceLoader([
        DictLoader({"base.html": "{% block content %}{% endblock %}"}),
        app.jinja_loader
    ])

    with closing(database.get_db()) as conn, conn:

        conn.executemany(
            "INSERT INTO users(id, username) VALUES (?,?)",
            [(1,"a"),(2,"b")]
        )

        conn.executemany(
            "INSERT INTO study_sessions(id,creator_id,course,schedule,mode,capacity) VALUES (?,?,?,?,?,?)",
            [
                (1,1,"Own session","2030-01-05T08:00","Online",5),
                (2,2,"Joined session","2030-01-05T10:00","Offline",5),
                (3,2,"Private other session","2030-01-08T10:00","Online",5),
                (4,1,"February session","2030-02-01T10:00","Online",5),
                (5,1,"Invalid schedule","not-a-date","Online",5)
            ]
        )

        conn.executemany(
            "INSERT INTO participants VALUES (?,?)",
            [(1,1),(2,1)]
        )

        conn.execute("UPDATE study_sessions SET status='Closed' WHERE id=2")

    client = app.test_client()

    assert client.get("/calendar").status_code == 302
    print("[PASS] Login required")

    with client.session_transaction() as sess:
        sess["user_id"] = 1

    page = client.get("/calendar?month=2030-01")
    assert page.status_code == 200
    body = page.data.decode()

    assert "Own session" in body
    assert "Joined session" in body
    assert "Private other session" not in body
    assert body.count('id="event-1"') == 1

    print("[PASS] Personal sessions and no duplicates")

    assert "08:00" in body
    assert "10:00" in body
    assert "Closed" in body
    assert body.index('id="event-1"') < body.index('id="event-2"')

    print("[PASS] WIB, order, closed sessions")

    assert "February session" not in body
    assert "Invalid schedule" not in body
    assert "2029-12" in body
    assert b"February session" in client.get("/calendar?month=2030-02").data
    assert client.get("/calendar?month=invalid").status_code == 200

    print("[PASS] Month navigation and invalid schedules")
    print("SEMUA 4 TEST CALENDAR BERHASIL!")
