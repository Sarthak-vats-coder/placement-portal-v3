import os
from flask import Flask, request
from flask_restful import Api
from flask_jwt_extended import JWTManager
from flask_cors import CORS


from config import Config
from extensions import db, redis_client
from models import User, Application
from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from utils.exports import download_export
from utils.create_admin import create_admin_user

from routes.auth import Login, RegisterStudent, RegisterCompany,Me
from routes.admin import  AdminDashboard,AdminStudents,AdminCompanies,AdminJobs,AdminPlacements,AdminStudent,AdminCompany,AdminJobPost,AdminSearch,AdminResume,AdminOfferLetter,AdminApplication,AdminPlacement
from routes.student import StudentApplications, StudentDashboard, StudentApplication,StudentJobPosts, StudentSearch,StudentProfile,StudentJobPost,ApplyForJob,StudentResume,StudentOfferLetter,StudentExportCSV,StudentCompany,StudentHistory
from routes.company import CompanyDashboard, CompanyCreateJob,CompanyApplication,CompanyJobPost,CompanySearch,CompanyResume,CompanyOfferLetter,CompanyExportCSV,CompanyHistory




app = Flask(__name__, static_folder=None)
app.config.from_object(Config)

os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "resumes"), exist_ok=True)
os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "offer_letters"), exist_ok=True)

os.makedirs(app.config["EXPORT_FOLDER"], exist_ok=True)

CORS(app, origins=app.config['CORS_ORIGINS'], expose_headers=['Content-Disposition'])
db.init_app(app)
jwt = JWTManager(app)
from demo import register_demo
register_demo(app)
api = Api(app)

@jwt.token_in_blocklist_loader
def inactive_token(header, payload):
    if payload.get("sub") is None:
        return True
    try:
        user_id = int(payload["sub"])
    except (ValueError, TypeError):
        return True
    user = db.session.get(User, user_id)
    if not user or not user.is_active or user.is_blacklisted or user.role != payload.get("role"):
        return True
    if user.role == "COMPANY":
        return not user.company or user.company.approval_status != "APPROVED"
    if user.role == "STUDENT":
        return user.student is None
    return user.role != "ADMIN"


@app.before_request
def limit_auth_attempts():
    if request.method != "POST" or request.path not in {
        "/auth/login", "/auth/register/student", "/auth/register/company", "/demo/login", "/demo/reset"
    }:
        return None
    # Use the actual remote address unless a trusted proxy has been configured.
    key = f"placement:v3:rate:auth:{request.remote_addr}"
    try:
        with redis_client.pipeline() as pipe:
            pipe.incr(key).expire(key, 60, nx=True)
            attempts = pipe.execute()[0]
        if attempts > (40 if request.path.startswith("/demo/") else 20):
            return {"message": "Too many attempts. Try again in one minute."}, 429
    except RedisError:
        pass


@app.after_request
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    if request.path.startswith(("/auth/", "/demo/", "/student/", "/company/", "/admin/", "/exports/")):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.route("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        db.session.rollback()
        return {"status": "unavailable"}, 503
    return {"status": "ok"}


@app.get("/exports/<token>")
def export_download(token):
    return download_export(token)


api.add_resource(Login, '/auth/login')
api.add_resource(RegisterStudent, '/auth/register/student')
api.add_resource(RegisterCompany, '/auth/register/company')
api.add_resource(Me, '/auth/me')

api.add_resource(AdminDashboard, '/admin/dashboard')
api.add_resource(AdminStudents, '/admin/students')
api.add_resource(AdminCompanies, '/admin/companies')
api.add_resource(AdminJobs, '/admin/jobs')
api.add_resource(AdminPlacements, '/admin/placements')
api.add_resource(AdminStudent, '/admin/student/<int:student_id>')
api.add_resource(AdminCompany, '/admin/company/<int:company_id>')
api.add_resource(AdminJobPost, '/admin/job/<int:job_post_id>')
api.add_resource(AdminSearch, '/admin/search')
api.add_resource(AdminResume, '/admin/resume/<int:student_id>')
api.add_resource(AdminOfferLetter, '/admin/offer-letter/<int:placement_id>')
api.add_resource(AdminApplication, '/admin/application/<int:application_id>')
api.add_resource(AdminPlacement, '/admin/placement/<int:placement_id>')

api.add_resource(StudentDashboard, '/student/dashboard')
api.add_resource(StudentApplication, '/student/application/<int:application_id>')
api.add_resource(StudentJobPosts, '/student/jobs')
api.add_resource(StudentApplications, '/student/applications')
api.add_resource(StudentSearch, '/student/search')
api.add_resource(StudentProfile, '/student/profile')
api.add_resource(StudentJobPost, '/student/job/<int:job_post_id>')
api.add_resource(ApplyForJob, '/student/job/<int:job_post_id>/apply')
api.add_resource(StudentResume, '/student/resume')
api.add_resource(StudentOfferLetter, '/student/offer-letter/<int:placement_id>')
api.add_resource(StudentExportCSV, '/student/export-csv')
api.add_resource(StudentCompany, '/student/company/<int:company_id>')
api.add_resource(StudentHistory, '/student/history')

api.add_resource(CompanyDashboard, '/company/dashboard')
api.add_resource(CompanyCreateJob, '/company/job/create')
api.add_resource(CompanyJobPost, '/company/job/<int:job_post_id>')
api.add_resource(CompanyApplication, '/company/job/application/<int:application_id>')
api.add_resource(CompanySearch, '/company/search')
api.add_resource(CompanyResume, '/company/resume/<int:student_id>')
api.add_resource(CompanyOfferLetter, '/company/offer-letter/<int:placement_id>')
api.add_resource(CompanyExportCSV, '/company/export-csv')
api.add_resource(CompanyHistory, '/company/history')
with app.app_context():
    if not app.config["PRODUCTION"]:
        db.create_all()
        # Bring legacy local databases up to the application uniqueness constraint.
        for index in Application.__table__.indexes:
            if index.unique:
                index.create(bind=db.engine, checkfirst=True)
    if not app.config["DEMO_ONLY"]:
        create_admin_user(app.config["ADMIN_EMAIL"], app.config["ADMIN_PASSWORD"])

if __name__ == '__main__':
    app.run(debug=False) 