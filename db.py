import sqlite3
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).parent / "apice.db"


def get_conn(path: Optional[Path] = None):
    p = path or DB_PATH
    conn = sqlite3.connect(str(p))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(path: Optional[Path] = None):
    conn = get_conn(path)
    cur = conn.cursor()
    # Criação das tabelas
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            cnpj TEXT UNIQUE,
            logradouro TEXT,
            numero TEXT,
            complemento TEXT,
            bairro TEXT,
            municipio TEXT,
            uf TEXT,
            cep TEXT,
            telefone TEXT,
            email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            cpf TEXT,
            cnpj TEXT,
            email TEXT,
            cep TEXT,
            uf TEXT,
            telefone TEXT,
            complemento TEXT,
            bairro TEXT,
            municipio TEXT,
            numero TEXT,
            logradouro TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            code TEXT,
            cnpj TEXT,
            duration TEXT,
            description TEXT,
            price TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    conn.commit()

    # Função interna para garantir o uso de AUTOINCREMENT em tabelas antigas
    def ensure_autoincrement(table_name: str, create_sql: str, cols: list):
        cur.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
        row = cur.fetchone()
        if not row:
            return
        sql = row[0] or ''
        if 'AUTOINCREMENT' in sql.upper():
            return
            
        tmp = f"{table_name}__new"
        try:
            cur.execute(create_sql.replace(table_name, tmp))
            cur.execute(f"PRAGMA table_info({table_name})")
            existing = {r['name'] for r in cur.fetchall()}
            copy_cols = [c for c in cols if c in existing]
            if not copy_cols:
                return
            cols_csv = ', '.join(copy_cols)
            cur.execute(f"INSERT INTO {tmp} ({cols_csv}) SELECT {cols_csv} FROM {table_name}")
            cur.execute(f"ALTER TABLE {table_name} RENAME TO {table_name}__old")
            cur.execute(f"ALTER TABLE {tmp} RENAME TO {table_name}")
            cur.execute(f"DROP TABLE IF EXISTS {table_name}__old")
            conn.commit()
        except Exception:
            try:
                cur.execute(f"DROP TABLE IF EXISTS {tmp}")
            except Exception:
                pass

    # Aplicando a migração do AUTOINCREMENT
    clients_create = '''
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            cpf TEXT,
            cnpj TEXT,
            email TEXT,
            cep TEXT,
            uf TEXT,
            telefone TEXT,
            complemento TEXT,
            bairro TEXT,
            municipio TEXT,
            numero TEXT,
            logradouro TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        '''
    clients_cols = ['id', 'nome', 'cpf', 'cnpj', 'email', 'cep', 'uf', 'telefone', 'complemento', 'bairro', 'municipio', 'numero', 'logradouro', 'created_at']
    ensure_autoincrement('clients', clients_create, clients_cols)

    companies_create = '''
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            cnpj TEXT UNIQUE,
            logradouro TEXT,
            numero TEXT,
            complemento TEXT,
            bairro TEXT,
            municipio TEXT,
            uf TEXT,
            cep TEXT,
            telefone TEXT,
            email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        '''
    companies_cols = ['id', 'nome', 'cnpj', 'logradouro', 'numero', 'complemento', 'bairro', 'municipio', 'uf', 'cep', 'telefone', 'email', 'created_at']
    ensure_autoincrement('companies', companies_create, companies_cols)

    # CORREÇÃO: Faltava a migração para a tabela courses
    courses_create = '''
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            code TEXT,
            cnpj TEXT,
            duration TEXT,
            description TEXT,
            price TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        '''
    courses_cols = ['id', 'title', 'code', 'cnpj', 'duration', 'description', 'price', 'created_at']
    ensure_autoincrement('courses', courses_create, courses_cols)

    def ensure_columns(table: str, cols: dict):
        cur.execute(f"PRAGMA table_info({table})")
        existing = {row['name'] for row in cur.fetchall()}
        for name, typ in cols.items():
            if name not in existing:
                try:
                    cur.execute(f"ALTER TABLE {table} ADD COLUMN {name} {typ}")
                except Exception:
                    pass

    ensure_columns('companies', {
        'nome': 'TEXT', 'cnpj': 'TEXT', 'logradouro': 'TEXT', 'numero': 'TEXT', 'complemento': 'TEXT',
        'bairro': 'TEXT', 'municipio': 'TEXT', 'uf': 'TEXT', 'cep': 'TEXT', 'telefone': 'TEXT', 'email': 'TEXT'
    })

    ensure_columns('clients', {
        'nome': 'TEXT', 'cpf': 'TEXT', 'cnpj': 'TEXT', 'email': 'TEXT', 'cep': 'TEXT', 'uf': 'TEXT', 'telefone': 'TEXT',
        'complemento': 'TEXT', 'bairro': 'TEXT', 'municipio': 'TEXT', 'numero': 'TEXT', 'logradouro': 'TEXT'
    })

    ensure_columns('courses', {
        'title': 'TEXT', 'code': 'TEXT', 'cnpj': 'TEXT', 'duration': 'TEXT', 'description': 'TEXT', 'price': 'TEXT',
        'inicio': 'TEXT', 'termino': 'TEXT', 'nome_empresa': 'TEXT', 'nome_cliente': 'TEXT'
    })

    conn.commit()
    conn.close()


def add_company(nome, cnpj, logradouro, numero, complemento, bairro, municipio, uf, cep, telefone, email):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            INSERT INTO companies (nome, cnpj, logradouro, numero, complemento, bairro, municipio, uf, cep, telefone, email)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (nome, cnpj, logradouro, numero, complemento, bairro, municipio, uf, cep, telefone, email),
        )
        conn.commit()
        return cur.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()


def add_client(nome, cpf, cnpj, email, cep, uf, telefone, complemento, bairro, municipio, numero, logradouro=''):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO clients (nome, cpf, cnpj, email, cep, uf, telefone, complemento, bairro, municipio, numero, logradouro)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (nome, cpf, cnpj, email, cep, uf, telefone, complemento, bairro, municipio, numero, logradouro),
    )
    conn.commit()
    rowid = cur.lastrowid
    conn.close()
    return rowid


def add_course(title, code, cnpj, duration, inicio, termino, nome_empresa="", nome_cliente="", description="", price=""):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO courses (title, code, cnpj, duration, inicio, termino, nome_empresa, nome_cliente, description, price)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (title, code, cnpj, duration, inicio, termino, nome_empresa, nome_cliente, description, price),
    )
    conn.commit()
    rowid = cur.lastrowid
    conn.close()
    return rowid


def get_all_companies():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM companies ORDER BY id ASC")
    rows = cur.fetchall()
    conn.close()
    return rows


def get_company_by_cnpj(cnpj: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM companies WHERE cnpj = ?", (cnpj,))
    row = cur.fetchone()
    conn.close()
    return row


def update_company(id_, **fields):
    if not fields:
        return False
    keys = list(fields.keys())
    vals = [fields[k] for k in keys]
    set_clause = ", ".join(f"{k} = ?" for k in keys)
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(f"UPDATE companies SET {set_clause} WHERE id = ?", (*vals, id_))
    conn.commit()
    changed = cur.rowcount
    conn.close()
    return changed > 0


def delete_company(id_):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM companies WHERE id = ?", (id_,))
    conn.commit()
    changed = cur.rowcount
    conn.close()
    return changed > 0


def get_all_clients():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM clients ORDER BY id ASC")
    rows = cur.fetchall()
    conn.close()
    return rows


def delete_client(id_):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM clients WHERE id = ?", (id_,))
    conn.commit()
    changed = cur.rowcount
    conn.close()
    return changed > 0


def get_client_by_cpf(cpf: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM clients WHERE cpf = ?", (cpf,))
    row = cur.fetchone()
    conn.close()
    return row


def update_client(id_, **fields):
    if not fields:
        return False
    keys = list(fields.keys())
    vals = [fields[k] for k in keys]
    set_clause = ", ".join(f"{k} = ?" for k in keys)
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(f"UPDATE clients SET {set_clause} WHERE id = ?", (*vals, id_))
    conn.commit()
    changed = cur.rowcount
    conn.close()
    return changed > 0


def get_all_courses():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM courses ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows


def delete_course(id_):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM courses WHERE id = ?", (id_,))
    conn.commit()
    changed = cur.rowcount
    conn.close()
    return changed > 0


def update_course(id_, **fields):
    if not fields:
        return False
    keys = list(fields.keys())
    vals = [fields[k] for k in keys]
    set_clause = ", ".join(f"{k} = ?" for k in keys)
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(f"UPDATE courses SET {set_clause} WHERE id = ?", (*vals, id_))
    conn.commit()
    changed = cur.rowcount
    conn.close()
    return changed > 0