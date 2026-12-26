import csv
from pathlib import Path
from uuid import uuid4

from flask import current_app, send_from_directory, g
from itsdangerous import URLSafeTimedSerializer, BadSignature
from werkzeug.utils import secure_filename
from models import Application, JobPost


def _safe(value):
    if value is None:
        return ""
    value = str(value)
    if value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="placement-export-v1")


def _folder():
    from demo import get_upload_folder, is_demo_session
    if is_demo_session():
        return Path(get_upload_folder()) / "exports"
    return Path(current_app.config["EXPORT_FOLDER"])


def create_export(role, profile):
    if role == "STUDENT":
        applications = Application.query.filter_by(student_id=profile.id).all()
        headers = ["Job Title", "Company", "Application Date", "Status", "Interview Date", "Interview Time", "Meeting Link"]
        rows = [[item.job_post.title, item.job_post.company.name, item.application_date, item.status,
                 item.interview_date, item.interview_time, item.meeting_link] for item in applications]
    else:
        applications = Application.query.join(JobPost).filter(JobPost.company_id == profile.id).all()
        headers = ["Job", "Student", "Student Email", "Applied Date", "Status", "Interview Date"]
        rows = [[item.job_post.title, item.student.name, item.student.user.email, item.application_date, item.status,
                 item.interview_date] for item in applications]
    folder = _folder()
    folder.mkdir(parents=True, exist_ok=True)
    filename = f"{role.lower()}-export-{uuid4().hex}.csv"
    with (folder / filename).open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerows([_safe(value) for value in row] for row in rows)
    token = _serializer().dumps({"filename": filename, "demo_session": getattr(g, "demo_session", None)})
    return f"/exports/{token}"


def download_export(token):
    try:
        payload = _serializer().loads(token, max_age=24 * 3600)
    except BadSignature:
        return {"message": "The download link is invalid or has expired."}, 404
    filename = payload.get("filename")
    if not filename or secure_filename(filename) != filename or not filename.endswith(".csv"):
        return {"message": "The download link is invalid."}, 404
    session = payload.get("demo_session")
    if session:
        from demo import demo_session_folder
        folder = demo_session_folder(session)
        if folder is None:
            return {"message": "The demo session has expired."}, 404
        # Session storage can have a dedicated uploads subdirectory.
        folder = Path(folder) / "uploads" / "exports"
    else:
        if current_app.config.get("DEMO_ONLY"):
            return {"message": "The download link is invalid."}, 404
        folder = Path(current_app.config["EXPORT_FOLDER"])
    return send_from_directory(folder, filename, as_attachment=True, max_age=0)
