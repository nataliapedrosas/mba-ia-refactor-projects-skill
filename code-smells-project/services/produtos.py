from models import produtos as product_model
from utils.errors import ApiError


VALID_CATEGORIES = ("informatica", "moveis", "vestuario", "geral", "eletronicos", "livros")


def _validate(data):
    if not isinstance(data, dict):
        raise ApiError("Dados inválidos")
    for field, label in (("nome", "Nome"), ("preco", "Preço"), ("estoque", "Estoque")):
        if field not in data:
            raise ApiError(f"{label} é obrigatório")
    name = data.get("nome", "")
    description = data.get("descricao", "")
    category = data.get("categoria", "geral")
    price = data.get("preco", 0)
    stock = data.get("estoque", 0)
    if not isinstance(name, str) or not isinstance(description, str):
        raise ApiError("Nome e descrição devem ser textos")
    if isinstance(price, bool) or not isinstance(price, (int, float)):
        raise ApiError("Preço inválido")
    if isinstance(stock, bool) or not isinstance(stock, int):
        raise ApiError("Estoque inválido")
    if price < 0:
        raise ApiError("Preço não pode ser negativo")
    if stock < 0:
        raise ApiError("Estoque não pode ser negativo")
    if len(name) < 2:
        raise ApiError("Nome muito curto")
    if len(name) > 200:
        raise ApiError("Nome muito longo")
    if category not in VALID_CATEGORIES:
        raise ApiError("Categoria inválida. Válidas: " + str(list(VALID_CATEGORIES)))
    return name, description, float(price), stock, category


def listar(page, per_page):
    return product_model.listar(page, per_page)


def buscar_por_id(product_id):
    return product_model.buscar_por_id(product_id)


def buscar(termo, categoria, price_min, price_max, page, per_page):
    try:
        minimum = float(price_min) if price_min not in (None, "") else None
        maximum = float(price_max) if price_max not in (None, "") else None
    except ValueError as error:
        raise ApiError("Faixa de preço inválida") from error
    results, total = product_model.buscar(termo, categoria, minimum, maximum, page, per_page)
    return results, total


def criar(data):
    name, description, price, stock, category = _validate(data)
    product_id = product_model.criar(name, description, price, stock, category)
    return product_id


def atualizar(product_id, data):
    if not product_model.buscar_por_id(product_id):
        return False
    name, description, price, stock, category = _validate(data)
    product_model.atualizar(product_id, name, description, price, stock, category)
    return True


def deletar(product_id):
    if not product_model.buscar_por_id(product_id):
        return False
    product_model.deletar(product_id)
    return True
