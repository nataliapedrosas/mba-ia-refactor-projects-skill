import logging
from models import pedido as pedido_model
from utils.constants import STATUS_PEDIDO, FAIXAS_DESCONTO
from utils.errors import AppError

logger = logging.getLogger(__name__)


def _notificar_criacao(pedido_id, usuario_id):
    logger.info("ENVIANDO EMAIL: Pedido %s criado para usuario %s", pedido_id, usuario_id)
    logger.info("ENVIANDO SMS: Seu pedido foi recebido!")
    logger.info("ENVIANDO PUSH: Novo pedido recebido pelo sistema")


def criar(dados):
    if not dados:
        raise AppError("Dados inválidos")
    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])
    if not usuario_id:
        raise AppError("Usuario ID é obrigatório")
    if not itens or len(itens) == 0:
        raise AppError("Pedido deve ter pelo menos 1 item")

    for item in itens:
        quantidade = item.get("quantidade", 0)
        if quantidade <= 0:
            raise AppError("Quantidade deve ser maior que zero")

    resultado = pedido_model.criar_com_itens(usuario_id, itens)
    if "erro" in resultado:
        raise AppError(resultado["erro"], extra={"sucesso": False})

    _notificar_criacao(resultado["pedido_id"], usuario_id)
    return resultado


def listar_por_usuario(usuario_id, page, per_page):
    return pedido_model.get_por_usuario(usuario_id, page, per_page)


def listar_todos(page, per_page):
    return pedido_model.get_todos(page, per_page)


def atualizar_status(pedido_id, dados):
    if not dados:
        raise AppError("Dados inválidos")
    novo_status = dados.get("status", "")
    if novo_status not in STATUS_PEDIDO:
        raise AppError("Status inválido")

    pedido_model.atualizar_status(pedido_id, novo_status)
    if novo_status == "aprovado":
        logger.info("NOTIFICAÇÃO: Pedido %s foi aprovado! Preparar envio.", pedido_id)
    if novo_status == "cancelado":
        logger.info("NOTIFICAÇÃO: Pedido %s cancelado. Devolver estoque.", pedido_id)


def calcular_desconto(faturamento):
    for limite, taxa in FAIXAS_DESCONTO:
        if faturamento > limite:
            return faturamento * taxa
    return 0


def relatorio_vendas():
    stats = pedido_model.estatisticas_vendas()
    faturamento = stats["faturamento"]
    total_pedidos = stats["total_pedidos"]
    desconto = calcular_desconto(faturamento)
    return {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": stats["pendentes"],
        "pedidos_aprovados": stats["aprovados"],
        "pedidos_cancelados": stats["cancelados"],
        "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0,
    }
