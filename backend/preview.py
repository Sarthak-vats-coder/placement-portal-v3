"""Single-origin demo server for the free cloud deployment."""
from pathlib import Path

from flask import Flask, abort, send_from_directory
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from werkzeug.exceptions import NotFound

from app import app as api_app

if not api_app.config["DEMO_ONLY"]:
    raise RuntimeError("The public preview must run in demo-only mode.")

DIST = Path(__file__).resolve().parent / "frontend-dist"
frontend = Flask(__name__, static_folder=None)


@frontend.get("/", defaults={"path": ""})
@frontend.get("/<path:path>")
def spa(path):
    if path:
        try:
            return send_from_directory(DIST, path, max_age=31536000 if path.startswith("assets/") else 0)
        except NotFound:
            if path.startswith("assets/") or Path(path).suffix:
                abort(404)
    return send_from_directory(DIST, "index.html", max_age=0)


@frontend.after_request
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    return response


application = DispatcherMiddleware(frontend, {"/api": api_app})
