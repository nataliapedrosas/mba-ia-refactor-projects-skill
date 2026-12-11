import logging

from flask import Flask, jsonify
from flask_cors import CORS

import config
from database import init_app as init_database
from middlewares.errors import register_error_handlers
from routes import register_routes


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(config)
    if test_config:
        app.config.update(test_config)

    origins = app.config.get("CORS_ORIGINS", "")
    if origins:
        allowed_origins = "*" if origins == "*" else [item.strip() for item in origins.split(",") if item.strip()]
        CORS(app, origins=allowed_origins)

    init_database(app)
    register_error_handlers(app)
    register_routes(app)

    @app.get("/")
    def index():
        return jsonify({
            "mensagem": "Bem-vindo à API da Loja",
            "versao": "1.0.0",
            "endpoints": {
                "produtos": "/produtos",
                "usuarios": "/usuarios",
                "pedidos": "/pedidos",
                "login": "/login",
                "relatorios": "/relatorios/vendas",
                "health": "/health",
            },
        })

    return app


app = create_app()


if __name__ == "__main__":
    logger.info("Servidor iniciado em http://%s:%s", config.HOST, config.PORT)
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
