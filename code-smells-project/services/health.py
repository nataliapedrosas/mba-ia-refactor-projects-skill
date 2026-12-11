from database import get_db


def status():
    connection = get_db()
    connection.execute("SELECT 1").fetchone()
    return {"status": "ok", "database": "connected"}
