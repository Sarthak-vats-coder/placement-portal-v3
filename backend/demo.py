"""Disposable, visitor-specific placement portal workspaces.

Demo sessions use the real APIs and models with a dedicated SQLite database,
private uploads directory and cache namespace. A signed session token lets a
visitor switch roles in the same workspace without sharing it with anyone else.
"""

from datetime import datetime, timedelta, timezone
from contextlib import closing
from pathlib import Path
import shutil
import sqlite3
import time as clock
from uuid import UUID, uuid4

from flask import Blueprint, current_app, g, jsonify, request
from flask_jwt_extended import create_access_token, decode_token
from flask_jwt_extended.exceptions import JWTExtendedException
from itsdangerous import BadSignature, URLSafeSerializer
from jwt import PyJWTError
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.pool import NullPool

from extensions import db
from models import User


demo = Blueprint("demo", __name__, url_prefix="/demo")
DEMO_EMAILS = {
    "ADMIN": "admin@preview.example",
    "STUDENT": "ananya@preview.example",
    "COMPANY": "recruiter@northstar.preview.example",
}


def _storage_root():
    configured_path = current_app.config.get("DEMO_STORAGE_FOLDER")
    root = Path(configured_path or Path(current_app.instance_path) / "demo").resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def _session_path(session_id):
    try:
        if not isinstance(session_id, str) or UUID(session_id).hex != session_id:
            return None
    except (ValueError, TypeError, AttributeError):
        return None
    root = _storage_root()
    path = (root / session_id).resolve()
    return path if path.parent == root else None


def _expires_at(path):
    try:
        return int((path / "expires_at").read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return 0


def demo_session_folder(session_id):
    """Return a live demo workspace directory, or None for invalid/expired IDs."""
    path = _session_path(session_id)
    if path is None or _expires_at(path) <= clock.time():
        return None
    if not (path / "workspace.sqlite").is_file():
        return None
    return path


def is_demo_session():
    return bool(getattr(g, "demo_session", None))


def get_upload_folder():
    if is_demo_session():
        return str(_session_path(g.demo_session) / "uploads")
    return current_app.config["UPLOAD_FOLDER"]


def get_demo_engine():
    """Return the request-local engine used by RoutingSession."""
    if "demo_engine" not in g:
        path = _session_path(g.demo_session) / "workspace.sqlite"
        g.demo_engine = create_engine(
            URL.create("sqlite", database=str(path)),
            poolclass=NullPool,
            connect_args={"timeout": 10},
        )

    return g.demo_engine


def _serializer():
    return URLSafeSerializer(current_app.config["SECRET_KEY"], salt="placement-demo-session-v1")


def _read_session_token(token):
    if not isinstance(token, str) or len(token) > 512:
        return None
    try:
        return _serializer().loads(token)
    except BadSignature:
        return None


def _write_pdf(path, lines):
    """Write a small, valid text PDF with synthetic demo content."""
    def escape(value):
        return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    stream = ["BT /F1 14 Tf 54 752 Td"]
    for index, line in enumerate(lines):
        if index:
            stream.append("0 -27 Td")
        stream.append(f"({escape(line)}) Tj")
    stream.append("ET")
    data = "\n".join(stream).encode("ascii", errors="replace")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        f"<< /Length {len(data)} >>\nstream\n".encode() + data + b"\nendstream",
    ]
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{index} 0 obj\n".encode() + obj + b"\nendobj\n")
    startxref = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010} 00000 n \n".encode())
    pdf.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{startxref}\n%%EOF\n".encode())
    path.write_bytes(pdf)


def _seed_workspace():
    from demo_seed import seed_workspace

    engine = get_demo_engine()
    db.metadata.create_all(engine)
    seed_workspace(Path(get_upload_folder()), _write_pdf)


def _delete_workspace(path):
    # Only remove a generated UUID directory directly within the storage root.
    if path == _session_path(path.name) and path.is_dir():
        shutil.rmtree(path)


def _quota_table(connection):
    connection.execute("""CREATE TABLE IF NOT EXISTS workspace_usage (
        session_id TEXT PRIMARY KEY,
        mutations INTEGER NOT NULL DEFAULT 0,
        body_bytes INTEGER NOT NULL DEFAULT 0
    )""")


def _create_workspace(reset_id=None):
    root = _storage_root()
    now = clock.time()
    # A SQLite write lock serialises capacity checks and session allocation
    # across production workers, as well as concurrent local requests.
    with closing(sqlite3.connect(root / "registry.sqlite", timeout=20)) as lock, lock:
        lock.execute("BEGIN IMMEDIATE")
        _quota_table(lock)
        live = 0
        retained = 0
        for path in root.iterdir():
            if not path.is_dir() or path != _session_path(path.name):
                continue
            expiry = _expires_at(path)
            if (expiry and expiry <= now - 300) or (not expiry and path.stat().st_mtime < now - 300):
                try:
                    _delete_workspace(path)
                    lock.execute("DELETE FROM workspace_usage WHERE session_id = ?", (path.name,))
                    continue
                except OSError:
                    current_app.logger.warning("Could not prune an expired demo workspace.")
            if expiry > now and path.name != reset_id:
                live += 1
            retained += 1
        capacity = int(current_app.config.get("DEMO_MAX_SESSIONS", 150))
        if live >= capacity or retained >= capacity * 2:
            return None
        session_id = uuid4().hex
        path = root / session_id
        path.mkdir(mode=0o700)
        g.demo_session = session_id
        try:
            _seed_workspace()
            expiry = int(now + 60 * int(current_app.config.get("DEMO_SESSION_MINUTES", 120)))
            (path / "expires_at").write_text(str(expiry), encoding="utf-8")
            lock.execute("INSERT INTO workspace_usage (session_id) VALUES (?)", (session_id,))
            old_folder = demo_session_folder(reset_id) if reset_id else None
            if old_folder:
                # Preserve the old database for in-flight requests, but reject
                # further requests carrying its now-expired tokens.
                (old_folder / "expires_at").write_text(str(int(clock.time())), encoding="utf-8")
        except Exception:
            db.session.remove()
            engine = g.pop("demo_engine", None)
            if engine:
                engine.dispose()
            g.pop("demo_session", None)
            _delete_workspace(path)
            raise
        return session_id


def _consume_mutation_quota(session_id):
    max_mutations = int(current_app.config.get("DEMO_MAX_MUTATIONS", 250))
    max_body_bytes = int(current_app.config.get("DEMO_MAX_BODY_MB", 32)) * 1024 * 1024
    if request.content_length is None:
        # A chunked request without a declared size is conservatively charged
        # the application's maximum body size when it carries a body.
        body_bytes = current_app.config.get("MAX_CONTENT_LENGTH") or 8 * 1024 * 1024
        if not (request.headers.get("Transfer-Encoding") or request.environ.get("wsgi.input_terminated")):
            body_bytes = 0
    else:
        body_bytes = request.content_length
    with closing(sqlite3.connect(_storage_root() / "registry.sqlite", timeout=20)) as lock, lock:
        lock.execute("BEGIN IMMEDIATE")
        _quota_table(lock)
        # INSERT OR IGNORE keeps previously issued workspaces valid across
        # upgrades from versions that did not store usage counts.
        lock.execute("INSERT OR IGNORE INTO workspace_usage (session_id) VALUES (?)", (session_id,))
        result = lock.execute("""UPDATE workspace_usage
            SET mutations = mutations + 1, body_bytes = body_bytes + ?
            WHERE session_id = ? AND mutations < ? AND body_bytes + ? <= ?""",
            (body_bytes, session_id, max_mutations, body_bytes, max_body_bytes),
        )
        return result.rowcount == 1


@demo.get("/status")
def status():
    return jsonify(enabled=bool(current_app.config.get("DEMO_ENABLED", True)),
                   demo_only=bool(current_app.config.get("DEMO_ONLY", False)))


def _login(reset=False):
    if not current_app.config.get("DEMO_ENABLED", True):
        return jsonify(message="Demo mode is unavailable."), 404
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("role"), str) or data["role"] not in DEMO_EMAILS:
        return jsonify(message="Choose an admin, student, or company demo role."), 400
    role = data["role"]
    supplied_session = data.get("session")
    old_id = _read_session_token(supplied_session) if supplied_session else None
    if supplied_session and not reset:
        if demo_session_folder(old_id) is None:
            return jsonify(message="Your demo workspace has expired. Start a new demo."), 410
        g.demo_session = old_id
    else:
        if _create_workspace(reset_id=old_id if reset else None) is None:
            return jsonify(message="The preview is at capacity. Please try again later."), 503

    user = User.query.filter_by(email=DEMO_EMAILS[role]).first()
    if not user or not user.is_active or user.is_blacklisted:
        return jsonify(message="This demo account is disabled. Reset the workspace to restore access."), 403
    if role == "COMPANY" and user.company.approval_status != "APPROVED":
        return jsonify(message="This demo company is awaiting approval. Reset the workspace to restore access."), 403
    expiry = _expires_at(_session_path(g.demo_session))
    remaining = max(1, expiry - int(clock.time()))
    token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": role, "demo_session": g.demo_session},
        expires_delta=timedelta(seconds=remaining),
    )
    response = jsonify(
        message="Demo workspace ready.",
        access_token=token,
        role=role,
        demo_session=_serializer().dumps(g.demo_session),
        expires_at=datetime.fromtimestamp(expiry, timezone.utc).isoformat(),
    )
    response.headers["Cache-Control"] = "no-store"
    return response


@demo.post("/login")
def login():
    return _login()


@demo.post("/reset")
def reset():
    return _login(reset=True)


def register_demo(app):
    app.register_blueprint(demo)

    @app.before_request
    def scope_demo_request():
        if request.method == "OPTIONS" or request.path.startswith("/demo/"):
            return None
        header = request.headers.get("Authorization", "")
        if header.startswith("Bearer "):
            try:
                claims = decode_token(header[7:])
            except (PyJWTError, JWTExtendedException, ValueError, TypeError):
                claims = {}
            session_id = claims.get("demo_session")
            if session_id is not None:
                if not app.config.get("DEMO_ENABLED", True) or demo_session_folder(session_id) is None:
                    return jsonify(message="Your demo workspace has expired. Start a new demo."), 401
                g.demo_session = session_id
                if request.path.startswith(("/auth/login", "/auth/register/")):
                    return jsonify(message="Use the demo role switcher to change accounts."), 403
                if request.method in {"POST", "PUT", "PATCH", "DELETE"} and request.path.startswith(("/admin/", "/student/", "/company/")):
                    if not _consume_mutation_quota(session_id):
                        return jsonify(message="This demo workspace reached its edit or upload limit. Reset to continue."), 429

        if app.config.get("DEMO_ONLY", False) and not is_demo_session():
            # Export URLs are individually signed, and health checks and app
            # assets do not access account data.
            if request.path.startswith(("/admin/", "/student/", "/company/", "/auth/")):
                return jsonify(message="Choose a demo role to open the portfolio preview."), 401
        return None

    @app.teardown_appcontext
    def close_demo_engine(_error):
        if "demo_engine" in g:
            db.session.remove()
            g.pop("demo_engine").dispose()
