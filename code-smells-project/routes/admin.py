from flask import Blueprint
from controllers import admin as controller
from middlewares.auth import require_admin

bp = Blueprint("admin", __name__)

bp.add_url_rule(
    "/admin/reset-db",
    "reset_database",
    require_admin(controller.reset_database),
    methods=["POST"],
)
bp.add_url_rule(
    "/admin/query",
    "executar_query",
    require_admin(controller.executar_query),
    methods=["POST"],
)
