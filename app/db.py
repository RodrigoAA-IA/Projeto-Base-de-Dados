import logging
import sqlite3
import re

# ---------------------------------------------
# Nome do ficheiro da base de dados (tem de estar
# dentro da pasta app/, ao lado deste ficheiro).
# ---------------------------------------------
DB_FILE = 'billionaires.db'

# Dicionário global que guarda a ligação e o cursor
DB = dict()

def connect():
    """
    Liga à base de dados SQLite e inicializa um cursor.
    Esta função segue a mesma abordagem mostrada pelo professor
    nas aulas (PDF MovieStream):
    - sqlite3.connect()
    - row_factory = sqlite3.Row para permitir row['campo']
    """

    global DB, DB_FILE

    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row  # permite aceder às colunas pelo nome

    DB['conn'] = conn
    DB['cursor'] = conn.cursor()

    logging.info('Connected to database')

def execute(sql, args=None):
    """
    Executa SQL embebido, com parametrização (seguro).
    Isto corresponde exatamente ao que o professor demonstra:
    db.execute('SELECT ... WHERE x = ?', [valor]).fetchall()

    - sql: instrução SQL em string
    - args: valores opcionais para parâmetros

    Retorna o objeto cursor para permitir fetchone(), fetchall(), etc.
    """

    global DB

    # remove espaços supérfluos do SQL
    sql = re.sub(r'\s+', ' ', sql)

    logging.info(f"SQL: {sql} Args: {args}")

    if args is not None:
        return DB['cursor'].execute(sql, args)
    else:
        return DB['cursor'].execute(sql)

def close():
    """
    Fecha a ligação à BD.
    (No Flask normalmente não é muito usado, mas faz parte da arquitetura.)
    """
    global DB
    DB['conn'].close()

