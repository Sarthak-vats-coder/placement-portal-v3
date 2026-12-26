from datetime import datetime, timezone
from extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    is_blacklisted = db.Column(db.Boolean, default=False)

    # Relationships
    company = db.relationship("Company",backref="user",uselist=False,cascade="all, delete-orphan")
    student = db.relationship("Student",backref="user",uselist=False,cascade="all, delete-orphan")
    def to_json(self):
        return {
            "id": self.id,
            "email": self.email,
            "role": self.role,
            "is_active": self.is_active,
            "is_blacklisted": self.is_blacklisted
        }


class Company(db.Model):
    __tablename__ = "company"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"),nullable=False,unique=True)
    name = db.Column(db.String(150), unique=True, nullable=False)
    description = db.Column(db.Text)
    industry = db.Column(db.String(150))
    phone_no = db.Column(db.String(20), nullable=False)
    website = db.Column(db.String(150))
    approval_status = db.Column(db.Enum("PENDING", "APPROVED", "REJECTED", name="approval_status"), default="PENDING")

    # Relationships
    job_posts = db.relationship("JobPost",backref="company", cascade="all, delete-orphan")
    placements = db.relationship("Placement",backref="company",cascade="all, delete-orphan")

    def to_json(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.user.email,
            "is_blacklisted": self.user.is_blacklisted,
            "description": self.description,
            "industry": self.industry,
            "phone_no": self.phone_no,
            "website": self.website,
            "approval_status": self.approval_status
        }


class Student(db.Model):
    __tablename__ = "student"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer,db.ForeignKey("users.id"),nullable=False,unique=True)
    name = db.Column(db.String(150), nullable=False)
    phone_no = db.Column(db.String(20), nullable=False)
    department = db.Column(db.String(100))
    cgpa = db.Column(db.Float)
    skills = db.Column(db.Text)
    experience = db.Column(db.Text)
    resume = db.Column(db.String(255))
    
    # Relationships
    applications = db.relationship("Application",backref="student",cascade="all, delete-orphan")
    placements = db.relationship("Placement",backref="student",cascade="all, delete-orphan")
    
    def to_json(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.user.email,
            "is_blacklisted": self.user.is_blacklisted,
            "phone_no": self.phone_no,
            "department": self.department,
            "cgpa": self.cgpa,
            "skills": self.skills,
            "experience": self.experience,
            "resume": self.resume
        }

class JobPost(db.Model):
    __tablename__ = "job_post"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer,db.ForeignKey("company.id"),nullable=False)

    title = db.Column(db.String(150), nullable=False)
    position = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    eligibility = db.Column(db.Text, nullable=False)
    required_skills = db.Column(db.Text, nullable=False)
    experience_required = db.Column(db.String(50), nullable=False)
    benefits = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(150), nullable=False)
    salary_range = db.Column(db.String(100), nullable=False)
    deadline = db.Column(db.DateTime(timezone=True), nullable=False)
    approval_status = db.Column(db.Enum("PENDING", "APPROVED", "REJECTED", name="approval_status"), default="PENDING")
    active_status = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime(timezone=True),default=lambda: datetime.now(timezone.utc))

    # Relationships
    applications = db.relationship("Application",backref="job_post",cascade="all, delete-orphan")
    placements = db.relationship("Placement",backref="job_post",cascade="all, delete-orphan")

    def to_json(self):
        return {
            "id": self.id,
            "company_id": self.company_id,
            "company_name": self.company.name,
            "title": self.title,
            "position": self.position,
            "description": self.description,
            "eligibility": self.eligibility,
            "required_skills": self.required_skills,
            "experience_required": self.experience_required,
            "benefits": self.benefits,
            "location": self.location,
            "salary_range": self.salary_range,
            "deadline": self.deadline.isoformat(),
            "approval_status": self.approval_status,
            "active_status": self.active_status
        }

class Application(db.Model):
    __tablename__ = "application"
    __table_args__ = (db.Index("uq_application_student_job", "student_id", "job_post_id", unique=True),)

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer,db.ForeignKey("student.id"),nullable=False)
    job_post_id = db.Column(db.Integer,db.ForeignKey("job_post.id"),nullable=False)
    status = db.Column(db.Enum("APPLIED", "REJECTED", "SHORTLISTED", "INTERVIEW_SCHEDULED", "SELECTED", "PLACED", name="application_status"), default="APPLIED")
    application_date = db.Column(db.DateTime(timezone=True),default=lambda: datetime.now(timezone.utc))

    feedback = db.Column(db.Text)
    interview_date = db.Column(db.Date)
    interview_time = db.Column(db.Time)
    meeting_link = db.Column(db.String(255))
    placement = db.relationship( "Placement",backref="application",uselist=False,cascade="all, delete-orphan")

    def to_json(self):
        return {
            "id": self.id,
            "status": self.status,
            "application_date": self.application_date.isoformat(),
            "feedback": self.feedback,
            "interview_date": self.interview_date.isoformat() if self.interview_date else None,
            "interview_time": self.interview_time.isoformat() if self.interview_time else None,
            "meeting_link": self.meeting_link
        }


class Placement(db.Model):
    __tablename__ = "placement"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer,db.ForeignKey("student.id"),nullable=False)
    company_id = db.Column(db.Integer,db.ForeignKey("company.id"),nullable=False)
    application_id = db.Column(db.Integer,db.ForeignKey("application.id"),nullable=False,unique=True)
    job_post_id = db.Column(db.Integer,db.ForeignKey("job_post.id"),nullable=False)
    position = db.Column(db.String(150))
    salary = db.Column(db.String(100))
    joining_date = db.Column(db.Date)
    offer_letter = db.Column(db.String(255))

    def to_json(self):
        return {
            "id": self.id,
            "student_id": self.student_id,
            "student_name": self.student.name,
            "resume": self.student.resume,
            "company_id": self.company_id,
            "company_name": self.company.name,
            "offer_letter": self.offer_letter,

            "application_id": self.application_id,
            "job_post_id": self.job_post_id,
            "position": self.position,
            "salary": self.salary,
            "joining_date": self.joining_date.isoformat() if self.joining_date else None
        }