from flask import jsonify, request

from services import produtos as product_service
from utils.pagination import get_pagination


def listar_produtos():
    page, per_page = get_pagination()
    products = product_service.listar(page, per_page)
    return jsonify({"dados": products, "sucesso": True}), 200


def buscar_produto(product_id):
    product = product_service.buscar_por_id(product_id)
    if product:
        return jsonify({"dados": product, "sucesso": True}), 200
    return jsonify({"erro": "Produto não encontrado", "sucesso": False}), 404


def criar_produto():
    product_id = product_service.criar(request.get_json(silent=True))
    return jsonify({"dados": {"id": product_id}, "sucesso": True, "mensagem": "Produto criado"}), 201


def atualizar_produto(product_id):
    if not product_service.atualizar(product_id, request.get_json(silent=True)):
        return jsonify({"erro": "Produto não encontrado"}), 404
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


def deletar_produto(product_id):
    if not product_service.deletar(product_id):
        return jsonify({"erro": "Produto não encontrado"}), 404
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200


def buscar_produtos():
    page, per_page = get_pagination()
    results, total = product_service.buscar(
        request.args.get("q", ""), request.args.get("categoria"),
        request.args.get("preco_min"), request.args.get("preco_max"), page, per_page,
    )
    return jsonify({"dados": results, "total": total, "sucesso": True}), 200
