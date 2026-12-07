import os
import secrets

from dotenv import load_dotenv

from flask import Flask, render_template, session
from flask import redirect, url_for, request, abort

from database import init_db
from dashboard import get_dashboard
from auth import auth
from posts import posts_bp
from explore import explore_bp


load_dotenv()

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
app.config["SSO_SERVICE_URL"] = os.environ["SSO_SERVICE_URL"]

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (
    app.config["SSO_SERVICE_URL"].startswith("https://")
)

app.register_blueprint(auth)
app.register_blueprint(posts_bp)
app.register_blueprint(explore_bp)

init_db()


@app.context_processor
def shared_layout():

    if "user_id" in session:
        if "logout_csrf" not in session:
            session["logout_csrf"] = secrets.token_urlsafe(32)

    paths = [
        rule.rule
        for rule in app.url_map.iter_rules()
        if "GET" in rule.methods
    ]

    return {"available_paths": paths}


@app.route("/")
def home():

    if "user_id" not in session:
        return render_template("login.html")

    return render_template(
        "index.html",
        username=session["username"],
        dashboard=get_dashboard(session["user_id"])
    )


@app.route("/logout", methods=["POST"])
def logout():

    expected = session.get("logout_csrf")
    received = request.form.get("csrf_token", "")

    if not expected or not secrets.compare_digest(
        expected.encode(),
        received.encode()
    ):
        abort(403)

    session.clear()

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run()
