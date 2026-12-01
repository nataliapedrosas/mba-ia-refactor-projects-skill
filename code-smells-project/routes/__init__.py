from routes.produtos import bp as produtos_bp
from routes.usuarios import bp as usuarios_bp
from routes.pedidos import bp as pedidos_bp
from routes.health import bp as health_bp
from routes.admin import bp as admin_bp


def register_routes(app):
    app.register_blueprint(produtos_bp)
    app.register_blueprint(usuarios_bp)
    app.register_blueprint(pedidos_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(admin_bp)
