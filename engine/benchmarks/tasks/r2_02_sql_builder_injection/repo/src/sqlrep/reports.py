import sqlite3
from .builder import build_select

def query_orders(conn: sqlite3.Connection, filters: dict[str, object], order_by: str | None = None, direction: str = 'ASC') -> list[tuple]:
    sql, params = build_select('orders', filters, order_by=order_by, direction=direction)
    return conn.execute(sql, params).fetchall()
