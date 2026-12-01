import logging
from flask import jsonify
from werkzeug.exceptions import HTTPException
from utils.errors import AppError

logger = logging.getLogger(__name__)


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(error):
        payload = {"erro": error.message}
        payload.update(error.extra)
        return jsonify(payload), error.status

    @app.errorhandler(Exception)
    def handle_unexpected(error):
        if isinstance(error, HTTPException):
            return error
        logger.exception("Erro inesperado")
        return jsonify({"erro": "Erro interno do servidor"}), 500
