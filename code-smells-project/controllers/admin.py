from flask import jsonify

from services.admin import reset_database as reset_database_service


def reset_database():
    reset_database_service()
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200
