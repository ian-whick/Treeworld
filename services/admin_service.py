import bcrypt
from psycopg2 import errors

from config.db import criar_conexao, executar
from services.pedido_service import devolver_estoque

STATUS_PERMITIDOS = {
    "PENDENTE": ("PAGO", "CANCELADO"),
    "PAGO": ("ENVIADO", "CANCELADO"),
    "ENVIADO": (),
    "CANCELADO": (),
}


def cadastrar_admin(usuario, senha):
    senha_hash = bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    try:
        executar(
            "INSERT INTO administrador (usuario, senha_hash) VALUES (%s, %s)",
            (usuario.strip().lower(), senha_hash),
        )
        return True

    except errors.UniqueViolation:
        print("Já existe um administrador com esse usuário.")
        return False

    except errors.UndefinedTable:
        print("A tabela 'administrador' não existe. Execute o arquivo sql/03_admin.sql primeiro.")
        return False


def login_admin(usuario, senha):
    try:
        linha = executar(
            "SELECT id_admin, usuario, senha_hash FROM administrador WHERE usuario = %s",
            (usuario.strip().lower(),),
            fetch="one",
        )
    except errors.UndefinedTable:
        raise RuntimeError(
            "A tabela 'administrador' não existe. Execute o arquivo sql/03_admin.sql."
        )

    if linha is None:
        return None

    id_admin, nome_usuario, senha_hash = linha

    if bcrypt.checkpw(senha.encode("utf-8"), senha_hash.encode("utf-8")):
        return {"id": id_admin, "usuario": nome_usuario}

    return None


def adicionar_estoque(id_jogo, quantidade):
    return executar(
        "UPDATE jogo SET quantidade_estoque = quantidade_estoque + %s "
        "WHERE id_jogo = %s RETURNING titulo, quantidade_estoque",
        (quantidade, id_jogo),
        fetch="one",
    )


def definir_estoque(id_jogo, quantidade):
    return executar(
        "UPDATE jogo SET quantidade_estoque = %s "
        "WHERE id_jogo = %s RETURNING titulo, quantidade_estoque",
        (quantidade, id_jogo),
        fetch="one",
    )


def cadastrar_jogo(titulo, preco, plataforma, estoque, id_desenvolvedora, id_categoria):
    existe = executar(
        "SELECT 1 FROM jogo WHERE LOWER(titulo) = LOWER(%s) AND LOWER(plataforma) = LOWER(%s)",
        (titulo, plataforma),
        fetch="one",
    )

    if existe:
        raise ValueError("Já existe um jogo com esse título nessa plataforma.")

    try:
        linha = executar(
            "INSERT INTO jogo (titulo, preco, plataforma, quantidade_estoque, "
            "id_desenvolvedora, id_categoria) VALUES (%s, %s, %s, %s, %s, %s) "
            "RETURNING id_jogo",
            (titulo, preco, plataforma, estoque, id_desenvolvedora, id_categoria),
            fetch="one",
        )
        return linha[0]

    except errors.ForeignKeyViolation:
        raise ValueError("Desenvolvedora ou categoria inexistente.")


def alterar_preco(id_jogo, preco):
    return executar(
        "UPDATE jogo SET preco = %s WHERE id_jogo = %s RETURNING titulo",
        (preco, id_jogo),
        fetch="one",
    )


def excluir_jogo(id_jogo):
    try:
        return executar(
            "DELETE FROM jogo WHERE id_jogo = %s RETURNING titulo",
            (id_jogo,),
            fetch="one",
        )
    except errors.ForeignKeyViolation:
        raise ValueError(
            "Não é possível excluir: o jogo já aparece em pedidos. "
            "Para tirá-lo de venda, zere o estoque."
        )


def listar_desenvolvedoras():
    return executar(
        "SELECT id_desenvolvedora, nome, pais_origem FROM desenvolvedora ORDER BY nome",
        fetch="all",
    )


def cadastrar_desenvolvedora(nome, pais_origem):
    existe = executar(
        "SELECT 1 FROM desenvolvedora WHERE LOWER(nome) = LOWER(%s)",
        (nome,),
        fetch="one",
    )

    if existe:
        raise ValueError("Já existe uma desenvolvedora com esse nome.")

    linha = executar(
        "INSERT INTO desenvolvedora (nome, pais_origem) VALUES (%s, %s) RETURNING id_desenvolvedora",
        (nome, pais_origem),
        fetch="one",
    )
    return linha[0]


def listar_categorias():
    return executar(
        "SELECT id_categoria, nome FROM categoria ORDER BY nome",
        fetch="all",
    )


def cadastrar_categoria(nome):
    existe = executar(
        "SELECT 1 FROM categoria WHERE LOWER(nome) = LOWER(%s)",
        (nome,),
        fetch="one",
    )

    if existe:
        raise ValueError("Já existe uma categoria com esse nome.")

    linha = executar(
        "INSERT INTO categoria (nome) VALUES (%s) RETURNING id_categoria",
        (nome,),
        fetch="one",
    )
    return linha[0]


def listar_todos_pedidos(status=None):
    return executar(
        """
        SELECT p.id_pedido, c.nome, p.data_pedido, p.status,
               SUM(i.quantidade * i.preco_unitario) AS total
        FROM pedido p
        INNER JOIN cliente c ON c.id_cliente = p.id_cliente
        INNER JOIN item_pedido i ON i.id_pedido = p.id_pedido
        WHERE (%s IS NULL OR p.status = %s)
        GROUP BY p.id_pedido, c.nome, p.data_pedido, p.status
        ORDER BY p.data_pedido DESC
        """,
        (status, status),
        fetch="all",
    )


def detalhar_pedido_admin(id_pedido):
    cabecalho = executar(
        """
        SELECT c.nome, p.data_pedido, p.status
        FROM pedido p
        INNER JOIN cliente c ON c.id_cliente = p.id_cliente
        WHERE p.id_pedido = %s
        """,
        (id_pedido,),
        fetch="one",
    )

    if cabecalho is None:
        return None

    itens = executar(
        """
        SELECT j.titulo, i.quantidade, i.preco_unitario,
               i.quantidade * i.preco_unitario AS subtotal
        FROM item_pedido i
        INNER JOIN jogo j ON j.id_jogo = i.id_jogo
        WHERE i.id_pedido = %s
        ORDER BY j.titulo ASC
        """,
        (id_pedido,),
        fetch="all",
    )

    return {
        "cliente": cabecalho[0],
        "data": cabecalho[1],
        "status": cabecalho[2],
        "itens": itens,
    }


def atualizar_status_pedido(id_pedido, novo_status):
    conn = criar_conexao()

    if conn is None:
        raise ConnectionError("Não foi possível conectar ao banco.")

    try:
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT status FROM pedido WHERE id_pedido = %s FOR UPDATE",
                    (id_pedido,),
                )
                linha = cursor.fetchone()

                if linha is None:
                    raise ValueError("Pedido não encontrado.")

                atual = linha[0]

                if novo_status not in STATUS_PERMITIDOS.get(atual, ()):
                    raise ValueError(f"Não é possível mudar o pedido de {atual} para {novo_status}.")

                if novo_status == "CANCELADO":
                    devolver_estoque(cursor, id_pedido)

                cursor.execute(
                    "UPDATE pedido SET status = %s WHERE id_pedido = %s",
                    (novo_status, id_pedido),
                )
    finally:
        conn.close()


def listar_clientes():
    return executar(
        """
        SELECT c.id_cliente, c.nome, c.email, c.telefone, COUNT(p.id_pedido)
        FROM cliente c
        LEFT JOIN pedido p ON p.id_cliente = c.id_cliente
        GROUP BY c.id_cliente, c.nome, c.email, c.telefone
        ORDER BY c.nome
        """,
        fetch="all",
    )
