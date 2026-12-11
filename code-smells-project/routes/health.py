from controllers.health import health_check


def register_health_routes(app):
    app.add_url_rule("/health", "health_check", health_check, methods=["GET"])
