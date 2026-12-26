import os
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from demo import get_upload_folder, is_demo_session
from utils.uploads import validate_document, save_document, remove_document
from utils.validation import json_object, nonempty_string, valid_url, deadline_open
from utils.exports import create_export
from flask_restful import Resource
from datetime import datetime, time, timezone
from flask import request, send_from_directory
from models import Company, db, Student, JobPost, Application, Placement
from flask_jwt_extended import jwt_required, get_jwt_identity
from utils.role_decorator import role_required
from utils.cache import set_cache, get_cache,delete_cache

class CompanyDashboard(Resource):
    @jwt_required()
    @role_required("COMPANY")
    def get(self):
        user_id = get_jwt_identity()
        company = db.session.query(Company).filter_by(user_id=user_id).first()

        cache_key = f"company_dashboard_{company.id}"
        cached_data = get_cache(cache_key)
        if cached_data:
            return cached_data, 200

        job_posts = db.session.query(JobPost).filter_by(company_id=company.id).all()
        application_counts = dict(db.session.query(Application.job_post_id, func.count(Application.id)).join(JobPost).filter(
            JobPost.company_id == company.id
        ).group_by(Application.job_post_id).all())
        status_counts = dict(db.session.query(Application.status, func.count(Application.id)).join(JobPost).filter(
            JobPost.company_id == company.id
        ).group_by(Application.status).all())
        job_post_list = [ {
                "id": job_post.id,
                "title": job_post.title,
                "position": job_post.position,
                "active_status": job_post.active_status,
                "approval_status": job_post.approval_status,
                "application_count": application_counts.get(job_post.id, 0),
                "deadline": job_post.deadline.isoformat(),
                "location": job_post.location,
            }for job_post in job_posts]


        shortlisted_applications = db.session.query(Application).join(JobPost).filter(JobPost.company_id == company.id , Application.status == "SHORTLISTED").all()
        shortlisted_list = []
        for shortlisted_application in shortlisted_applications:
            student = db.session.query(Student).get(shortlisted_application.student_id)
            shortlisted_data = {
                "id": shortlisted_application.id,
                "student_name": student.name,
                "job_title": shortlisted_application.job_post.title,
                "position": shortlisted_application.job_post.position,
                "status": shortlisted_application.status,

            }
            shortlisted_list.append(shortlisted_data)

        response = {
            "company": company.to_json(),
            "application_status_counts": status_counts,
            "job_posts": job_post_list,
            "shortlisted_applications": shortlisted_list
        }
        set_cache(cache_key, response)
        return response, 200

class CompanyCreateJob(Resource):

    @jwt_required()
    @role_required("COMPANY")
    def post(self):

        data = json_object(request)
        if data is None:
            return {"message": "Expected an object."}, 400

        user_id = get_jwt_identity()
        company = db.session.query(Company).filter_by(user_id=user_id).first()

        if not company or company.approval_status != "APPROVED" or company.user.is_blacklisted:
            return {"message": "Company not found or not approved."}, 404


        limits = {"title": 150, "position": 150, "description": 5000, "eligibility": 5000,
                  "required_skills": 5000, "experience_required": 50, "benefits": 5000,
                  "location": 150, "salary_range": 100}
        for field, limit in limits.items():
            if not nonempty_string(data.get(field), limit):
                return {"message": f"{field.replace('_', ' ').capitalize()} is required."}, 400
        title = data.get("title")
        description = data.get("description")
        position = data.get("position")
        eligibility = data.get("eligibility")
        required_skills = data.get("required_skills")
        experience_required = data.get("experience_required")
        benefits = data.get("benefits")
        location = data.get("location")
        salary_range = data.get("salary_range")

        deadline_str = data.get("deadline")
        try:
            deadline = datetime.fromisoformat(deadline_str)
            if len(deadline_str) == 10:
                deadline = datetime.combine(deadline.date(), time.max, tzinfo=timezone.utc)
            if deadline.tzinfo is None:
                deadline = deadline.replace(tzinfo=timezone.utc)
            if not deadline_open(deadline):
                raise ValueError()
        except (ValueError, TypeError):
            return {"message": "Provide a valid future application deadline."}, 400

        new_job_post = JobPost(
            company_id=company.id,
            title=title,
            description=description,
            position=position,
            eligibility=eligibility,
            required_skills=required_skills,
            experience_required=experience_required,
            benefits=benefits,
            location=location,
            salary_range=salary_range,
            deadline=deadline,
            active_status=True
        )

        db.session.add(new_job_post)
        db.session.commit()

        delete_cache("admin_dashboard",
                     f"admin_job_post_{new_job_post.id}",
                     "admin_jobs",
                     f"company_dashboard_{company.id}",
                     f"company_job_post_{new_job_post.id}")

        job_post_data = {
            "id": new_job_post.id,
            "title": new_job_post.title,
            "position": new_job_post.position,
            "description": new_job_post.description,
            "eligibility": new_job_post.eligibility,
            "required_skills": new_job_post.required_skills,
            "experience_required": new_job_post.experience_required,
            "benefits": new_job_post.benefits,
            "location": new_job_post.location,
            "salary_range": new_job_post.salary_range,
            "deadline": new_job_post.deadline.isoformat(),
            "approval_status": new_job_post.approval_status,
            "active_status": new_job_post.active_status
        }

        return {"message": "Job post created successfully.", "job_post": job_post_data}, 201
    
class CompanyJobPost(Resource):

    @jwt_required()
    @role_required("COMPANY")
    def get(self, job_post_id):

        
        user_id = get_jwt_identity()
        company = db.session.query(Company).filter_by(user_id=user_id).first()
        
        job_post = db.session.query(JobPost).get(job_post_id)
        if not job_post or job_post.company_id != company.id:
            return {"message": "Job post not found or does not belong to the company."}, 404

        cache_key = f"company_job_post_{job_post_id}"
        cached_data = get_cache(cache_key)
        if cached_data:
            return cached_data, 200
        job_post_data = {
            "id": job_post.id,
            "title": job_post.title,
            "description": job_post.description,
            "eligibility": job_post.eligibility,
            "location": job_post.location,
            "salary_range": job_post.salary_range,
            "deadline": job_post.deadline.isoformat(),
            "position": job_post.position,
            "active_status": job_post.active_status,
            "approval_status": job_post.approval_status
        }

        applications = db.session.query(Application).filter_by(job_post_id=job_post.id).all()
        application_list = [ {
                "application_id": application.id,
                "student_name": application.student.name,
                "student_email": application.student.user.email,
                "job_title": application.job_post.title,
                "status": application.status,
                "application_date": application.application_date.isoformat(),
            }
            for application in applications]

        response = {
            "job_post": job_post_data,
            "applications": application_list
        }
        set_cache(cache_key, response)
        return response, 200
    
    @jwt_required()
    @role_required("COMPANY")
    def put(self, job_post_id):

        user_id = get_jwt_identity()
        company = db.session.query(Company).filter_by(user_id=user_id).first()

        job_post = db.session.query(JobPost).get(job_post_id)
        if not job_post or job_post.company_id != company.id:
            return {"message": "Job post not found or does not belong to the company."}, 404
        
        data = json_object(request)
        if data is None or not isinstance(data.get("active_status"), bool):
            return {"message": "active_status must be boolean."}, 400
        active_status = data["active_status"]
        if active_status is not None:
            job_post.active_status = active_status
            db.session.commit()

            delete_cache(
                "admin_dashboard",
                f"admin_job_post_{job_post.id}",
                "admin_jobs",
                f"company_dashboard_{company.id}",
                f"company_job_post_{job_post.id}"
            )
        return {"message": "Job post updated successfully."}, 200


class CompanyApplication(Resource):

    @jwt_required()
    @role_required("COMPANY")
    def get(self, application_id):

        
        user_id = get_jwt_identity()
        company = db.session.query(Company).filter_by(user_id=user_id).first()

        application = db.session.query(Application).get(application_id)
        if not application or application.job_post.company_id != company.id:
            return {"message": "Application not found or does not belong to the company."}, 404

        cache_key = f"company_application_{application_id}"
        cached_data = get_cache(cache_key)
        if cached_data:
            return cached_data, 200
        
        placement = db.session.query(Placement).filter_by(application_id=application.id).first()
        application_data = {
            "id": application.id,
            "student_id": application.student_id,
            "student_name": application.student.name,
            "student_email": application.student.user.email,
            "student_phone": application.student.phone_no,
            "student_skills": application.student.skills,
            "student_experience": application.student.experience,
            "student_resume": application.student.resume ,

            "application_date": application.application_date.isoformat(),
            "placement_id": placement.id if placement else None,
            "offer_letter": placement.offer_letter if placement else None,

            "status": application.status,
            "interview_date": application.interview_date.isoformat() if application.interview_date else None,
            "interview_time": application.interview_time.isoformat() if application.interview_time else None,
            "meeting_link": application.meeting_link if application.meeting_link else None,
            "feedback": application.feedback
        }

        response = {"application": application_data}
        set_cache(cache_key, response)
        return response, 200


    @jwt_required()
    @role_required("COMPANY")
    def put(self, application_id):

        user_id = get_jwt_identity()
        company = db.session.query(Company).filter_by(user_id=user_id).first()

        application = db.session.query(Application).get(application_id)
        if not application or application.job_post.company_id != company.id:
            return {"message": "Application not found or does not belong to the company."}, 404

        data = request.form
        status = data.get("status")
        transitions = {
            "APPLIED": {"SHORTLISTED", "REJECTED"},
            "SHORTLISTED": {"INTERVIEW_SCHEDULED", "REJECTED"},
            "INTERVIEW_SCHEDULED": {"SELECTED", "REJECTED"},
            "SELECTED": {"PLACED"},
            "REJECTED": set(),
            "PLACED": set(),
        }
        previous_status = application.status
        if status not in transitions.get(previous_status, set()):
            return {"message": "This application status transition is not permitted."}, 409
        changes = {"status": status}
        saved_file = None
        offer_folder = os.path.join(get_upload_folder(), "offer_letters")

        if status == "INTERVIEW_SCHEDULED":
            try:
                interview_date = datetime.fromisoformat(data.get("interview_date")).date()
                interview_time = time.fromisoformat(data.get("interview_time"))
                meeting_link = data.get("meeting_link")
                if not valid_url(meeting_link):
                    raise ValueError()
            except (TypeError, ValueError):
                return {"message": "Provide a valid interview date, time and meeting link."}, 400
            changes.update(interview_date=interview_date, interview_time=interview_time, meeting_link=meeting_link)
        elif status == "PLACED":
            if application.placement is not None:
                return {"message": "This application already has a placement."}, 409
            try:
                joining_date = datetime.fromisoformat(data.get("joining_date")).date()
                offer_letter_file = request.files.get("offer_letter")
                extension = validate_document(offer_letter_file, "offer letter")
            except (TypeError, ValueError):
                return {"message": "Provide a valid joining date and PDF, DOC, or DOCX offer letter."}, 400
        else:
            feedback = data.get("feedback", "")
            if len(feedback) > 5000:
                return {"message": "Feedback exceeds 5000 characters."}, 400
            changes["feedback"] = feedback

        student = db.session.get(Student, application.student_id)
        try:
            changed = db.session.query(Application).filter(
                Application.id == application.id, Application.status == previous_status
            ).update(changes, synchronize_session=False)
            if not changed:
                db.session.rollback()
                return {"message": "Application status changed. Reload and retry."}, 409
            if status == "PLACED":
                saved_file = save_document(offer_letter_file, offer_folder, extension, f"offer_letter_{application.id}")
                new_placement = Placement(
                    student_id=application.student_id,
                    company_id=application.job_post.company_id,
                    application_id=application.id,
                    job_post_id=application.job_post_id,
                    position=application.job_post.position,
                    salary=application.job_post.salary_range,
                    joining_date=joining_date,
                    offer_letter=saved_file
                )
                db.session.add(new_placement)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            remove_document(offer_folder, saved_file)
            return {"message": "Application was updated by another request."}, 409
        except Exception:
            db.session.rollback()
            remove_document(offer_folder, saved_file)
            raise

        delete_cache(
            "admin_dashboard",
                     "admin_placements",
                     f"admin_student_{student.id}",
                     f"admin_job_post_{application.job_post_id}",
                     f"student_dashboard_{student.id}",
                     f"company_dashboard_{application.job_post.company_id}",
                     f"company_job_post_{application.job_post_id}",
                     f"company_application_{application.id}",
                     f"student_application_{application_id}"
        )

        job_post = db.session.query(JobPost).get(application.job_post_id)
        application_data = {
            "application_id": application.id,
            "student_name": student.name,
            "student_email": student.user.email,
            "job_title": job_post.title,
            "status": application.status,
            "application_date": application.application_date.isoformat(),
        }
        return {"message": "Application updated successfully.", "application": application_data}, 200
    
class CompanySearch(Resource):

    @jwt_required()
    @role_required("COMPANY")
    def get(self):

        query = request.args.get('query', '')
        if not query:
            return {"message": "Query parameter is required."}, 400

        company = Company.query.filter_by(user_id=get_jwt_identity()).first()
        job_posts = JobPost.query.filter(
            JobPost.company_id == company.id,
            JobPost.title.ilike(f'%{query}%')
        ).all()
        job_post_results = [
            {
             "id": job_post.id, 
             "title": job_post.title, 
             "description": job_post.description, 
             "position": job_post.position
             } 
             for job_post in job_posts
        ]

        return {"job_posts": job_post_results}, 200
    
class CompanyOfferLetter(Resource):

    @jwt_required()
    @role_required("COMPANY")
    def get(self, placement_id):

        user_id = get_jwt_identity()
        company = db.session.query(Company).filter_by(user_id=user_id).first()
        
        placement = db.session.query(Placement).filter_by(id=placement_id).first()
        if not placement or not placement.offer_letter or placement.company_id != company.id:
            return {"message": "Placement not found."}, 404
        
        return send_from_directory(os.path.join(get_upload_folder(),"offer_letters"),placement.offer_letter,as_attachment=True)

class CompanyResume(Resource):

    @jwt_required()
    @role_required("COMPANY")
    def get(self, student_id):
        
        student = db.session.query(Student).filter_by(id=student_id).first()
        application = db.session.query(Application).join(JobPost).filter(Application.student_id == student_id,JobPost.company_id == db.session.query(Company).filter_by(user_id=get_jwt_identity()).first().id).first()
        if not application:
            return {"message": "Student has not applied for any job of this company."}, 403
        if not student or not student.resume:
            return {"message": "Student or resume not found."}, 404
        
        return send_from_directory(os.path.join(get_upload_folder(),"resumes"),student.resume,as_attachment=True)
    

class CompanyExportCSV(Resource):

    @jwt_required()
    @role_required("COMPANY")
    def post(self):

        user_id = get_jwt_identity()
        company = db.session.query(Company).filter_by(user_id=user_id).first()

        if is_demo_session():
            return {"message": "Your demo export is ready.", "download_url": create_export("COMPANY", company)}, 200
        from tasks import export_company_csv
        try:
            export_company_csv.delay(company.id)
        except Exception:
            return {"message": "The export service is temporarily unavailable."}, 503

        return {
            "message": "Export started. You'll receive an email once it's ready."
        }, 202

class CompanyHistory(Resource):

    @jwt_required()
    @role_required("COMPANY")
    def get(self):

        user_id = get_jwt_identity()
        company = db.session.query(Company).filter_by(user_id=user_id).first()

        applications = db.session.query(Application).join(JobPost).filter(JobPost.company_id == company.id).all()
        application_list = [ {
                "id": application.id,
                "student_name": application.student.name,
                "student_email": application.student.user.email,
                "job_title": application.job_post.title,
                "status": application.status,
                "application_date": application.application_date.isoformat(),
                "interview_date": application.interview_date.isoformat() if application.interview_date else None,
            }
            for application in applications]
        return {"applications": application_list}, 200