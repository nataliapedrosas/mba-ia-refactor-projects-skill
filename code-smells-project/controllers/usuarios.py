from flask import jsonify, request

from services import usuarios as user_service
from utils.pagination import get_pagination


def listar_usuarios():
    page, per_page = get_pagination()
    return jsonify({"dados": user_service.listar(page, per_page), "sucesso": True}), 200


def buscar_usuario(user_id):
    user = user_service.buscar_por_id(user_id)
    if user:
        return jsonify({"dados": user, "sucesso": True}), 200
    return jsonify({"erro": "Usuário não encontrado"}), 404


def criar_usuario():
    user_id = user_service.criar(request.get_json(silent=True))
    return jsonify({"dados": {"id": user_id}, "sucesso": True}), 201


def login():
    user = user_service.login(request.get_json(silent=True))
    if user:
        return jsonify({"dados": user, "sucesso": True, "mensagem": "Login OK"}), 200
    return jsonify({"erro": "Email ou senha inválidos", "sucesso": False}), 401
