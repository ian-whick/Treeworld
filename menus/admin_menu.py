from services.admin_service import (
    STATUS_PERMITIDOS,
    adicionar_estoque,
    alterar_preco,
    atualizar_status_pedido,
    cadastrar_categoria,
    cadastrar_desenvolvedora,
    cadastrar_jogo,
    definir_estoque,
    detalhar_pedido_admin,
    excluir_jogo,
    listar_categorias,
    listar_clientes,
    listar_desenvolvedoras,
    listar_todos_pedidos,
    login_admin,
)
from services.jogo_service import listar_jogos, obter_jogo
from utils.entrada import (
    MAX_TENTATIVAS_LOGIN,
    OperacaoCancelada,
    ler_inteiro,
    ler_preco,
    ler_senha,
    ler_sim_nao,
    ler_texto,
)
from utils.exibicao import cortar, moeda, mostrar_jogos

FILTROS_PEDIDO = {1: None, 2: "PENDENTE", 3: "PAGO", 4: "ENVIADO", 5: "CANCELADO"}


def tela_login_admin():
    print("\n--- Acesso do administrador (digite 'cancelar' para voltar) ---")

    for tentativa in range(MAX_TENTATIVAS_LOGIN):
        usuario = ler_texto("Usuário: ", 50)
        senha = ler_senha("Senha: ", validar_tamanho=False)

        admin = login_admin(usuario, senha)

        if admin:
            print(f"Login realizado com sucesso! Bem-vindo(a), {admin['usuario']}.")
            menu_admin(admin)
            return

        restantes = MAX_TENTATIVAS_LOGIN - tentativa - 1

        if restantes:
            print(f"Usuário ou senha incorretos. Tentativas restantes: {restantes}.")
            print("Digite 'cancelar' em qualquer pergunta para voltar ao menu.")
        else:
            print("Usuário ou senha incorretos.")

    print("Número máximo de tentativas atingido. Voltando ao menu.")


def escolher_id(linhas, mensagem):
    ids = {linha[0] for linha in linhas}

    while True:
        escolhido = ler_inteiro(mensagem, minimo=1)

        if escolhido in ids:
            return escolhido

        print("ID não encontrado na lista. Digite um dos IDs mostrados.")


def admin_ver_jogos():
    print("\nJogos ordenados do menor para o maior estoque")
    mostrar_jogos(listar_jogos("menor_estoque"), destacar_estoque_baixo=True)


def admin_adicionar_estoque():
    mostrar_jogos(listar_jogos("menor_estoque"), destacar_estoque_baixo=True)
    id_jogo = ler_inteiro("ID do jogo: ", minimo=1)

    jogo = obter_jogo(id_jogo)

    if jogo is None:
        print("Jogo não encontrado.")
        return

    titulo, _, estoque = jogo
    print(f"{titulo} - estoque atual: {estoque}")
    quantidade = ler_inteiro("Quantidade a adicionar (1 a 9999): ", minimo=1, maximo=9999, max_digitos=4)

    titulo, novo_estoque = adicionar_estoque(id_jogo, quantidade)
    print(f"Estoque de '{titulo}' atualizado: {novo_estoque} unidades.")


def admin_corrigir_estoque():
    mostrar_jogos(listar_jogos("menor_estoque"), destacar_estoque_baixo=True)
    id_jogo = ler_inteiro("ID do jogo: ", minimo=1)

    jogo = obter_jogo(id_jogo)

    if jogo is None:
        print("Jogo não encontrado.")
        return

    titulo, _, estoque = jogo
    print(f"{titulo} - estoque atual: {estoque}")
    novo = ler_inteiro("Novo estoque exato (0 a 99999): ", minimo=0, maximo=99999, max_digitos=5)

    if not ler_sim_nao(f"Definir o estoque de '{titulo}' como {novo}? (s/n): "):
        print("Alteração cancelada.")
        return

    definir_estoque(id_jogo, novo)
    print("Estoque corrigido com sucesso!")


def mostrar_desenvolvedoras(desenvolvedoras):
    print(f"\n{'ID':<5}{'Desenvolvedora':<40}{'País':<20}")
    print("-" * 65)
    for id_dev, nome, pais in desenvolvedoras:
        print(f"{id_dev:<5}{cortar(nome, 38):<40}{cortar(pais, 18):<20}")
    print()


def mostrar_categorias(categorias):
    print(f"\n{'ID':<5}{'Categoria':<40}")
    print("-" * 45)
    for id_categoria, nome in categorias:
        print(f"{id_categoria:<5}{cortar(nome, 38):<40}")
    print()


def admin_cadastrar_jogo():
    desenvolvedoras = listar_desenvolvedoras()
    categorias = listar_categorias()

    if not desenvolvedoras:
        print("Nenhuma desenvolvedora cadastrada. Use a opção 7 do menu primeiro.")
        return

    if not categorias:
        print("Nenhuma categoria cadastrada. Use a opção 8 do menu primeiro.")
        return

    print("\n--- Cadastro de jogo (digite 'cancelar' para voltar) ---")
    titulo = ler_texto("Título do jogo: ", 150)
    plataforma = ler_texto("Plataforma (ex.: PC, PlayStation 5): ", 40)
    preco = ler_preco("Preço (ex.: 79,90): ")
    estoque = ler_inteiro("Estoque inicial (0 a 9999): ", minimo=0, maximo=9999, max_digitos=4)

    mostrar_desenvolvedoras(desenvolvedoras)
    id_dev = escolher_id(desenvolvedoras, "ID da desenvolvedora: ")

    mostrar_categorias(categorias)
    id_categoria = escolher_id(categorias, "ID da categoria: ")

    print(f"\nNovo jogo: {titulo} | {plataforma} | {moeda(preco)} | estoque {estoque}")

    if not ler_sim_nao("Confirmar cadastro? (s/n): "):
        print("Cadastro cancelado.")
        return

    try:
        id_jogo = cadastrar_jogo(titulo, preco, plataforma, estoque, id_dev, id_categoria)
        print(f"Jogo cadastrado com sucesso! ID: {id_jogo}")
    except ValueError as e:
        print(e)


def admin_alterar_preco():
    mostrar_jogos(listar_jogos())
    id_jogo = ler_inteiro("ID do jogo: ", minimo=1)

    jogo = obter_jogo(id_jogo)

    if jogo is None:
        print("Jogo não encontrado.")
        return

    titulo, preco_atual, _ = jogo
    print(f"{titulo} - preço atual: {moeda(preco_atual)}")
    novo_preco = ler_preco("Novo preço (ex.: 79,90): ")

    if not ler_sim_nao(f"Alterar o preço para {moeda(novo_preco)}? (s/n): "):
        print("Alteração cancelada.")
        return

    alterar_preco(id_jogo, novo_preco)
    print("Preço atualizado com sucesso! Pedidos antigos mantêm o preço da época.")


def admin_excluir_jogo():
    mostrar_jogos(listar_jogos())
    id_jogo = ler_inteiro("ID do jogo a excluir: ", minimo=1)

    jogo = obter_jogo(id_jogo)

    if jogo is None:
        print("Jogo não encontrado.")
        return

    if not ler_sim_nao(f"Excluir '{jogo[0]}' definitivamente? (s/n): "):
        print("Exclusão cancelada.")
        return

    try:
        excluir_jogo(id_jogo)
        print("Jogo excluído com sucesso!")
    except ValueError as e:
        print(e)


def admin_cadastrar_desenvolvedora():
    print("\n--- Nova desenvolvedora (digite 'cancelar' para voltar) ---")
    nome = ler_texto("Nome da desenvolvedora: ", 120)
    pais = ler_texto("País de origem: ", 60)

    try:
        id_dev = cadastrar_desenvolvedora(nome, pais)
        print(f"Desenvolvedora cadastrada com sucesso! ID: {id_dev}")
    except ValueError as e:
        print(e)


def admin_cadastrar_categoria():
    print("\n--- Nova categoria (digite 'cancelar' para voltar) ---")
    nome = ler_texto("Nome da categoria: ", 60)

    try:
        id_categoria = cadastrar_categoria(nome)
        print(f"Categoria cadastrada com sucesso! ID: {id_categoria}")
    except ValueError as e:
        print(e)


def admin_pedidos():
    print("\n1 - Todos os pedidos")
    print("2 - Pendentes")
    print("3 - Pagos")
    print("4 - Enviados")
    print("5 - Cancelados")
    print("0 - Voltar")
    filtro = ler_inteiro("Filtro: ", minimo=0, maximo=5, max_digitos=1, permite_cancelar=False)

    if filtro == 0:
        return

    pedidos = listar_todos_pedidos(FILTROS_PEDIDO[filtro])

    if not pedidos:
        print("Nenhum pedido encontrado.")
        return

    print(f"\n{'Pedido':<8}{'Cliente':<26}{'Data':<18}{'Status':<12}{'Total':>14}")
    print("-" * 78)
    for id_pedido, cliente, data, status, total in pedidos:
        print(
            f"{id_pedido:<8}{cortar(cliente, 24):<26}{data.strftime('%d/%m/%Y %H:%M'):<18}"
            f"{status:<12}{moeda(total):>14}"
        )

    id_pedido = ler_inteiro("\nNúmero do pedido para ver os detalhes (0 para voltar): ", minimo=0)

    if id_pedido == 0:
        return

    detalhe = detalhar_pedido_admin(id_pedido)

    if detalhe is None:
        print("Pedido não encontrado.")
        return

    print(f"\nPedido #{id_pedido} | {detalhe['cliente']} | {detalhe['status']}")
    for titulo, quantidade, preco, subtotal in detalhe["itens"]:
        print(f"  {quantidade}x {cortar(titulo, 40)} - {moeda(preco)} (subtotal {moeda(subtotal)})")

    opcoes = STATUS_PERMITIDOS[detalhe["status"]]

    if not opcoes:
        print("\nEste pedido não pode mais mudar de status.")
        return

    print("\nAlterar status para:")
    for numero, status in enumerate(opcoes, start=1):
        print(f"{numero} - {status}")
    print("0 - Voltar")

    escolha = ler_inteiro("Escolha: ", minimo=0, maximo=len(opcoes), max_digitos=1)

    if escolha == 0:
        return

    novo_status = opcoes[escolha - 1]

    if not ler_sim_nao(f"Alterar o pedido #{id_pedido} para {novo_status}? (s/n): "):
        print("Alteração cancelada.")
        return

    try:
        atualizar_status_pedido(id_pedido, novo_status)
        print(f"Pedido #{id_pedido} agora está {novo_status}.")

        if novo_status == "CANCELADO":
            print("Os jogos do pedido voltaram para o estoque.")
    except ValueError as e:
        print(e)


def admin_listar_clientes():
    clientes = listar_clientes()

    if not clientes:
        print("Nenhum cliente cadastrado.")
        return

    print(f"\n{'ID':<5}{'Nome':<28}{'Email':<34}{'Telefone':<16}{'Pedidos':>8}")
    print("-" * 91)
    for id_cliente, nome, email, telefone, total in clientes:
        print(
            f"{id_cliente:<5}{cortar(nome, 26):<28}{cortar(email, 32):<34}"
            f"{telefone or '-':<16}{total:>8}"
        )
    print()


def menu_admin(admin):
    while True:
        print(f"\n=== Treeworld | Administrador: {admin['usuario']} ===")
        print("1 - Ver jogos e estoque")
        print("2 - Adicionar estoque")
        print("3 - Corrigir estoque (valor exato)")
        print("4 - Cadastrar jogo novo")
        print("5 - Alterar preço")
        print("6 - Excluir jogo")
        print("7 - Cadastrar desenvolvedora")
        print("8 - Cadastrar categoria")
        print("9 - Pedidos (ver e alterar status)")
        print("10 - Listar clientes")
        print("0 - Sair da área do administrador")

        opcao = ler_inteiro(
            "Digite a opção desejada: ", minimo=0, maximo=10, max_digitos=2, permite_cancelar=False
        )

        acoes = {
            1: admin_ver_jogos,
            2: admin_adicionar_estoque,
            3: admin_corrigir_estoque,
            4: admin_cadastrar_jogo,
            5: admin_alterar_preco,
            6: admin_excluir_jogo,
            7: admin_cadastrar_desenvolvedora,
            8: admin_cadastrar_categoria,
            9: admin_pedidos,
            10: admin_listar_clientes,
        }

        if opcao == 0:
            print("Sessão do administrador encerrada.")
            break

        try:
            acoes[opcao]()
        except OperacaoCancelada:
            print("\nOperação cancelada.")
        except ConnectionError as e:
            print(e)
        except Exception as e:
            print(f"Erro inesperado: {e}")
