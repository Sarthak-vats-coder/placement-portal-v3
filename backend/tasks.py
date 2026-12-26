from utils.mail import send_email
from celery_app import celery   
from app import db
from models import Student, Company,Application,User,JobPost      
from datetime import date, timedelta,datetime
from flask import render_template
from utils.exports import create_export
from config import Config
import csv
import os

@celery.task(name="tasks.daily_interview_reminder")
def daily_interview_reminder():
    if Config.DEMO_ONLY:
        return 'Demo mode'
   
    try:
        tomorrow = date.today() + timedelta(days=1)
        applications = Application.query.filter_by(status="INTERVIEW_SCHEDULED",interview_date=tomorrow).all()
        print(f"Found {len(applications)} interviews for tomorrow.")
        for application in applications:
            subject = "Interview Reminder"
            body = render_template("daily_reminder_email.html", 
                                   student_name=application.student.name, 
                                   company_name=application.job_post.company.name, 
                                   interview_date=application.interview_date, 
                                   interview_time=application.interview_time, 
                                   meeting_link=application.meeting_link)
            send_email(application.student.user.email, subject, body)    
    except Exception as e:
        print(e)
    return "Daily interview reminder executed"



@celery.task(name="tasks.monthly_report_task")
def monthly_report_task():
    if Config.DEMO_ONLY or not Config.ADMIN_EMAIL:
        return 'No live admin report recipient'
    try:
        today = date.today()

        first_day_of_last_month = (
            today.replace(day=1) - timedelta(days=1)
        ).replace(day=1)

        last_day_of_last_month = today.replace(day=1) - timedelta(days=1)
        month_name = first_day_of_last_month.strftime("%B %Y")

        total_jobs = JobPost.query.filter(JobPost.created_at <= last_day_of_last_month,JobPost.deadline >= first_day_of_last_month).all()

        total_drives = len(total_jobs)

        total_applied = 0
        total_selected = 0
        for job in total_jobs:
            total_applied += len(job.applications)
            for application in job.applications:
                if application.status in ["SELECTED", "PLACED"]:
                    total_selected += 1

        selection_rate = (
            round((total_selected / total_applied) * 100, 2)
            if total_applied
            else 0
        )

        report_content = render_template(
            "monthly_report_email.html",
            month=month_name,
            total_drives=total_drives,
            total_applied=total_applied,
            total_selected=total_selected,
            selection_rate=selection_rate,
        )

        send_email(
            Config.ADMIN_EMAIL,
            f"Monthly Placement Activity Report - {month_name}",
            report_content,
        )
        print(f"Monthly report sent to {Config.ADMIN_EMAIL} for {month_name}.")

    except Exception as e:
        print("Monthly report failed:", e)


@celery.task(name="tasks.export_student_csv")
def export_student_csv(student_id):
    if Config.DEMO_ONLY:
        return "Demo mode"
    student = Student.query.get(student_id)
    if not student:
        return "Student not found."
    download_url = Config.BASE_URL + create_export("STUDENT", student)
    body = render_template("csv_email.html", user_name=student.name, download_url=download_url)
    send_email(student.user.email, "Your CSV Export is Ready", body)
    return "Export ready"


@celery.task(name="tasks.export_company_csv")
def export_company_csv(company_id):
    if Config.DEMO_ONLY:
        return "Demo mode"
    company = Company.query.get(company_id)
    if not company:
        return "Company not found."
    download_url = Config.BASE_URL + create_export("COMPANY", company)
    body = render_template("csv_email.html", user_name=company.name, download_url=download_url)
    send_email(company.user.email, "Your CSV Export is Ready", body)
    return "Export ready"
