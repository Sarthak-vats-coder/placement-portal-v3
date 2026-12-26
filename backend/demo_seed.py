"""Synthetic, editable sample material for the portfolio demo."""

from datetime import datetime, timedelta, timezone, time
from pathlib import Path
import secrets

from flask_bcrypt import generate_password_hash

from extensions import db
from models import Application, Company, JobPost, Placement, Student, User


STUDENTS = [
    ("Ananya Sharma", "Computer Science", 8.8, "Python, SQL, Vue.js, Git", "Campus developer and data analytics projects."),
    ("Aarav Mehta", "Information Technology", 9.1, "TypeScript, React, REST APIs", "Built a campus event registration application."),
    ("Isha Verma", "Computer Science", 8.5, "Java, Spring Boot, PostgreSQL", "Backend engineering internship on a student project."),
    ("Rohan Kapoor", "Electronics", 8.3, "Python, embedded systems, C++", "Developed an IoT sensor dashboard."),
    ("Meera Joshi", "Data Science", 9.0, "Pandas, SQL, Power BI", "Explored customer cohorts with a public dataset."),
    ("Kabir Sinha", "Computer Science", 8.1, "Go, Docker, Linux", "Automated testing for a university research group."),
    ("Nisha Rao", "Information Technology", 8.7, "Figma, HTML, accessibility", "Designed a student club website prototype."),
    ("Arjun Patel", "Mechanical Engineering", 8.4, "CAD, MATLAB, Excel", "Worked on an energy efficiency capstone."),
    ("Diya Sen", "Data Science", 9.2, "Python, statistics, SQL", "Presented a forecasting project at a campus showcase."),
    ("Vihaan Iyer", "Computer Science", 8.0, "JavaScript, Node.js, MongoDB", "Built collaborative tools for class projects."),
    ("Sana Khan", "Electrical Engineering", 8.6, "Python, MATLAB, testing", "Created a smart scheduling prototype."),
    ("Dev Malhotra", "Information Technology", 8.2, "Linux, networking, Docker", "Maintained a student-lab deployment setup."),
]

COMPANIES = [
    ("Northstar Labs", "Software engineering", "Builds developer tools and reliable web platforms for growing teams.", "APPROVED"),
    ("TerraGrid Systems", "Climate technology", "Develops monitoring software for renewable energy operations.", "APPROVED"),
    ("Atlas Dataworks", "Data analytics", "Helps teams interpret operational data and design reporting pipelines.", "APPROVED"),
    ("Mosaic Studio", "Product design", "Designs accessible digital products for education and public services.", "APPROVED"),
    ("Orbit Foundry", "Enterprise software", "Develops workflow automation for operations teams.", "APPROVED"),
    ("Cedar Digital", "IT services", "Builds cloud integrations for smaller businesses.", "PENDING"),
    ("Strata Robotics", "Automation", "Develops sensor-driven quality inspection systems.", "PENDING"),
]

# Company index, title, position, location, compensation, skills, approval,
# active, deadline offset. Every date rolls forward when a new demo begins.
JOBS = [
    (0, "Graduate Software Engineer", "Software Engineer", "Bengaluru · Hybrid", "₹8–12 LPA", "Python, TypeScript, SQL", "APPROVED", True, 18),
    (0, "Frontend Engineering Intern", "Frontend Developer", "Bengaluru · Hybrid", "₹35,000 / month", "Vue.js, JavaScript, HTML", "APPROVED", True, 24),
    (0, "Platform Engineering Associate", "DevOps Engineer", "Remote", "₹9–13 LPA", "Linux, Docker, Python", "PENDING", True, 32),
    (0, "Software Quality Associate", "QA Engineer", "Bengaluru · On-site", "₹6–9 LPA", "Testing, Python, Git", "APPROVED", False, -12),
    (1, "Energy Systems Analyst", "Data Analyst", "Pune · Hybrid", "₹7–10 LPA", "Python, SQL, Excel", "APPROVED", True, 21),
    (1, "Embedded Systems Intern", "Embedded Engineer", "Pune · On-site", "₹30,000 / month", "C++, IoT, testing", "APPROVED", True, 12),
    (2, "Junior Data Analyst", "Data Analyst", "Hyderabad · Hybrid", "₹7–11 LPA", "SQL, Pandas, Power BI", "APPROVED", True, 16),
    (2, "Data Engineering Trainee", "Data Engineer", "Hyderabad · Hybrid", "₹8–12 LPA", "Python, SQL, ETL", "APPROVED", True, 29),
    (3, "Product Design Intern", "Product Designer", "Mumbai · Hybrid", "₹30,000 / month", "Figma, accessibility, research", "APPROVED", True, 25),
    (4, "Backend Development Associate", "Backend Engineer", "Chennai · Hybrid", "₹8–12 LPA", "Java, REST APIs, PostgreSQL", "APPROVED", True, 10),
    (4, "Cloud Support Engineer", "Support Engineer", "Chennai · Hybrid", "₹6–9 LPA", "Networking, Linux, troubleshooting", "APPROVED", True, 35),
    (4, "Product Support Intern", "Technical Support", "Remote", "₹25,000 / month", "Communication, SQL, debugging", "PENDING", True, 28),
    (5, "Cloud Engineering Intern", "Cloud Engineer", "Noida · Hybrid", "₹28,000 / month", "Docker, Linux, AWS", "PENDING", True, 30),
]

# Student index, job index and recruitment stage. The showcase role has a
# mixture of stages and the remaining open jobs can be applied for live.
APPLICATIONS = [
    (0, 0, "INTERVIEW_SCHEDULED"), (0, 1, "APPLIED"), (0, 6, "SHORTLISTED"),
    (0, 7, "SELECTED"), (0, 3, "PLACED"), (0, 8, "REJECTED"),
    (1, 0, "SHORTLISTED"), (1, 1, "SELECTED"), (1, 9, "APPLIED"),
    (2, 0, "APPLIED"), (2, 3, "PLACED"), (2, 9, "INTERVIEW_SCHEDULED"),
    (3, 5, "SELECTED"), (3, 4, "APPLIED"),
    (4, 6, "INTERVIEW_SCHEDULED"), (4, 7, "SHORTLISTED"), (4, 4, "PLACED"),
    (5, 0, "SHORTLISTED"), (5, 10, "APPLIED"),
    (6, 1, "SHORTLISTED"), (6, 8, "INTERVIEW_SCHEDULED"),
    (7, 4, "REJECTED"), (7, 5, "APPLIED"),
    (8, 6, "SELECTED"), (8, 7, "PLACED"),
    (9, 0, "APPLIED"), (9, 1, "INTERVIEW_SCHEDULED"), (9, 9, "SHORTLISTED"),
    (10, 5, "SHORTLISTED"), (10, 10, "APPLIED"),
    (11, 10, "APPLIED"), (11, 9, "REJECTED"),
]


def seed_workspace(uploads: Path, write_pdf):
    now = datetime.now(timezone.utc)
    for directory in ("resumes", "offer_letters", "exports"):
        (uploads / directory).mkdir(parents=True, exist_ok=True)

    # Passwords are inaccessible random values. Demo entry is exclusively
    # through a signed session and one-click role selection.
    password = generate_password_hash(secrets.token_urlsafe(36)).decode("utf-8")
    admin = User(email="admin@preview.example", password=password, role="ADMIN")
    db.session.add(admin)
    students = []
    for index, (name, department, cgpa, skills, experience) in enumerate(STUDENTS):
        email = "ananya@preview.example" if index == 0 else f"{name.lower().replace(' ', '.')}@preview.example"
        user = User(email=email, password=password, role="STUDENT")
        student = Student(
            user=user, name=name, phone_no=f"000000{index + 1:04}",
            department=department, cgpa=cgpa, skills=skills, experience=experience,
        )
        db.session.add(student)
        db.session.flush()
        student.resume = f"resume_{student.id}.pdf"
        write_pdf(uploads / "resumes" / student.resume, [
            "PORTFOLIO DEMO - FICTIONAL RESUME", name, department,
            f"CGPA: {cgpa}", f"Skills: {skills}", experience,
            "This document contains sample information only.",
        ])
        students.append(student)

    companies = []
    for index, (name, industry, description, approval) in enumerate(COMPANIES):
        slug = name.lower().replace(" ", "-")
        domain = "northstar.preview.example" if index == 0 else f"{slug}.preview.example"
        user = User(email=f"recruiter@{domain}", password=password, role="COMPANY")
        company = Company(
            user=user, name=name, industry=industry, description=description,
            phone_no=f"000001{index + 1:04}", website=f"https://{domain}", approval_status=approval,
        )
        db.session.add(company)
        db.session.flush()
        companies.append(company)

    jobs = []
    for index, (company_index, title, position, location, salary, skills, approval, active, days) in enumerate(JOBS):
        job = JobPost(
            company_id=companies[company_index].id, title=title, position=position,
            description=f"Join the {companies[company_index].name} team as a {position.lower()}. Work with mentors on practical assignments and contribute to product releases.",
            eligibility="Final-year undergraduate or recent graduate; CGPA of 7.0 or above.",
            required_skills=skills, experience_required="Entry level (0–1 year)",
            benefits="Mentorship, learning budget, flexible working arrangements.",
            location=location, salary_range=salary, deadline=now + timedelta(days=days),
            approval_status=approval, active_status=active, created_at=now - timedelta(days=38 - index),
        )
        db.session.add(job)
        db.session.flush()
        jobs.append(job)

    for index, (student_index, job_index, status) in enumerate(APPLICATIONS):
        student = students[student_index]
        job = jobs[job_index]
        application = Application(
            student_id=student.id, job_post_id=job.id, status=status,
            application_date=now - timedelta(days=4 + index % 22),
        )
        if status == "INTERVIEW_SCHEDULED":
            application.interview_date = (now + timedelta(days=2 + index % 7)).date()
            application.interview_time = time(hour=10 + index % 5, minute=30)
            application.meeting_link = "https://interview.preview.example/room"
        elif status == "SHORTLISTED":
            application.feedback = "Shortlisted for a technical conversation. The recruitment team will share the next steps."
        elif status in ("SELECTED", "PLACED"):
            application.feedback = "Strong performance in the assessment and technical discussion. Congratulations!"
        elif status == "REJECTED":
            application.feedback = "This opening has been filled. Please consider other opportunities."
        db.session.add(application)
        db.session.flush()

        if status == "PLACED":
            letter = f"offer_letter_{application.id}.pdf"
            joining_date = (now + timedelta(days=45 + index)).date()
            placement = Placement(
                student_id=student.id, company_id=job.company_id,
                application_id=application.id, job_post_id=job.id,
                position=job.position, salary=job.salary_range,
                joining_date=joining_date, offer_letter=letter,
            )
            db.session.add(placement)
            write_pdf(uploads / "offer_letters" / letter, [
                "PORTFOLIO DEMO - FICTIONAL OFFER LETTER", job.company.name,
                f"Candidate: {student.name}", f"Position: {job.position}",
                f"Compensation: {job.salary_range}", f"Joining date: {joining_date.isoformat()}",
                "This sample is for demonstration only and is not an employment offer.",
            ])

    db.session.commit()
