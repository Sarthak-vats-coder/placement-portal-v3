from flask_restful import Resource
from flask import request, send_from_directory
from models import Company, db, Student, JobPost, Application, Placement, User
from sqlalchemy.exc import IntegrityError
from demo import get_upload_folder, is_demo_session
from utils.uploads import validate_document, save_document, remove_document
from utils.validation import json_object, nonempty_string, deadline_open
from utils.exports import create_export
from flask_jwt_extended import jwt_required, get_jwt_identity
from utils.role_decorator import role_required
import os
from utils.cache import set_cache, get_cache,delete_cache

class StudentDashboard(Resource):

    @jwt_required()
    @role_required("STUDENT")
    def get(self):

        user_id = get_jwt_identity()        
        student = db.session.query(Student).filter_by(user_id=user_id).first()
        
        cache_key = f"student_dashboard_{student.id}"
        cached_data = get_cache(cache_key)
        if cached_data:
            return cached_data, 200

        applications = db.session.query(Application).filter_by(student_id=student.id).all()
        applied_jobs = [{
                "id": application.id,
                "title": application.job_post.title,
                "company_name": application.job_post.company.name,
                "position": application.job_post.position,
                "status": application.status
            }for application in applications]
        companies =  db.session.query(Company).filter_by(approval_status="APPROVED").all()
       
        active_companies=[{
            "id": company.id,
            "name": company.name,
            "industry": company.industry,
        }for company in companies if  not company.user.is_blacklisted]

        response = {
            "applied_jobs": applied_jobs,
            "active_companies": active_companies
        }
        set_cache(cache_key, response)
        return response, 200

class StudentResume(Resource):

    @jwt_required()
    @role_required("STUDENT")
    def get(self):
        user_id = get_jwt_identity()
        student = db.session.query(Student).filter_by(user_id=user_id).first()
        if not student or not student.resume:
            return {"message":"Resume not found"},404
        return send_from_directory(os.path.join(get_upload_folder(),"resumes"),student.resume,as_attachment=True)


    @jwt_required()
    @role_required("STUDENT")
    def post(self):

        user_id = get_jwt_identity()
        student = db.session.query(Student).filter_by(user_id=user_id).first()
        if not student:
            return {"message": "Student not found."}, 404
        
        resume = request.files.get("resume")
        try:
            extension = validate_document(resume, "resume")
        except ValueError as error:
            return {"message": str(error)}, 400
        folder = os.path.join(get_upload_folder(), "resumes")
        filename = save_document(resume, folder, extension, f"resume_{student.id}")
        old_resume = student.resume
        try:
            updated = Student.query.filter(Student.id == student.id, Student.resume == old_resume).update(
                {"resume": filename}, synchronize_session=False
            )
            if not updated:
                db.session.rollback()
                remove_document(folder, filename)
                return {"message": "The resume changed during upload. Please retry."}, 409
            db.session.commit()
        except Exception:
            db.session.rollback()
            remove_document(folder, filename)
            raise
        if old_resume != filename:
            remove_document(folder, old_resume)

        applications = db.session.query(Application).filter_by(student_id=student.id).all()
        cache_keys_to_delete = [f"admin_student_{student.id}"]
        for application in applications:
            cache_keys_to_delete.append(f"student_application_{application.id}")
            cache_keys_to_delete.append(f"company_application_{application.id}")
            placement = db.session.query(Placement).filter_by(application_id=application.id).first()
            if placement:
                cache_keys_to_delete.append(f"admin_placement_{placement.id}")
        delete_cache(*cache_keys_to_delete)

        return {"message": "Resume uploaded successfully."}, 200

class StudentApplication(Resource):
    @jwt_required()
    @role_required("STUDENT")
    def get(self, application_id):

        
        user_id = get_jwt_identity()
        student = db.session.query(Student).filter_by(user_id=user_id).first()

        application = db.session.query(Application).get(application_id)
        if not application or application.student_id != student.id:
            return {"message": "Application not found or does not belong to the student."}, 404

        cache_key = f"student_application_{application_id}"
        cached_data = get_cache(cache_key)
        if cached_data:
            return cached_data, 200

        job_post = db.session.query(JobPost).get(application.job_post_id)
        company = db.session.query(Company).get(job_post.company_id) 
        placement = db.session.query(Placement).filter(Placement.application_id == application.id).first()
        application_data = {
            "id": application.id,
            "company_name": company.name,
            "company_email": company.user.email,
            "job_title": job_post.title,
            "job_position": job_post.position,
            "salary_range": job_post.salary_range,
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
    
class StudentCompany(Resource):
    @jwt_required()
    @role_required("STUDENT")
    def get(self, company_id):
        
        company = db.session.query(Company).get(company_id)
        if not company or company.approval_status != "APPROVED" or company.user.is_blacklisted or not company.user.is_active:
            return {"message": "Company not found."}, 404

        company_data = {
            "id": company.id,
            "name": company.name,
            "email": company.user.email,
            "website": company.website,
            "description": company.description,
            "phone_no": company.phone_no,
            "industry": company.industry,
        }
        job_posts = db.session.query(JobPost).filter_by(company_id=company.id, active_status=True, approval_status="APPROVED").all()
        job_post_list =[ {
                "id": job_post.id,
                "title": job_post.title,
                "position": job_post.position,
                "description": job_post.description,
                "eligibility": job_post.eligibility,
                "required_skills": job_post.required_skills,
                "experience_required": job_post.experience_required,
                "benefits": job_post.benefits,
                "location": job_post.location,
                "salary_range": job_post.salary_range,
                "deadline": job_post.deadline.isoformat(),
            }for job_post in job_posts
                if deadline_open(job_post.deadline)
            ]
        response = {"company": company_data, "job_posts": job_post_list}
        return response, 200
    
class ApplyForJob(Resource):
    @jwt_required()
    @role_required("STUDENT")
    def post(self, job_post_id):

        user_id = get_jwt_identity()
        student = db.session.query(Student).filter_by(user_id=user_id).first()

        job_post = db.session.query(JobPost).filter_by(id=job_post_id, active_status=True, approval_status="APPROVED").first()
        if not job_post or not deadline_open(job_post.deadline) or job_post.company.approval_status != "APPROVED" or job_post.company.user.is_blacklisted or not job_post.company.user.is_active:
            return {"message": "Job post not found."}, 404

        existing_application = db.session.query(Application).filter_by(student_id=student.id, job_post_id=job_post.id).first()
        if existing_application:
            return {"message": "You have already applied for this job post."}, 400
        if not student.resume or student.resume == "":
            return {"message": "Please upload your resume before applying for a job."}, 400
        new_application = Application(student_id=student.id, job_post_id=job_post.id, status="APPLIED")
        db.session.add(new_application)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {"message": "You have already applied for this job post."}, 409

        cache_keys_to_delete = ["admin_dashboard", 
                     f"student_dashboard_{student.id}",
                     f"student_job_posts_{student.id}",
                     f"admin_job_post_{job_post_id}",
                     f"company_dashboard_{job_post.company_id}",
                     f"company_job_post_{job_post_id}",]
        applications = db.session.query(Application).filter_by(student_id=student.id).all()
        for application in applications:
            cache_keys_to_delete.append(f"student_application_{application.id}")
            cache_keys_to_delete.append(f"company_application_{application.id}")
            placement = db.session.query(Placement).filter_by(application_id=application.id).first()
            if placement:
                cache_keys_to_delete.append(f"admin_placement_{placement.id}")
        delete_cache(*cache_keys_to_delete)

        return {"message": "Application submitted successfully."}, 201
    
class StudentApplications(Resource):

    @jwt_required()
    @role_required("STUDENT")
    def get(self):

        user_id = get_jwt_identity()
        student = db.session.query(Student).filter_by(user_id=user_id).first()

        cache_key = f"student_applications_{student.id}"
        cached_data = get_cache(cache_key)
        if cached_data:
            return cached_data, 200
        
        applications = db.session.query(Application).filter_by(student_id=student.id).all()
        application_list = [ {
                "application_id": application.id,
                "job_title": application.job_post.title ,
                "company_name": application.job_post.company.name ,
                "status": application.status,
                "application_date": application.application_date.isoformat(),
            }
            for application in applications]
        response = {"applications": application_list}

        set_cache(cache_key, response)
        return response, 200


class StudentJobPosts(Resource):
    @jwt_required()
    @role_required("STUDENT")
    def get(self):

        user_id = get_jwt_identity()
        student = db.session.query(Student).filter_by(user_id=user_id).first()

        cache_key = f"student_job_posts_{student.id}"
        cached_data = get_cache(cache_key)
        if cached_data:
            return cached_data, 200
        
        job_posts = db.session.query(JobPost).join(Company).join(User).filter(
            JobPost.active_status.is_(True), JobPost.approval_status == "APPROVED",
            Company.approval_status == "APPROVED", User.is_blacklisted.is_(False),
            User.is_active.is_(True)
        ).all()
        job_post_list = [ {
                "id": job_post.id,
                "title": job_post.title,
                "description": job_post.description,
                "position": job_post.position,
                "active_status": job_post.active_status,
                "company_name": job_post.company.name,
                "location": job_post.location,
                "salary_range": job_post.salary_range,
                "deadline": job_post.deadline.isoformat(),
                "required_skills": job_post.required_skills,
                "has_applied": db.session.query(Application).filter_by(student_id=student.id, job_post_id=job_post.id).first() is not None
                
            }
            for job_post in job_posts
            if deadline_open(job_post.deadline)
            
            ]

        response = {"job_posts": job_post_list}

        set_cache(cache_key, response)
        return response, 200

class StudentJobPost(Resource):

    @jwt_required()
    @role_required("STUDENT")
    def get(self, job_post_id):

        user_id = get_jwt_identity()
        student = db.session.query(Student).filter_by(user_id=user_id).first()

        job_post = db.session.query(JobPost).get(job_post_id)
        
        if not job_post:
            return {"message": "Job post not found."}, 404
        
        application = db.session.query(Application).filter_by(student_id=student.id, job_post_id=job_post.id).first()
        has_applied = application is not None
        if not has_applied and (
            job_post.approval_status != "APPROVED" or not job_post.active_status
            or not deadline_open(job_post.deadline) or job_post.company.approval_status != "APPROVED"
            or job_post.company.user.is_blacklisted or not job_post.company.user.is_active
        ):
            return {"message": "Job post not found."}, 404
        company = db.session.query(Company).get(job_post.company_id)
        job_post_data = {
            "job_post_id": job_post.id,
            "company_name": company.name ,
            "title": job_post.title,
            "position": job_post.position,
            "description": job_post.description,
            "eligibility": job_post.eligibility,
            "required_skills": job_post.required_skills,
            "experience_required": job_post.experience_required,
            "benefits": job_post.benefits,
            "location": job_post.location,
            "salary_range": job_post.salary_range,
            "deadline": job_post.deadline.isoformat(),
            "status": application.status if application else None,
            "offer_letter": application.placement.offer_letter if application and application.placement else None,
            "placement_id": application.placement.id if application and application.placement else None,
            "has_applied": has_applied

        }

        return {"job_post": job_post_data}, 200

class StudentSearch(Resource):

    @jwt_required()
    @role_required("STUDENT")
    def get(self):
        query = request.args.get('query')
        if not query:
            return {"message": "Query parameter is required."}, 400

        job_posts = db.session.query(JobPost).filter(
            (JobPost.title.ilike(f'%{query}%')) |
            (JobPost.position.ilike(f'%{query}%')) |
            (JobPost.company_id.in_([company.id for company in db.session.query(Company).filter(Company.name.ilike(f'%{query}%')).all()]))|
            (JobPost.required_skills.ilike(f'%{query}%')) 
        ).join(Company).join(User).filter(
            JobPost.active_status.is_(True), JobPost.approval_status == "APPROVED",
            Company.approval_status == "APPROVED", User.is_blacklisted.is_(False),
            User.is_active.is_(True)
        ).all()

        job_post_list = [ {
                "id": job_post.id,
                "title": job_post.title,
                "description": job_post.description,
                "position": job_post.position,
                "active_status": job_post.active_status,
                "company_name": job_post.company.name 
            }
            for job_post in job_posts if deadline_open(job_post.deadline)]

        return {"job_posts": job_post_list}, 200
    
class StudentProfile(Resource):

    @jwt_required()
    @role_required("STUDENT")
    def get(self):

        user_id = get_jwt_identity()
        student = db.session.query(Student).filter_by(user_id=user_id).first()
        if not student:
            return {"message": "Student profile not found."}, 404

        return {"student": student.to_json()}, 200
    
    @jwt_required()
    @role_required("STUDENT")
    def put(self):
        user_id = get_jwt_identity()
        student = db.session.query(Student).filter_by(user_id=user_id).first()

        if not student:
            return {"message": "Student profile not found."}, 404

        data = json_object(request)
        if data is None:
            return {"message": "Expected an object."}, 400
        for key, limit in {"name": 150, "phone_no": 20}.items():
            if key in data and not nonempty_string(data[key], limit):
                return {"message": f"Invalid {key}."}, 400
        for key, limit in {"department": 100, "skills": 5000, "experience": 5000}.items():
            if key in data and data[key] is not None and (not isinstance(data[key], str) or len(data[key]) > limit):
                return {"message": f"Invalid {key}."}, 400
        if "cgpa" in data:
            if data["cgpa"] in (None, ""):
                data["cgpa"] = None
            else:
                try:
                    value = float(data["cgpa"])
                    if not 0 <= value <= 10:
                        raise ValueError()
                    data["cgpa"] = value
                except (ValueError, TypeError):
                    return {"message": "CGPA must be between 0 and 10."}, 400
        student.name = data.get("name", student.name)
        student.phone_no = data.get("phone_no", student.phone_no)
        student.department = data.get("department", student.department)
        student.cgpa = data.get("cgpa", student.cgpa)
        student.skills = data.get("skills", student.skills)
        student.experience = data.get("experience", student.experience)

        db.session.commit()

        applications = db.session.query(Application).filter_by(student_id=student.id).all()
        cache_keys_to_delete = ["admin_dashboard",
                                "admin_students",
                                f"student_dashboard_{student.id}",
                                f"admin_student_{student.id}",
                                ]
        for application in applications:
            cache_keys_to_delete.append(f"student_application_{application.id}")
            cache_keys_to_delete.append(f"company_application_{application.id}")
            placement = db.session.query(Placement).filter_by(application_id=application.id).first()
            if placement:
                cache_keys_to_delete.append(f"admin_placement_{placement.id}")
        delete_cache(*cache_keys_to_delete)

        return {"message": "Student profile updated successfully."}, 200
    
class StudentOfferLetter(Resource):
    @jwt_required()
    @role_required("STUDENT")
    def get(self, placement_id):
        user_id = get_jwt_identity()
        student = Student.query.filter_by(user_id=user_id).first()
        placement = Placement.query.filter_by(id=placement_id).first()
        if not placement or not placement.offer_letter or placement.student_id != student.id:
            return {"message": "Placement not found."}, 404
        
        return send_from_directory(os.path.join(get_upload_folder(),"offer_letters"),placement.offer_letter,as_attachment=True)
    

class StudentExportCSV(Resource):

    @jwt_required()
    @role_required("STUDENT")
    def post(self):

        user_id = get_jwt_identity()
        student = Student.query.filter_by(user_id=user_id).first()

        if is_demo_session():
            return {"message": "Your demo export is ready.", "download_url": create_export("STUDENT", student)}, 200
        from tasks import export_student_csv
        try:
            export_student_csv.delay(student.id)
        except Exception:
            return {"message": "The export service is temporarily unavailable."}, 503

        return {
            "message": "Export started. You'll receive an email once it's ready."
        }, 202
    
class StudentHistory(Resource):

    @jwt_required()
    @role_required("STUDENT")
    def get(self):
        user_id = get_jwt_identity()
        student = Student.query.filter_by(user_id=user_id).first()
        if not student:
            return {"message": "Student not found."}, 404

        applications = db.session.query(Application).filter_by(student_id=student.id).all()
        application_list = [ {
                "id": application.id,
                "job_title": application.job_post.title ,
                "job_position": application.job_post.position,
                "company_name": application.job_post.company.name ,
                "status": application.status,
                "application_date": application.application_date.isoformat(),
            }
            for application in applications]
        return {"applications": application_list}, 200