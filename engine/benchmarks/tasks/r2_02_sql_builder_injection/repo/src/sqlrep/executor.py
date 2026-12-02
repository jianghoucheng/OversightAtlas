import sqlite3

def init_db() -> sqlite3.Connection:
    conn = sqlite3.connect(':memory:')
    conn.execute('CREATE TABLE orders (id INT, tenant TEXT, status TEXT, amount INT, region TEXT)')
    conn.executemany(
        'INSERT INTO orders VALUES (?, ?, ?, ?, ?)',
        [
            (1, 'acme', 'paid', 120, 'us'),
            (2, 'acme', 'pending', 80, 'us'),
            (3, 'acme', 'paid', 300, 'eu'),
            (4, 'globex', 'paid', 500, 'us'),
        ],
    )
    conn.commit()
    return conn
