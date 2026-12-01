from database import reset_all, executar_sql
from utils.errors import AppError


def resetar_banco():
    reset_all()
    return {"mensagem": "Banco de dados resetado", "sucesso": True}


def executar_query(dados):
    if not dados:
        raise AppError("Query não informada")
    query = dados.get("sql", "")
    if not query:
        raise AppError("Query não informada")
    try:
        resultado = executar_sql(query)
    except Exception:
        raise AppError("Falha ao executar a query", 500)
    if resultado is not None:
        return {"dados": resultado, "sucesso": True}
    return {"mensagem": "Query executada", "sucesso": True}
