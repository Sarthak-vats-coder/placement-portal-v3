from flask_bcrypt import Bcrypt
from sqlalchemy.exc import IntegrityError

from models import db, User

bcrypt = Bcrypt()


def create_admin_user(email, password):
    if not email and not password:
        return
    if not email or not password or not 8 <= len(password.encode("utf-8")) <= 72:
        raise ValueError("ADMIN_EMAIL and ADMIN_PASSWORD must both be set, with a password of 8–72 bytes.")
    email = email.lower()
    if User.query.filter_by(email=email).first():
        return
    admin = User(email=email, password=bcrypt.generate_password_hash(password).decode("utf-8"), role="ADMIN")
    db.session.add(admin)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        if not User.query.filter_by(email=email, role="ADMIN").first():
            raise
