import logging
from flask import Flask, jsonify
from flask_cors import CORS
import config
from database import init_app as init_database
from middlewares.errors import register_error_handlers
from routes import register_routes

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config["SECRET_KEY"] = config.SECRET_KEY
app.config["DEBUG"] = config.DEBUG

if config.CORS_ORIGINS == "*":
    CORS(app)
else:
    origens = [origem.strip() for origem in config.CORS_ORIGINS.split(",") if origem.strip()]
    CORS(app, origins=origens)

init_database(app)
register_error_handlers(app)
register_routes(app)


@app.route("/")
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


if __name__ == "__main__":
    logger.info("=" * 50)
    logger.info("SERVIDOR INICIADO")
    logger.info("Rodando em http://%s:%s", config.HOST, config.PORT)
    logger.info("=" * 50)
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
