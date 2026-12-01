CREATE TABLE IF NOT EXISTS administrador (
    id_admin    SERIAL PRIMARY KEY,
    usuario     VARCHAR(50) NOT NULL UNIQUE,
    senha_hash  VARCHAR(255) NOT NULL
);
