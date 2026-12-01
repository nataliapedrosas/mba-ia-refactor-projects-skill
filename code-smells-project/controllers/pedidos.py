from flask import request, jsonify
from services import pedido_service
from utils.pagination import from_request


def criar_pedido():
    dados = request.get_json()
    resultado = pedido_service.criar(dados)
    return jsonify({
        "dados": resultado,
        "sucesso": True,
        "mensagem": "Pedido criado com sucesso",
    }), 201


def listar_pedidos_usuario(usuario_id):
    page, per_page = from_request()
    pedidos = pedido_service.listar_por_usuario(usuario_id, page, per_page)
    return jsonify({"dados": pedidos, "sucesso": True}), 200


def listar_todos_pedidos():
    page, per_page = from_request()
    pedidos = pedido_service.listar_todos(page, per_page)
    return jsonify({"dados": pedidos, "sucesso": True}), 200


def atualizar_status_pedido(pedido_id):
    dados = request.get_json()
    pedido_service.atualizar_status(pedido_id, dados)
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200


def relatorio_vendas():
    relatorio = pedido_service.relatorio_vendas()
    return jsonify({"dados": relatorio, "sucesso": True}), 200
