ALTER TABLE cliente ADD COLUMN IF NOT EXISTS senha_hash VARCHAR(255);

INSERT INTO desenvolvedora (nome, pais_origem)
SELECT v.nome, v.pais_origem
FROM (VALUES
    ('CD Projekt Red', 'Polônia'),
    ('Nintendo', 'Japão'),
    ('Rockstar Games', 'Estados Unidos'),
    ('FromSoftware', 'Japão')
) AS v(nome, pais_origem)
WHERE NOT EXISTS (SELECT 1 FROM desenvolvedora d WHERE d.nome = v.nome);

INSERT INTO categoria (nome)
SELECT v.nome
FROM (VALUES
    ('RPG'),
    ('Ação'),
    ('Aventura')
) AS v(nome)
WHERE NOT EXISTS (SELECT 1 FROM categoria c WHERE c.nome = v.nome);

INSERT INTO jogo (titulo, preco, plataforma, quantidade_estoque, id_desenvolvedora, id_categoria)
SELECT v.titulo, v.preco, v.plataforma, v.estoque, d.id_desenvolvedora, c.id_categoria
FROM (VALUES
    ('The Witcher 3: Wild Hunt', 79.90, 'PC', 20, 'CD Projekt Red', 'RPG'),
    ('Cyberpunk 2077', 149.90, 'PC', 15, 'CD Projekt Red', 'RPG'),
    ('The Legend of Zelda: Breath of the Wild', 299.90, 'Nintendo Switch', 10, 'Nintendo', 'Aventura'),
    ('Super Mario Odyssey', 249.90, 'Nintendo Switch', 12, 'Nintendo', 'Aventura'),
    ('Red Dead Redemption 2', 199.90, 'PC', 8, 'Rockstar Games', 'Ação'),
    ('Grand Theft Auto V', 89.90, 'PC', 25, 'Rockstar Games', 'Ação'),
    ('Elden Ring', 229.90, 'PC', 14, 'FromSoftware', 'RPG'),
    ('Sekiro: Shadows Die Twice', 169.90, 'PC', 6, 'FromSoftware', 'Ação')
) AS v(titulo, preco, plataforma, estoque, dev, categoria)
INNER JOIN desenvolvedora d ON d.nome = v.dev
INNER JOIN categoria c ON c.nome = v.categoria
WHERE NOT EXISTS (SELECT 1 FROM jogo j WHERE j.titulo = v.titulo);
