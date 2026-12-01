import logging
from models import produto as produto_model
from utils.constants import CATEGORIAS_VALIDAS
from utils.errors import AppError

logger = logging.getLogger(__name__)


def listar(page, per_page):
    produtos = produto_model.get_todos(page, per_page)
    logger.info("Listando %s produtos", len(produtos))
    return produtos


def buscar_por_id(produto_id):
    produto = produto_model.get_por_id(produto_id)
    if not produto:
        raise AppError("Produto não encontrado", 404, extra={"sucesso": False})
    return produto


def _validar_campos(dados, exigir_todos=True):
    if not dados:
        raise AppError("Dados inválidos")
    if exigir_todos:
        if "nome" not in dados:
            raise AppError("Nome é obrigatório")
        if "preco" not in dados:
            raise AppError("Preço é obrigatório")
        if "estoque" not in dados:
            raise AppError("Estoque é obrigatório")

    nome = dados["nome"]
    descricao = dados.get("descricao", "")
    preco = dados["preco"]
    estoque = dados["estoque"]
    categoria = dados.get("categoria", "geral")

    if preco < 0:
        raise AppError("Preço não pode ser negativo")
    if estoque < 0:
        raise AppError("Estoque não pode ser negativo")
    if len(nome) < 2:
        raise AppError("Nome muito curto")
    if len(nome) > 200:
        raise AppError("Nome muito longo")
    if categoria not in CATEGORIAS_VALIDAS:
        raise AppError("Categoria inválida. Válidas: " + str(list(CATEGORIAS_VALIDAS)))

    return nome, descricao, preco, estoque, categoria


def criar(dados):
    nome, descricao, preco, estoque, categoria = _validar_campos(dados)
    produto_id = produto_model.criar(nome, descricao, preco, estoque, categoria)
    logger.info("Produto criado com ID: %s", produto_id)
    return produto_id


def atualizar(produto_id, dados):
    buscar_por_id(produto_id)
    nome, descricao, preco, estoque, categoria = _validar_campos(dados)
    produto_model.atualizar(produto_id, nome, descricao, preco, estoque, categoria)


def deletar(produto_id):
    buscar_por_id(produto_id)
    produto_model.deletar(produto_id)
    logger.info("Produto %s deletado", produto_id)


def buscar(termo, categoria, preco_min, preco_max):
    return produto_model.buscar(termo, categoria, preco_min, preco_max)
