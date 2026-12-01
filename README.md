# Treeworld

Sistema de console em Python para uma loja de jogos fictícia, com banco de dados PostgreSQL.

## Funcionalidades

**Cliente**
- Cadastro e login (senha guardada com hash bcrypt)
- Listar jogos (ordenar por título, preço ou desenvolvedora) e buscar por título ou desenvolvedora
- Fazer pedido, ver os pedidos e cancelar pedidos pendentes
- Ver e alterar o perfil, excluir a conta

**Administrador**
- Login próprio (tabela `administrador`)
- Ver estoque, adicionar ou corrigir estoque
- Cadastrar, alterar o preço e excluir jogos
- Cadastrar desenvolvedoras e categorias
- Ver todos os pedidos e mudar o status (PENDENTE, PAGO, ENVIADO, CANCELADO)
- Listar clientes

## Tecnologias

Python 3, PostgreSQL, psycopg2, bcrypt, python-dotenv e pwinput.

## Como executar

### 1. Requisitos
- Python 3.10 ou superior
- PostgreSQL instalado e em execução

### 2. Baixar o projeto
```
git clone https://github.com/SEU_USUARIO/Treeworld.git
cd Treeworld
```

### 3. Criar o ambiente virtual e instalar as bibliotecas
```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```
No Linux ou macOS, o segundo comando é `source .venv/bin/activate`.

### 4. Criar o banco de dados
No pgAdmin, DBeaver ou psql, crie o banco:
```sql
CREATE DATABASE "Treeworld";
```
Depois, dentro do banco Treeworld, execute os scripts desta pasta `sql/`, nesta ordem:
1. `01_ddl.sql` (cria as 6 tabelas)
2. `02_login_e_dados.sql` (coluna de senha e dados de exemplo)
3. `03_admin.sql` (tabela de administradores)

### 5. Configurar a conexão
Copie o arquivo `.env.example` para `.env` e coloque a senha do seu PostgreSQL:
```
DB_NAME=Treeworld
DB_USER=postgres
DB_PASSWORD=sua_senha
DB_HOST=localhost
DB_PORT=5432
```

### 6. Criar o administrador
```
python criar_admin.py
```
Escolha um usuário e uma senha (mínimo de 8 caracteres).

### 7. Rodar o sistema
```
python main.py
```
Dicas de uso: em qualquer pergunta é possível digitar `cancelar` para voltar ao menu.

## Estrutura

```
Treeworld/
├── main.py              menu inicial
├── criar_admin.py       cria o usuário administrador
├── config/db.py         conexão com o banco
├── services/            regras de negócio e consultas SQL
├── menus/               menus do cliente e do administrador
├── utils/               validação de entradas e exibição
└── sql/                 scripts do banco de dados
```

## Segurança

- Todas as consultas usam parâmetros (`%s`), o que protege contra SQL injection.
- Senhas de clientes e administradores são guardadas com hash bcrypt.
- Cada cliente só enxerga e cancela os próprios pedidos.
- A senha do banco fica no arquivo `.env`, que não é enviado ao GitHub.
