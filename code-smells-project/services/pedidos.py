from models import pedidos as order_model
from models import produtos as product_model
from utils.errors import ApiError


VALID_STATUSES = ("pendente", "aprovado", "enviado", "entregue", "cancelado")


def criar(data):
    if not isinstance(data, dict):
        raise ApiError("Dados inválidos")
    user_id = data.get("usuario_id")
    items = data.get("itens", [])
    if not user_id:
        raise ApiError("Usuario ID é obrigatório")
    if not isinstance(items, list) or not items:
        raise ApiError("Pedido deve ter pelo menos 1 item")
    validated = []
    total = 0
    for item in items:
        if not isinstance(item, dict):
            raise ApiError("Item de pedido inválido")
        product_id = item.get("produto_id")
        quantity = item.get("quantidade")
        if isinstance(product_id, bool) or not isinstance(product_id, int):
            raise ApiError("Produto inválido")
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 1:
            raise ApiError("Quantidade inválida")
        product = product_model.buscar_por_id(product_id)
        if not product:
            raise ApiError(f"Produto {product_id} não encontrado")
        if product["estoque"] < quantity:
            raise ApiError("Estoque insuficiente para " + product["nome"])
        validated.append((item, product))
        total += product["preco"] * quantity
    order_id = order_model.criar(user_id, total, validated)
    return {"pedido_id": order_id, "total": total}


def listar_todos(page, per_page):
    return order_model.listar_todos(page, per_page)


def listar_por_usuario(user_id, page, per_page):
    return order_model.listar_por_usuario(user_id, page, per_page)


def atualizar_status(order_id, status):
    if status not in VALID_STATUSES:
        raise ApiError("Status inválido")
    return order_model.atualizar_status(order_id, status)


def relatorio_vendas():
    return order_model.resumo_vendas()
