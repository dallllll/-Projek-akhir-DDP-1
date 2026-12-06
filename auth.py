import secrets

from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError

from defusedxml.ElementTree import fromstring
from defusedxml.common import DefusedXmlException
from xml.etree.ElementTree import ParseError

from flask import Blueprint, redirect, request
from flask import session, current_app, url_for

from database import get_db

auth = Blueprint("auth", __name__)

SSO_URL = "https://sso.ui.ac.id/cas2"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(
        self, req, fp, code, msg, headers, newurl
    ):
        return None


@auth.route("/login")
def login():
    state = secrets.token_urlsafe(32)

    service = current_app.config["SSO_SERVICE_URL"]
    service += "?" + urlencode({"state": state})

    session["sso_state"] = state
    session["sso_service"] = service

    params = urlencode({"service": service})

    return redirect(f"{SSO_URL}/login?{params}")


@auth.route("/sso/callback")
def callback():
    ticket = request.args.get("ticket")
    state = request.args.get("state")

    expected_state = session.pop("sso_state", None)
    service = session.pop("sso_service", None)

    if not ticket or not state or not expected_state or not service:
        return "Login tidak valid.", 400

    if not secrets.compare_digest(
        state.encode(), expected_state.encode()
    ):
        return "Login tidak valid.", 400

    params = urlencode({
        "service": service,
        "ticket": ticket
    })

    validate_url = f"{SSO_URL}/serviceValidate?{params}"

    try:
        opener = build_opener(NoRedirect)

        req = Request(validate_url, method="GET")

        with opener.open(req, timeout=10) as response:
            print("HTTP STATUS:", response.status)
            xml_data = response.read(1024 * 1024)

    except HTTPError as error:
        print("HTTP STATUS:", error.code)
        return "Validasi SSO gagal.", 502

    except (URLError, TimeoutError):
        return "Koneksi ke server SSO gagal.", 502

    try:
        root = fromstring(xml_data)

        ns = {"cas": "http://www.yale.edu/tp/cas"}

        username = root.findtext(
            "cas:authenticationSuccess/cas:user",
            namespaces=ns
        )

    except (ParseError, DefusedXmlException):
        return "Respons XML tidak valid.", 502

    if not username or not username.strip():
        return "Autentikasi SSO gagal.", 401

    username = username.strip()

    conn = get_db()

    try:
        conn.execute(
            "INSERT OR IGNORE INTO users (username) VALUES (?)",
            (username,)
        )

        user = conn.execute(
            "SELECT id FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        conn.commit()

    finally:
        conn.close()

    if user is None:
        return "Gagal menyimpan pengguna.", 500

    session.clear()
    session["user_id"] = user["id"]
    session["username"] = username

    print("Autentikasi SSO berhasil!")

    return redirect(url_for("home"))