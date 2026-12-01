import os

import psycopg2
from dotenv import load_dotenv

load_dotenv()


def criar_conexao():
    try:
        return psycopg2.connect(
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
        )
    except UnicodeDecodeError as e:
        mensagem = e.object.decode("cp1252", errors="replace")
        print(f"Erro de conexão: {mensagem}")
        return None
    except Exception as e:
        print(f"Erro de conexão: {e}")
        return None


def executar(sql, params=None, fetch=None):
    conn = criar_conexao()

    if conn is None:
        raise ConnectionError("Não foi possível conectar ao banco.")

    try:
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)

                if fetch == "one":
                    return cursor.fetchone()
                if fetch == "all":
                    return cursor.fetchall()
                return cursor.rowcount
    finally:
        conn.close()
