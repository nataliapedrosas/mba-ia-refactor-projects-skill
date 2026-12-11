from routes.admin import register_admin_routes
from routes.health import register_health_routes
from routes.pedidos import register_order_routes
from routes.produtos import register_product_routes
from routes.usuarios import register_user_routes


def register_routes(app):
    register_product_routes(app)
    register_user_routes(app)
    register_order_routes(app)
    register_health_routes(app)
    register_admin_routes(app)
