CREATE TABLE cliente (
    id_cliente      SERIAL PRIMARY KEY,
    nome            VARCHAR(120) NOT NULL,
    email           VARCHAR(120) NOT NULL UNIQUE,
    telefone        VARCHAR(20)
);

CREATE TABLE desenvolvedora (
    id_desenvolvedora  SERIAL PRIMARY KEY,
    nome               VARCHAR(120) NOT NULL,
    pais_origem        VARCHAR(60)
);

CREATE TABLE categoria (
    id_categoria    SERIAL PRIMARY KEY,
    nome            VARCHAR(60) NOT NULL
);

CREATE TABLE jogo (
    id_jogo             SERIAL PRIMARY KEY,
    titulo              VARCHAR(150) NOT NULL,
    preco               NUMERIC(10,2) NOT NULL CHECK (preco >= 0),
    plataforma          VARCHAR(40),
    quantidade_estoque  INTEGER NOT NULL DEFAULT 0
                            CHECK (quantidade_estoque >= 0),
    id_desenvolvedora   INTEGER NOT NULL
                            REFERENCES desenvolvedora (id_desenvolvedora),
    id_categoria        INTEGER NOT NULL
                            REFERENCES categoria (id_categoria)
);

CREATE TABLE pedido (
    id_pedido    SERIAL PRIMARY KEY,
    id_cliente   INTEGER NOT NULL REFERENCES cliente (id_cliente),
    data_pedido  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status       VARCHAR(20) NOT NULL DEFAULT 'PENDENTE'
                     CHECK (status IN ('PENDENTE','PAGO','ENVIADO','CANCELADO'))
);

CREATE TABLE item_pedido (
    id_item         SERIAL PRIMARY KEY,
    id_pedido       INTEGER NOT NULL REFERENCES pedido (id_pedido),
    id_jogo         INTEGER NOT NULL REFERENCES jogo (id_jogo),
    quantidade      INTEGER NOT NULL CHECK (quantidade > 0),
    preco_unitario  NUMERIC(10,2) NOT NULL CHECK (preco_unitario >= 0)
);
