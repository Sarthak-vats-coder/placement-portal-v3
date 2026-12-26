# Placement Portal V3

## Interactive portfolio preview

The public-facing demo provides one-click access to the administrator, student and recruiter workspaces, populated with fictional recruitment data. Each visitor receives an individual, time-limited workspace. See [deployment and portfolio integration](DEPLOYMENT.md) for the production-shaped Docker Compose stack and configurable public URL.

## Overview

Placement Portal is a full-stack web application designed to streamline the campus recruitment process by connecting administrators, companies, and students on a single platform.

The system provides role-based access, allowing each user to perform tasks specific to their responsibilities. Administrators manage and monitor the entire recruitment process, companies publish job opportunities and evaluate applicants, while students search for jobs, apply for positions, and track their placement progress.

The project follows a modular architecture with a RESTful Flask backend and a Vue.js frontend. It also integrates Redis caching and Celery background tasks to improve performance and automate recurring operations.

---

# Key Features

## Administrator

- Secure administrator authentication
- Dashboard with placement statistics
- Approve or reject company registrations
- Approve or reject job postings
- Blacklist or reactivate students
- Blacklist or reactivate companies
- Monitor placement activities
- View detailed information about students, companies, job posts, and applications
- Search students and companies
- Download student resumes
- View uploaded offer letters
- Cached dashboard for faster performance

---

## Company

- Company registration and authentication
- Company profile management
- Create placement drives and job postings
- Manage active and inactive job posts
- View applications for each job
- Shortlist candidates
- Schedule interviews
- Add interview details and meeting links
- Select or reject candidates
- Generate placements
- Upload offer letters
- Download student resumes
- Dashboard with recruitment overview
- Search company job postings
- Export recruitment data as CSV
- Receive monthly recruitment reports through email

---

## Student

- Student registration and authentication
- Profile management
- Resume upload
- Browse available placement drives
- Search jobs by title, company, position, or skills
- Apply for placement drives
- Prevent duplicate applications
- Track application status
- View interview schedules
- Download offer letters
- Export application history as CSV
- Personalized dashboard with application statistics

---

# Background Jobs

Celery and Redis are used for asynchronous task processing.

Implemented background tasks include:

- Daily interview reminder emails
- Monthly company placement reports
- Student CSV export
- Company CSV export
- Email notification after export completion

---

# Caching

Redis caching has been implemented to improve application performance.

Cached modules include:

- Admin Dashboard
- Company Dashboard
- Student Dashboard
- Student Job Listings
- Job Details
- Company Details
- Student Details
- Placement Details
- Applications

Cache invalidation is automatically performed whenever relevant data is created or updated.

---

# Technology Stack

## Backend

- Flask
- Flask RESTful
- SQLAlchemy
- Flask-JWT-Extended
- Celery
- Redis

## Frontend

- Vue.js 3
- Vue Router
- Axios
- Bootstrap 5

## Database

- SQLite

## Background Services

- Redis
- Celery
- MailHog (Development Email Testing)

---

# Project Architecture

```
Placement Portal
│
├── Authentication
│   ├── JWT Authentication
│   └── Role-Based Authorization
│
├── Admin Module
│   ├── Dashboard
│   ├── Student Management
│   ├── Company Management
│   ├── Job Management
│   ├── Placement Management
│   └── Search
│
├── Company Module
│   ├── Dashboard
│   ├── Job Posts
│   ├── Applications
│   ├── Offer Letters
│   └── Reports
│
├── Student Module
│   ├── Dashboard
│   ├── Profile
│   ├── Resume
│   ├── Job Search
│   ├── Applications
│   └── Offer Letters
│
└── Background Services
    ├── Redis Cache
    ├── Celery Worker
    └── Celery Beat
```

---

# Database Design

The application consists of the following primary entities:

- User
- Student
- Company
- Job Post
- Application
- Placement

The database is designed using relational principles with SQLAlchemy ORM and includes proper relationships between users, companies, students, applications, and placements.

---

# Authentication and Authorization

The application uses JWT-based authentication.

Three user roles are supported:

- Administrator
- Company
- Student

Every protected API is secured using JWT authentication and custom role-based authorization decorators.

---

# File Management

The system supports secure file uploads.

Supported uploads include:

- Student Resume
- Company Offer Letter

Uploaded files are validated before being stored and can only be accessed by authorized users.

---

# Search Functionality

The application includes search capabilities for:

### Administrator

- Students
- Companies

### Student

- Job title
- Company name
- Position
- Required skills



---

# Email Notifications

The system automatically sends email notifications for important events.

Implemented notifications include:

- Interview reminders
- Monthly company reports
- CSV export completion

---

# REST API

The backend is implemented using Flask RESTful APIs.

Major API groups include:

```
/auth/*
/admin/*
/student/*
/company/*
```

Each module exposes endpoints for performing CRUD operations and workflow-specific actions.

---

# Security Features

- JWT Authentication
- Role-Based Authorization
- Protected API Endpoints
- Secure File Uploads
- Duplicate Job Application Prevention
- Company Ownership Verification
- Student Ownership Verification
- Password Hashing
- Input Validation

---

# Performance Optimizations

- Redis caching for frequently accessed data
- Automatic cache invalidation
- Background processing using Celery
- Asynchronous CSV generation
- Optimized dashboard responses

---


---

# Installation

## Clone the repository

```bash
git clone <repository-url>
cd placement-portal
```

## Backend Setup

```bash
python -m venv venv

source venv/bin/activate
# Windows
venv\Scripts\activate

pip install -r requirement.txt
```

## Frontend Setup

```bash
cd frontend

npm install

npm run dev
```

## Start Redis

```bash
redis-server
```

## Start Celery Worker

```bash
celery -A celery_app.celery worker --pool=solo --loglevel=info
```

## Start Celery Beat

```bash
celery -A celery_app.celery beat --loglevel=info
```

## Run Flask Application

```bash
python app.py
```

---

# Project Highlights

- Full-stack web application using Flask and Vue.js
- Role-based authentication and authorization
- Modular REST API architecture
- Redis caching with automatic cache invalidation
- Celery-powered asynchronous background jobs
- Secure file upload and download system
- Dashboard analytics for all user roles
- Email automation
- CSV export functionality
- Responsive Bootstrap-based user interface

---

# License

This project is developed for academic purposes as part of the Placement Portal project.
