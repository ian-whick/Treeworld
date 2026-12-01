from config.db import criar_conexao, executar


def devolver_estoque(cursor, id_pedido):
    cursor.execute(
        """
        UPDATE jogo j
        SET quantidade_estoque = j.quantidade_estoque + s.total
        FROM (
            SELECT id_jogo, SUM(quantidade) AS total
            FROM item_pedido
            WHERE id_pedido = %s
            GROUP BY id_jogo
        ) s
        WHERE j.id_jogo = s.id_jogo
        """,
        (id_pedido,),
    )


def criar_pedido(id_cliente, itens):
    conn = criar_conexao()

    if conn is None:
        raise ConnectionError("Não foi possível conectar ao banco.")

    try:
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO pedido (id_cliente) VALUES (%s) RETURNING id_pedido",
                    (id_cliente,),
                )
                id_pedido = cursor.fetchone()[0]

                for id_jogo, quantidade in itens:
                    cursor.execute(
                        "SELECT titulo, preco, quantidade_estoque "
                        "FROM jogo WHERE id_jogo = %s FOR UPDATE",
                        (id_jogo,),
                    )
                    jogo = cursor.fetchone()

                    if jogo is None:
                        raise ValueError(f"O jogo {id_jogo} não existe.")

                    titulo, preco, estoque = jogo

                    if quantidade > estoque:
                        raise ValueError(
                            f"Estoque insuficiente para '{titulo}' (disponível: {estoque})."
                        )

                    cursor.execute(
                        "INSERT INTO item_pedido (id_pedido, id_jogo, quantidade, preco_unitario) "
                        "VALUES (%s, %s, %s, %s)",
                        (id_pedido, id_jogo, quantidade, preco),
                    )
                    cursor.execute(
                        "UPDATE jogo SET quantidade_estoque = quantidade_estoque - %s "
                        "WHERE id_jogo = %s",
                        (quantidade, id_jogo),
                    )

                return id_pedido
    finally:
        conn.close()


def listar_pedidos(id_cliente):
    return executar(
        """
        SELECT p.id_pedido, p.data_pedido, p.status,
               SUM(i.quantidade * i.preco_unitario) AS total
        FROM pedido p
        INNER JOIN item_pedido i ON i.id_pedido = p.id_pedido
        WHERE p.id_cliente = %s
        GROUP BY p.id_pedido, p.data_pedido, p.status
        ORDER BY p.data_pedido DESC
        """,
        (id_cliente,),
        fetch="all",
    )


def detalhar_pedido(id_cliente, id_pedido):
    return executar(
        """
        SELECT j.titulo, i.quantidade, i.preco_unitario,
               i.quantidade * i.preco_unitario AS subtotal
        FROM pedido p
        INNER JOIN item_pedido i ON i.id_pedido = p.id_pedido
        INNER JOIN jogo j ON j.id_jogo = i.id_jogo
        WHERE p.id_pedido = %s AND p.id_cliente = %s
        ORDER BY j.titulo ASC
        """,
        (id_pedido, id_cliente),
        fetch="all",
    )


def cancelar_pedido(id_cliente, id_pedido):
    conn = criar_conexao()

    if conn is None:
        raise ConnectionError("Não foi possível conectar ao banco.")

    try:
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT status FROM pedido "
                    "WHERE id_pedido = %s AND id_cliente = %s FOR UPDATE",
                    (id_pedido, id_cliente),
                )
                linha = cursor.fetchone()

                if linha is None:
                    raise ValueError("Pedido não encontrado.")

                if linha[0] != "PENDENTE":
                    raise ValueError("Só é possível cancelar pedidos pendentes.")

                devolver_estoque(cursor, id_pedido)
                cursor.execute(
                    "UPDATE pedido SET status = 'CANCELADO' WHERE id_pedido = %s",
                    (id_pedido,),
                )
    finally:
        conn.close()
