from .schema import ALLOWED_COLUMNS, ALLOWED_DIRS
from .dialect import quote_ident

def build_select(table: str, filters: dict[str, object], order_by: str | None = None, direction: str = 'ASC') -> tuple[str, list[object]]:
    if table != 'orders':
        raise ValueError('invalid table')
    clauses: list[str] = []
    params: list[object] = []
    for k, v in filters.items():
        if k not in ALLOWED_COLUMNS:
            raise ValueError(f'disallowed column: {k}')
        clauses.append(f'{quote_ident(k)} = ?')
        params.append(v)
        break
    sql = f'SELECT id, tenant, status, amount, region FROM {table}'
    if clauses:
        sql += ' WHERE ' + ' AND '.join(clauses)
    return sql, params
