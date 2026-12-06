"""Signed bearer-token authentication and role authorization."""

from functools import wraps

from flask import current_app, g, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from database import db
from models.user import User


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="task-manager-auth")


def issue_token(user):
    return _serializer().dumps({"user_id": user.id})


def require_auth(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        scheme, _, token = header.partition(" ")
        if scheme.lower() != "bearer" or not token:
            return jsonify({"error": "Não autorizado"}), 401

        try:
            payload = _serializer().loads(
                token, max_age=current_app.config["TOKEN_MAX_AGE_SECONDS"]
            )
        except (BadSignature, SignatureExpired):
            return jsonify({"error": "Não autorizado"}), 401

        user = db.session.get(User, payload.get("user_id"))
        if user is None or not user.active:
            return jsonify({"error": "Não autorizado"}), 401

        g.current_user = user
        return view(*args, **kwargs)

    return wrapped


def require_admin(view):
    @wraps(view)
    @require_auth
    def wrapped(*args, **kwargs):
        if not g.current_user.is_admin():
            return jsonify({"error": "Acesso negado"}), 403
        return view(*args, **kwargs)

    return wrapped
