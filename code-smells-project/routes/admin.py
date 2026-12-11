from controllers.admin import reset_database
from middlewares.auth import require_admin


def register_admin_routes(app):
    app.add_url_rule(
        "/admin/reset-db", "reset_database", require_admin(reset_database), methods=["POST"]
    )
