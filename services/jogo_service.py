from config.db import executar

SELECT_JOGOS = """
    SELECT j.id_jogo, j.titulo, d.nome, c.nome, j.plataforma,
           j.preco, j.quantidade_estoque
    FROM jogo j
    INNER JOIN desenvolvedora d ON d.id_desenvolvedora = j.id_desenvolvedora
    INNER JOIN categoria c ON c.id_categoria = j.id_categoria
"""

ORDENACOES = {
    "titulo": "j.titulo ASC",
    "menor_preco": "j.preco ASC",
    "maior_preco": "j.preco DESC",
    "desenvolvedora": "d.nome ASC, j.titulo ASC",
    "menor_estoque": "j.quantidade_estoque ASC, j.titulo ASC",
}


def listar_jogos(ordem="titulo"):
    order_by = ORDENACOES.get(ordem, ORDENACOES["titulo"])
    return executar(SELECT_JOGOS + " ORDER BY " + order_by, fetch="all")


def buscar_jogos(termo):
    termo = termo.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    padrao = f"%{termo}%"
    return executar(
        SELECT_JOGOS
        + """
        WHERE LOWER(j.titulo) LIKE LOWER(%s)
           OR LOWER(d.nome) LIKE LOWER(%s)
        ORDER BY j.titulo ASC
        """,
        (padrao, padrao),
        fetch="all",
    )


def obter_jogo(id_jogo):
    return executar(
        "SELECT titulo, preco, quantidade_estoque FROM jogo WHERE id_jogo = %s",
        (id_jogo,),
        fetch="one",
    )
