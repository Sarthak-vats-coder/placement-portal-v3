"""Run from backend with: python -m unittest discover -s tests -v."""

import importlib
from contextlib import contextmanager
from io import BytesIO
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


class MemoryCache:
    """A small Redis-compatible test double for exercising cache ownership."""

    def __init__(self):
        self.values = {}

    def get(self, key):
        return self.values.get(key)

    def setex(self, key, _seconds, value):
        self.values[key] = value

    def incr(self, key):
        value = int(self.values.get(key, "0")) + 1
        self.values[key] = str(value)
        return value

    @contextmanager
    def pipeline(self):
        cache = self

        class Pipeline:
            def __init__(self):
                self.operations = []

            def incr(self, key):
                self.operations.append(lambda: cache.incr(key))
                return self

            def expire(self, _key, _seconds):
                return self

            def execute(self):
                return [operation() for operation in self.operations]

        yield Pipeline()


class DemoIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temporary.cleanup)
        root = Path(cls.temporary.name)
        # All persistence belongs to this test run. A real Redis installation
        # or SMTP server is neither contacted nor required.
        env = patch.dict(os.environ, {
            "APP_ENV": "testing", "PRODUCTION": "0",
            "DEMO_ONLY": "1", "DEMO_ENABLED": "1",
            "DEMO_STORAGE_FOLDER": str(root / "demo"),
            "DEMO_SESSION_MINUTES": "10", "DEMO_MAX_SESSIONS": "30",
            "DATABASE_URL": f"sqlite:///{(root / 'live.sqlite').as_posix()}",
            "UPLOAD_FOLDER": str(root / "uploads"),
            "EXPORT_FOLDER": str(root / "exports"),
            "SECRET_KEY": "test-secret-only-abcdefghijklmnopqrstuvwxyz",
            "JWT_SECRET_KEY": "test-jwt-only-abcdefghijklmnopqrstuvwxyz",
            "REDIS_URL": "redis://127.0.0.1:1/0",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        app_module = importlib.import_module("app")
        cls.app = app_module.app
        cls.app.config["TESTING"] = True
        from extensions import db
        cls.db = db

    @classmethod
    def tearDownClass(cls):
        with cls.app.app_context():
            cls.db.engine.dispose()

    def setUp(self):
        self.client = self.app.test_client()
        self.cache = MemoryCache()
        cache = patch("utils.cache.redis_client", self.cache)
        cache.start()
        self.addCleanup(cache.stop)

    def login(self, role, session=None, reset=False):
        route = "/demo/reset" if reset else "/demo/login"
        payload = {"role": role}
        if session is not None:
            payload["session"] = session
        response = self.client.post(route, json=payload)
        self.assertEqual(response.status_code, 200, response.json)
        return response.json

    @staticmethod
    def headers(identity):
        return {"Authorization": f"Bearer {identity['access_token']}"}

    def test_each_role_is_denied_other_dashboards(self):
        dashboards = {
            "ADMIN": "/admin/dashboard",
            "COMPANY": "/company/dashboard",
            "STUDENT": "/student/dashboard",
        }
        for role in dashboards:
            headers = self.headers(self.login(role))
            for owner, path in dashboards.items():
                if owner != role:
                    with self.subTest(role=role, path=path):
                        self.assertEqual(self.client.get(path, headers=headers).status_code, 403)

    def test_preview_is_seeded_and_uses_real_api(self):
        admin = self.login("ADMIN")
        dashboard = self.client.get("/admin/dashboard", headers=self.headers(admin))
        self.assertEqual(dashboard.status_code, 200)
        self.assertEqual(dashboard.json["students"]["active"], 12)
        self.assertEqual(dashboard.json["placements"]["total"], 4)
        self.assertGreater(len(dashboard.json["pending_companies"]), 0)

        student = self.login("STUDENT", admin["demo_session"])
        self.assertEqual(student["demo_session"], admin["demo_session"])
        profile = self.client.get("/student/profile", headers=self.headers(student))
        self.assertEqual(profile.json["student"]["name"], "Ananya Sharma")
        with self.client.get("/student/resume", headers=self.headers(student)) as resume:
            self.assertEqual(resume.status_code, 200)
            self.assertTrue(resume.data.startswith(b"%PDF"))

        recruiter = self.login("COMPANY", admin["demo_session"])
        company = self.client.get("/company/dashboard", headers=self.headers(recruiter))
        self.assertEqual(company.status_code, 200)
        self.assertEqual(company.json["company"]["name"], "Northstar Labs")
        self.assertTrue(company.json["shortlisted_applications"])

    def test_changes_and_cached_data_are_isolated_between_visitors(self):
        first = self.login("STUDENT")
        second = self.login("STUDENT")
        first_headers = self.headers(first)
        second_headers = self.headers(second)
        self.assertNotEqual(first["demo_session"], second["demo_session"])

        for headers in (first_headers, second_headers):
            response = self.client.get("/student/dashboard", headers=headers)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(response.json["applied_jobs"]), 6)

        response = self.client.post("/student/job/5/apply", headers=first_headers)
        self.assertEqual(response.status_code, 201, response.json)
        duplicate = self.client.post("/student/job/5/apply", headers=first_headers)
        self.assertEqual(duplicate.status_code, 400)
        first_dashboard = self.client.get("/student/dashboard", headers=first_headers)
        second_dashboard = self.client.get("/student/dashboard", headers=second_headers)
        self.assertEqual(len(first_dashboard.json["applied_jobs"]), 7)
        self.assertEqual(len(second_dashboard.json["applied_jobs"]), 6)

        edited = self.client.put("/student/profile", headers=first_headers, json={"name": "Sample Edited"})
        self.assertEqual(edited.status_code, 200)
        admin = self.login("ADMIN", first["demo_session"])
        admin_detail = self.client.get("/admin/student/1", headers=self.headers(admin))
        self.assertEqual(admin_detail.json["student"]["name"], "Sample Edited")
        other_profile = self.client.get("/student/profile", headers=second_headers)
        self.assertEqual(other_profile.json["student"]["name"], "Ananya Sharma")

        from models import User
        with self.app.app_context():
            self.assertEqual(User.query.count(), 0, "Demo writes must leave the live database untouched")

    def test_reset_revokes_old_token_and_export_link(self):
        student = self.login("STUDENT")
        exported = self.client.post("/student/export-csv", headers=self.headers(student))
        self.assertEqual(exported.status_code, 200)
        link = exported.json["download_url"]
        with self.client.get(link) as download:
            self.assertEqual(download.status_code, 200)
            self.assertIn(b"Job Title,Company", download.data)

        reset = self.login("STUDENT", student["demo_session"], reset=True)
        self.assertNotEqual(reset["demo_session"], student["demo_session"])
        self.assertEqual(self.client.get("/student/dashboard", headers=self.headers(student)).status_code, 401)
        self.assertEqual(self.client.get(link).status_code, 404)
        self.assertEqual(self.client.get("/student/dashboard", headers=self.headers(reset)).status_code, 200)
        expired = self.client.post("/demo/login", json={"role": "ADMIN", "session": student["demo_session"]})
        self.assertEqual(expired.status_code, 410)

    def test_cached_details_require_ownership_and_blacklisting_revokes_token(self):
        from flask import g
        from flask_jwt_extended import create_access_token, decode_token
        from models import User

        student = self.login("STUDENT")
        admin = self.login("ADMIN", student["demo_session"])
        authorized = self.client.get("/student/application/1", headers=self.headers(student))
        self.assertEqual(authorized.status_code, 200)

        # Test authorization against a second student in the same workspace,
        # including a detail already cached by its rightful owner.
        with self.app.app_context():
            session_id = decode_token(student["access_token"])["demo_session"]
            g.demo_session = session_id
            other = User.query.filter_by(email="aarav.mehta@preview.example").first()
            foreign_token = create_access_token(identity=str(other.id), additional_claims={
                "role": "STUDENT", "demo_session": session_id,
            })
        denied = self.client.get("/student/application/1", headers={"Authorization": f"Bearer {foreign_token}"})
        self.assertEqual(denied.status_code, 404)

        update = self.client.put("/admin/student/1", headers=self.headers(admin), json={"is_blacklisted": True})
        self.assertEqual(update.status_code, 200)
        revoked = self.client.get("/student/dashboard", headers=self.headers(student))
        self.assertIn(revoked.status_code, (401, 403))

    def test_demo_only_and_malformed_requests(self):
        self.assertEqual(self.client.get("/admin/dashboard").status_code, 401)
        self.assertEqual(self.client.post("/auth/login", json={"email": "test@preview.example", "password": "test"}).status_code, 401)
        self.assertEqual(self.client.post("/demo/login", json={"role": []}).status_code, 400)
        self.assertEqual(self.client.post("/demo/login", json={"role": "ADMIN", "session": "forged"}).status_code, 410)
        student = self.login("STUDENT")
        invalid_file = self.client.post("/student/resume", headers=self.headers(student), data={"resume": (BytesIO(b"invalid"), "resume")})
        self.assertEqual(invalid_file.status_code, 400)

    def test_capacity_and_mutation_budget_allow_reset(self):
        with tempfile.TemporaryDirectory() as root, patch.dict(self.app.config, {
            "DEMO_STORAGE_FOLDER": root, "DEMO_MAX_SESSIONS": 1,
            "DEMO_MAX_MUTATIONS": 1,
        }):
            student = self.login("STUDENT")
            at_capacity = self.client.post("/demo/login", json={"role": "STUDENT"})
            self.assertEqual(at_capacity.status_code, 503)
            first = self.client.put("/student/profile", headers=self.headers(student), json={"name": "Edited"})
            self.assertEqual(first.status_code, 200)
            limited = self.client.put("/student/profile", headers=self.headers(student), json={"name": "Another edit"})
            self.assertEqual(limited.status_code, 429)
            reset = self.login("STUDENT", student["demo_session"], reset=True)
            profile = self.client.get("/student/profile", headers=self.headers(reset))
            self.assertEqual(profile.json["student"]["name"], "Ananya Sharma")


if __name__ == "__main__":
    unittest.main()
