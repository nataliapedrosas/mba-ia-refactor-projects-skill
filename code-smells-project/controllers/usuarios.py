from flask import request, jsonify
from services import usuario_service
from utils.pagination import from_request


def listar_usuarios():
    page, per_page = from_request()
    usuarios = usuario_service.listar(page, per_page)
    return jsonify({"dados": usuarios, "sucesso": True}), 200


def buscar_usuario(id):
    usuario = usuario_service.buscar_por_id(id)
    return jsonify({"dados": usuario, "sucesso": True}), 200


def criar_usuario():
    dados = request.get_json()
    usuario_id = usuario_service.criar(dados)
    return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201


def login():
    dados = request.get_json()
    usuario = usuario_service.login(dados)
    return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK"}), 200
