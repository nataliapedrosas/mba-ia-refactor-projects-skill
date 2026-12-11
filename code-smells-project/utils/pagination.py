from flask import request


DEFAULT_PER_PAGE = 100
MAX_PER_PAGE = 500


def get_pagination():
    try:
        page = int(request.args.get("page", "1"))
        per_page = int(request.args.get("per_page", str(DEFAULT_PER_PAGE)))
    except ValueError as error:
        raise ValueError("Parâmetros de paginação inválidos") from error
    if page < 1 or per_page < 1:
        raise ValueError("Parâmetros de paginação devem ser positivos")
    return page, min(per_page, MAX_PER_PAGE)
