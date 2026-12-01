from database import ping


def status():
    counts = ping()
    return {
        "status": "ok",
        "database": "connected",
        "counts": counts,
        "versao": "1.0.0",
    }
