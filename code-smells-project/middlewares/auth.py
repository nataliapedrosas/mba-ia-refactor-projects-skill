from functools import wraps
from flask import request, jsonify
import config


def require_admin(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        expected = config.ADMIN_TOKEN
        if not expected or request.headers.get("X-Admin-Token") != expected:
            return jsonify({"erro": "Não autorizado"}), 401
        return f(*args, **kwargs)
    return wrapper
