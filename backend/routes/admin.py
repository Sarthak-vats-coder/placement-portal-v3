import os
from flask_restful import Resource
from flask import request,send_from_directory
from models import Company, db, User, Student, JobPost, Application, Placement
from flask_jwt_extended import jwt_required, get_jwt_identity
from utils.role_decorator import role_required
from utils.cache import set_cache, get_cache, delete_cache
from utils.validation import json_object, deadline_open
from demo import get_upload_folder
from sqlalchemy import func



class AdminDashboard(Resource):

    @jwt_required()
    @role_required("ADMIN")
    def get(self):
        
        cache_key = "admin_dashboard"
        cached_data = get_cache(cache_key)
        if cached_data:
            return cached_data, 200
        
        placement_count = db.session.query(Placement).count()

        student_count = db.session.query(Student).filter(Student.user.has(User.is_active.is_(True)), Student.user.has(User.is_blacklisted.is_(False))).count()
        blacklisted_student_count = db.session.query(Student).filter(Student.user.has(User.is_blacklisted == True)).count()
        approved_company_count = db.session.query(Company).filter(Company.user.has(User.is_blacklisted == False), Company.approval_status == "APPROVED").count()
        pending_company_count = db.session.query(Company).filter(Company.user.has(User.is_blacklisted == False), Company.approval_status == "PENDING").count()
        blacklisted_company_count = db.session.query(Company).filter(Company.user.has(User.is_blacklisted == True)).count()
        active_jobs = JobPost.query.join(Company).join(User).filter(
            JobPost.active_status.is_(True), JobPost.approval_status == "APPROVED",
            Company.approval_status == "APPROVED", User.is_blacklisted.is_(False),
            User.is_active.is_(True)
        ).all()
        active_job_post_count = sum(deadline_open(job.deadline) for job in active_jobs)
        pending_job_post_count = db.session.query(JobPost).filter(JobPost.active_status == True, JobPost.approval_status == "PENDING").count()

        pending_company = db.session.query(Company).filter(Company.approval_status == "PENDING").all()
        pending_job_post = db.session.query(JobPost).filter(JobPost.approval_status == "PENDING").all()

        pending_companies_list = [
            {
                "id": company.id,
                "name": company.name,
                "email": company.user.email,
                "approval_status": company.approval_status
            }
            for company in pending_company
        ]
        
        
        pending_job_posts_list = [
            {
                "id": job_post.id,
                "title": job_post.title,
                "company_name": job_post.company.name,
                "position": job_post.position,
                "active_status": job_post.active_status,
                "approval_status": job_post.approval_status
            }
            for job_post in pending_job_post
        ]

        status_counts = dict(db.session.query(Application.status, func.count(Application.id)).group_by(Application.status).all())
        response = {
            "application_status_counts": {status: status_counts.get(status, 0) for status in
                                          ("APPLIED", "SHORTLISTED", "INTERVIEW_SCHEDULED", "SELECTED", "PLACED", "REJECTED")},
            "pending_companies": pending_companies_list,
            "pending_job_posts": pending_job_posts_list,
            "students": {
                "active": student_count,
                "blacklisted": blacklisted_student_count
                },
                "companies": {
                    "approved": approved_company_count,
                    "pending": pending_company_count,
                    "blacklisted": blacklisted_company_count
                },
                "jobs": {
                    "active": active_job_post_count,
                    "pending": pending_job_post_count   
                },
                "placements": {
                    "total": placement_count
                }
        }

        set_cache(cache_key, response)
        return response, 200
    
class AdminStudents(Resource):

    @jwt_required()
    @role_required("ADMIN")
    def get(self):

        cache_key = "admin_students"
        cached_data = get_cache(cache_key)
        if cached_data:
            return cached_data, 200
        
        students = db.session.query(Student).all()

        student_list = [
            {
                "id": student.id,
                "name": student.name,
                "email": student.user.email,
                "is_active": student.user.is_active,
                "is_blacklisted": student.user.is_blacklisted,
            }
            for student in students
        ]

        response = {"students": student_list}
        set_cache(cache_key, response)
        return response, 200


class AdminCompanies(Resource):
    @jwt_required()
    @role_required("ADMIN")
    def get(self):

        cache_key = "admin_companies"
        cached_data = get_cache(cache_key)
        if cached_data:
            return cached_data, 200
        
        companies = db.session.query(Company).all()
        companies_list = [
            {
                "id": company.id,
                "name": company.name,
                "email": company.user.email,
                "approval_status": company.approval_status,
                "is_blacklisted": company.user.is_blacklisted,  
            }
            for company in companies
        ]

        response = {"companies": companies_list}
        set_cache(cache_key, response)
        return response, 200
    

    
class AdminJobs(Resource):
    @jwt_required()
    @role_required("ADMIN")
    def get(self):

        cache_key = "admin_jobs"
        cached_data = get_cache(cache_key)
        if cached_data:
            return cached_data, 200

        job_posts = db.session.query(JobPost).all()
        job_post_list = [
            {
                "id": job_post.id,
                "title": job_post.title,
                "company_name": job_post.company.name,
                "position": job_post.position,
                "active_status": job_post.active_status,
                "approval_status": job_post.approval_status
            }
            for job_post in job_posts
        ]
        response = {"job_posts": job_post_list}
        set_cache(cache_key, response)
        return response, 200


    

class AdminPlacements(Resource):
    @jwt_required()
    @role_required("ADMIN")
    def get(self):

        cache_key = "admin_placements"
        cached_data = get_cache(cache_key)
        if cached_data:
            return cached_data, 200
        
        placements = db.session.query(Placement).all()
        placement_list = [
            {
                "id": placement.id,
                "student_name": placement.student.name,
                "company_name": placement.company.name,
                "position": placement.position,
                "salary": placement.salary,
                "joining_date": placement.joining_date.isoformat(),
            }
            for placement in placements
        ]
        response = {"placements": placement_list}
        set_cache("admin_placements", response)
        return response, 200

class AdminStudent(Resource):

    @jwt_required()
    @role_required("ADMIN")
    def get(self, student_id):

        cache_key = f"admin_student_{student_id}"
        cached_data = get_cache(cache_key)
        if cached_data:
            return cached_data, 200
        
        student = db.session.query(Student).get(student_id)
        if not student:
            return {"message": "Student not found."}, 404

        applications = db.session.query(Application).filter_by(student_id=student_id).all()
        application_list = [
            {
                "application_id": application.id,
                "job_title": application.job_post.title,
                "company_name": application.job_post.company.name,
                "status": application.status,
                "application_date": application.application_date.isoformat(),
            }
            for application in applications
        ]

        response = {
            "student": student.to_json(),
            "applications": application_list
        }
        set_cache(cache_key, response)
        return response, 200

    @jwt_required()
    @role_required("ADMIN")
    def put(self, student_id):
        student = db.session.query(Student).get(student_id)
        if not student:
            return {"message": "Student not found."}, 404

        data = json_object(request)
        if data is None:
            return {"message": "Expected an object."}, 400
        is_blacklisted = data.get("is_blacklisted")

        if is_blacklisted is not None and not isinstance(is_blacklisted, bool):
            return {"message": "is_blacklisted must be boolean."}, 400
        if is_blacklisted is not None:
            student.user.is_blacklisted = is_blacklisted

        db.session.commit()

        delete_cache(
            "admin_dashboard",
            "admin_students",
            f"admin_student_{student_id}") 

        return {"message": "Student updated successfully."}, 200
    
class AdminCompany(Resource):
    @jwt_required()
    @role_required("ADMIN")
    def get(self, company_id):

        cache_key = f"admin_company_{company_id}"
        cached_data = get_cache(cache_key)
        if cached_data:
            return cached_data, 200
        
        company = db.session.query(Company).get(company_id)
        job_posts = db.session.query(JobPost).filter_by(company_id=company_id).all()

        if not company:
            return {"message": "Company not found."}, 404

        job_posts_list = [
            {
                "id": job_post.id,
                "title": job_post.title,
                "position": job_post.position,
                "active_status": job_post.active_status,
                "approval_status": job_post.approval_status
            }
            for job_post in job_posts
        ]
        response = {
            "company": company.to_json(),
            "job_posts": job_posts_list
        }
        set_cache(cache_key, response)
        return response, 200

    @jwt_required()
    @role_required("ADMIN")
    def put(self, company_id):

        company = db.session.query(Company).get(company_id)

        if not company:
            return {"message": "Company not found."}, 404

        data = json_object(request)
        if data is None:
            return {"message": "Expected an object."}, 400
        approval_status = data.get("approval_status")
        is_blacklisted = data.get("is_blacklisted")

        if approval_status is not None:
            if approval_status not in {"APPROVED", "PENDING", "REJECTED"}:
                return {"message": "Invalid approval status."}, 400
            company.approval_status = approval_status
        if is_blacklisted is not None and not isinstance(is_blacklisted, bool):
            return {"message": "is_blacklisted must be boolean."}, 400
        if is_blacklisted is not None:
            company.user.is_blacklisted = is_blacklisted

        db.session.commit()
        
        cache_keys_to_delete = ["admin_dashboard",
            "admin_companies",
            f"admin_company_{company_id}",
            f"company_dashboard_{company_id}",]
        students = db.session.query(Student).all()
        for student in students:
            cache_keys_to_delete.append(f"student_job_posts_{student.id}")
            cache_keys_to_delete.append(f"student_dashboard_{student.id}")
        delete_cache(*cache_keys_to_delete)

        return {"message": "Company updated successfully."}, 200
    
class AdminApplication(Resource):
    @jwt_required()
    @role_required("ADMIN")
    def get(self, application_id):

        cache_key = f"admin_application_{application_id}"
        cached_data = get_cache(cache_key)
        if cached_data:
            return cached_data, 200
        
        application = db.session.query(Application).get(application_id)
        if not application:
            return {"message": "Application not found."}, 404
        
        job_post = db.session.query(JobPost).get(application.job_post_id)
        company = db.session.query(Company).get(job_post.company_id) 
        student = db.session.query(Student).get(application.student_id)
        placement = db.session.query(Placement).filter(Placement.application_id == application.id).first()

        application_data = {
            "application_date": application.application_date.isoformat(),
            "interview_date": application.interview_date.isoformat() if application.interview_date else None,
            "interview_time": application.interview_time.isoformat() if application.interview_time else None,
            "meeting_link": application.meeting_link,
            "feedback": application.feedback,
            "status": application.status,}

        response = {
            "application": application_data, 
            "job_post": job_post.to_json(),
            "student": student.to_json(),
            "company": company.to_json(),
            "placement": placement.to_json() if placement else None
            }
        set_cache(cache_key, response)
        return response, 200
    
class AdminJobPost(Resource):

    @jwt_required()
    @role_required("ADMIN")
    def get(self, job_post_id):

        cache_key = f"admin_job_post_{job_post_id}"
        cached_data = get_cache(cache_key)
        if cached_data:
            return cached_data, 200
        
        job_post = db.session.query(JobPost).get(job_post_id)
        if not job_post:
            return {"message": "Job post not found."}, 404
        
        applications = db.session.query(Application).filter_by(job_post_id=job_post_id).all()

        application_list = [
            {
                "application_id": application.id,
                "job_title": application.job_post.title,
                "student_name": application.student.name,
                "status": application.status,
                "application_date": application.application_date.isoformat(),
            }
            for application in applications
        ]

        response = {
            "job_post": job_post.to_json(),
            "applications": application_list
        }
        set_cache(cache_key, response)
        return response, 200

    @jwt_required()
    @role_required("ADMIN")
    def put(self, job_post_id):

        job_post = db.session.query(JobPost).get(job_post_id)
        if not job_post:
            return {"message": "Job post not found."}, 404

        data = json_object(request)
        if data is None:
            return {"message": "Expected an object."}, 400
        active_status = data.get("active_status")
        approval_status = data.get("approval_status")
        allowed_approval_statuses = ["APPROVED", "REJECTED", "PENDING"]
        if active_status is not None:
            if not isinstance(active_status, bool):
                return {"message": "active_status must be boolean."}, 400
            job_post.active_status = active_status

        if approval_status is not None :
            if approval_status not in allowed_approval_statuses:
                return {"message": f"Invalid approval status. Allowed values are: {allowed_approval_statuses}"}, 400
            job_post.approval_status = approval_status

        db.session.commit()
        students = db.session.query(Student).filter(Student.id.in_([app.student_id for app in job_post.applications])).all()
        cache_keys_to_delete = ["admin_dashboard",
            "admin_jobs",
            f"admin_job_post_{job_post_id}",
            f"company_job_post_{job_post_id}",
            f"company_dashboard_{job_post.company_id}"
        ]
        for student in students:
            cache_keys_to_delete.append(f"student_job_posts_{student.id}")
        delete_cache(*cache_keys_to_delete)
        return {"message": "Job post updated successfully."}, 200
    
class AdminPlacement(Resource):
    @jwt_required()
    @role_required("ADMIN")
    def get(self, placement_id):
        
        placement = db.session.query(Placement).get(placement_id)
        if not placement:
            return {"message": "Placement not found."}, 404

        response = {
            "placement": placement.to_json() 
        }
        return response, 200
    


class AdminSearch(Resource):
    @jwt_required()
    @role_required("ADMIN")
    def get(self):
        query = request.args.get('query')
        if not query:
            return {"message": "Query parameter is required"}, 400

        students = db.session.query(Student).filter(Student.name.ilike(f'%{query}%')).all()
        student_results = [{"id": student.id, "name": student.name, "email": student.user.email} for student in students]

        companies = db.session.query(Company).filter(Company.name.ilike(f'%{query}%')).all()
        company_results = [{"id": company.id, "name": company.name, "email": company.user.email} for company in companies]

        return {
            "students": student_results,
            "companies": company_results
        }, 200
    
class AdminResume(Resource):
    @jwt_required()
    @role_required("ADMIN")
    def get(self, student_id):
        student = Student.query.get(student_id)
        if not student:
            return {"message": "Student not found."}, 404

        if not student.resume:
            return {"message": "Resume not found."}, 404

        return send_from_directory(os.path.join(get_upload_folder(),"resumes"),student.resume,as_attachment=True)
    
class AdminOfferLetter(Resource):
    @jwt_required()
    @role_required("ADMIN")
    def get(self, placement_id):
        placement = Placement.query.get(placement_id)
        if not placement or not placement.offer_letter:
            return {"message": "Placement not found."}, 404
        
        return send_from_directory(os.path.join(get_upload_folder(),"offer_letters"),placement.offer_letter,as_attachment=True)
    

    