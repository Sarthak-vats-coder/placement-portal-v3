from functools import wraps

from flask_jwt_extended import get_jwt


def role_required(role):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):

            claims = get_jwt()

            if claims.get("role") != role:

                return {
                    "message": "Access Denied"
                }, 403

            return fn(*args, **kwargs)
        return wrapper
    return decorator