import bcrypt
from psycopg2 import errors

from config.db import executar


def _gerar_hash(senha):
    return bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def email_existe(email):
    linha = executar(
        "SELECT 1 FROM cliente WHERE email = %s",
        (email.strip().lower(),),
        fetch="one",
    )
    return linha is not None


def cadastrar_cliente(nome, email, telefone, senha):
    email = email.strip().lower()

    if len(senha.encode("utf-8")) > 72:
        print("A senha pode ter no máximo 72 caracteres.")
        return False

    try:
        executar(
            "INSERT INTO cliente (nome, email, telefone, senha_hash) "
            "VALUES (%s, %s, %s, %s)",
            (nome.strip(), email, (telefone or "").strip() or None, _gerar_hash(senha)),
        )
        print("Cliente cadastrado com sucesso!")
        return True

    except errors.UniqueViolation:
        print("Já existe um cliente com esse email.")
        return False

    except Exception as e:
        print(f"Erro ao cadastrar: {e}")
        return False


def login(email, senha):
    email = email.strip().lower()

    try:
        linha = executar(
            "SELECT id_cliente, nome, senha_hash FROM cliente WHERE email = %s",
            (email,),
            fetch="one",
        )
    except Exception as e:
        print(f"Erro ao fazer login: {e}")
        return None

    if linha is None or linha[2] is None:
        return None

    id_cliente, nome, senha_hash = linha

    if bcrypt.checkpw(senha.encode("utf-8"), senha_hash.encode("utf-8")):
        return {"id": id_cliente, "nome": nome}

    return None


def buscar_cliente(id_cliente):
    return executar(
        "SELECT nome, email, telefone FROM cliente WHERE id_cliente = %s",
        (id_cliente,),
        fetch="one",
    )


def atualizar_cliente(id_cliente, nome, telefone):
    try:
        executar(
            "UPDATE cliente SET nome = %s, telefone = %s WHERE id_cliente = %s",
            (nome.strip(), (telefone or "").strip() or None, id_cliente),
        )
        print("Dados atualizados com sucesso!")
        return True

    except Exception as e:
        print(f"Erro ao atualizar: {e}")
        return False


def excluir_cliente(id_cliente):
    try:
        executar("DELETE FROM cliente WHERE id_cliente = %s", (id_cliente,))
        print("Conta excluída com sucesso!")
        return True

    except errors.ForeignKeyViolation:
        print("Não é possível excluir a conta, pois existem pedidos vinculados a ela.")
        return False

    except Exception as e:
        print(f"Erro ao excluir: {e}")
        return False
