from flask import request
from flask_bcrypt import Bcrypt
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from flask_restful import Resource
from sqlalchemy.exc import IntegrityError

from models import Company, db, User, Student
from utils.cache import delete_cache
from utils.validation import json_object, nonempty_string, valid_email


bcrypt = Bcrypt()


def credentials(data):
    if not data:
        return None
    email = data.get("email")
    password = data.get("password")
    if not valid_email(email) or not isinstance(password, str) or not password:
        return None
    if len(password.encode("utf-8")) > 72:
        return None
    return email.lower(), password


def register_user(data, role):
    values = credentials(data)
    if not values or len(values[1]) < 8:
        return None, ("Provide a valid email and a password of 8–72 bytes.", 400)
    if not nonempty_string(data.get("name"), 150) or not nonempty_string(data.get("phone_no"), 20):
        return None, ("Name and phone number are required.", 400)
    email, password = values
    if User.query.filter_by(email=email).first():
        return None, ("A user with this email already exists.", 409)
    user = User(email=email, password=bcrypt.generate_password_hash(password).decode("utf-8"), role=role)
    return user, None


class RegisterStudent(Resource):
    def post(self):
        data = json_object(request)
        user, error = register_user(data, "STUDENT")
        if error:
            return {"message": error[0]}, error[1]
        user.student = Student(name=data["name"].strip(), phone_no=data["phone_no"].strip())
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {"message": "A user with this email already exists."}, 409
        delete_cache("admin_dashboard", "admin_students")
        return {"message": "Student registered successfully."}, 201


class RegisterCompany(Resource):
    def post(self):
        data = json_object(request)
        user, error = register_user(data, "COMPANY")
        if error:
            return {"message": error[0]}, error[1]
        for key, limit in {"description": 5000, "industry": 150, "website": 150}.items():
            value = data.get(key)
            if value is not None and (not isinstance(value, str) or len(value) > limit):
                return {"message": f"Invalid {key}."}, 400
        user.company = Company(
            name=data["name"].strip(), description=data.get("description"), industry=data.get("industry"),
            phone_no=data["phone_no"].strip(), website=data.get("website")
        )
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {"message": "A company with this name or email already exists."}, 409
        delete_cache("admin_dashboard", "admin_companies")
        return {"message": "Company registered successfully. Please wait for admin approval before logging in."}, 201


class Login(Resource):
    def post(self):
        values = credentials(json_object(request))
        if not values:
            return {"message": "Email and password are required."}, 400
        email, password = values
        user = User.query.filter_by(email=email).first()
        if not user or not bcrypt.check_password_hash(user.password, password):
            return {"message": "Invalid email or password."}, 401
        if user.is_blacklisted or not user.is_active:
            return {"message": "User account is inactive or blacklisted."}, 403
        if user.role == "COMPANY" and (not user.company or user.company.approval_status != "APPROVED"):
            return {"message": "Company account is not approved."}, 403
        access_token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
        return {"message": "Validated successfully.", "access_token": access_token, "role": user.role}, 200


class Me(Resource):
    @jwt_required()
    def get(self):
        user = db.session.get(User, get_jwt_identity())
        name = "Admin" if user.role == "ADMIN" else (user.student.name if user.student else user.company.name)
        return {"email": user.email, "role": user.role, "name": name}, 200
