from flask import Blueprint
from controllers import health as controller

bp = Blueprint("health", __name__)

bp.add_url_rule("/health", "health_check", controller.health_check, methods=["GET"])
