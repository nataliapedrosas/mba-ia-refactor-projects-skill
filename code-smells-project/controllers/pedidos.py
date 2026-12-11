from flask import jsonify, request

from services import pedidos as order_service
from utils.pagination import get_pagination


def criar_pedido():
    result = order_service.criar(request.get_json(silent=True))
    return jsonify({"dados": result, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201


def listar_todos_pedidos():
    page, per_page = get_pagination()
    return jsonify({"dados": order_service.listar_todos(page, per_page), "sucesso": True}), 200


def listar_pedidos_usuario(user_id):
    page, per_page = get_pagination()
    return jsonify({"dados": order_service.listar_por_usuario(user_id, page, per_page), "sucesso": True}), 200


def atualizar_status_pedido(order_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"erro": "Status inválido"}), 400
    order_service.atualizar_status(order_id, data.get("status", ""))
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200


def relatorio_vendas():
    return jsonify({"dados": order_service.relatorio_vendas(), "sucesso": True}), 200
