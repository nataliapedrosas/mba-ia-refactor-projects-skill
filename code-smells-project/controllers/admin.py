from flask import request, jsonify
from services import admin_service


def reset_database():
    return jsonify(admin_service.resetar_banco()), 200


def executar_query():
    dados = request.get_json()
    return jsonify(admin_service.executar_query(dados)), 200
