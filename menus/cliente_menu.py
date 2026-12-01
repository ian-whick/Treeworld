from services.cliente_service import (
    atualizar_cliente,
    buscar_cliente,
    cadastrar_cliente,
    email_existe,
    excluir_cliente,
    login,
)
from services.jogo_service import buscar_jogos, listar_jogos, obter_jogo
from services.pedido_service import (
    cancelar_pedido,
    criar_pedido,
    detalhar_pedido,
    listar_pedidos,
)
from utils.entrada import (
    MAX_TENTATIVAS_LOGIN,
    OperacaoCancelada,
    TELEFONE_MAX,
    ler_email,
    ler_inteiro,
    ler_senha,
    ler_sim_nao,
    ler_telefone,
    ler_texto,
)
from utils.exibicao import cortar, moeda, mostrar_jogos


def tela_cadastro():
    print("\n--- Cadastro de cliente (digite 'cancelar' para voltar) ---")
    nome = ler_texto("Digite o nome do cliente: ", 120)
    email = ler_email("Digite o email do cliente: ")

    while email_existe(email):
        print("Já existe um cliente com esse email.")
        email = ler_email("Digite outro email: ")

    telefone = ler_telefone(f"Digite o telefone com DDD (até {TELEFONE_MAX} números): ")

    while True:
        senha = ler_senha("Digite a senha: ")
        confirmacao = ler_senha("Confirme a senha: ", validar_tamanho=False)

        if senha == confirmacao:
            break

        print("As senhas não conferem. Digite novamente ou digite 'cancelar' para voltar.")

    cadastrar_cliente(nome, email, telefone, senha)


def tela_login():
    print("\n--- Login do cliente (digite 'cancelar' para voltar) ---")

    for tentativa in range(MAX_TENTATIVAS_LOGIN):
        email = ler_texto("Digite o email do cliente: ", 120)
        senha = ler_senha("Digite a senha: ", validar_tamanho=False)

        cliente = login(email, senha)

        if cliente:
            print(f"Login realizado com sucesso! Bem-vindo(a), {cliente['nome']}.")
            menu_cliente(cliente)
            return

        restantes = MAX_TENTATIVAS_LOGIN - tentativa - 1

        if restantes:
            print(f"Email ou senha incorretos. Tentativas restantes: {restantes}.")
            print("Digite 'cancelar' em qualquer pergunta para voltar ao menu.")
        else:
            print("Email ou senha incorretos.")

    print("Número máximo de tentativas atingido. Voltando ao menu.")


def menu_listagem():
    print("\n1 - Ordenar por título")
    print("2 - Menor preço")
    print("3 - Maior preço")
    print("4 - Por desenvolvedora")
    opcao = ler_inteiro("Ordenação: ", minimo=1, maximo=4, max_digitos=1, permite_cancelar=False)
    ordens = {1: "titulo", 2: "menor_preco", 3: "maior_preco", 4: "desenvolvedora"}

    mostrar_jogos(listar_jogos(ordens[opcao]))


def menu_busca():
    termo = ler_texto("Buscar por título ou desenvolvedora: ", 100)
    mostrar_jogos(buscar_jogos(termo))


def menu_novo_pedido(cliente):
    carrinho = {}
    mostrar_jogos(listar_jogos())
    print("Digite 0 no ID do jogo para finalizar o pedido.")

    while True:
        id_jogo = ler_inteiro("ID do jogo (0 para finalizar): ", minimo=0)

        if id_jogo == 0:
            break

        jogo = obter_jogo(id_jogo)

        if jogo is None:
            print("Jogo não encontrado.")
            continue

        titulo, preco, estoque = jogo
        quantidade = ler_inteiro("Quantidade: ", minimo=1, max_digitos=4)
        total = carrinho.get(id_jogo, 0) + quantidade

        if total > estoque:
            print(f"Estoque insuficiente para '{titulo}' (disponível: {estoque}).")
            continue

        carrinho[id_jogo] = total
        print(f"Adicionado: {quantidade}x {titulo}.")

    if not carrinho:
        print("Pedido vazio, nada foi registrado.")
        return

    if not ler_sim_nao(f"Confirmar pedido com {len(carrinho)} jogo(s)? (s/n): "):
        print("Pedido não registrado.")
        return

    try:
        id_pedido = criar_pedido(cliente["id"], list(carrinho.items()))
        print(f"Pedido #{id_pedido} registrado com sucesso!")
    except ValueError as e:
        print(f"Pedido não realizado: {e}")


def menu_meus_pedidos(cliente):
    pedidos = listar_pedidos(cliente["id"])

    if not pedidos:
        print("Você ainda não fez nenhum pedido.")
        return

    print(f"\n{'Pedido':<8}{'Data':<18}{'Status':<12}{'Total':>14}")
    print("-" * 52)
    for id_pedido, data, status, total in pedidos:
        print(f"{id_pedido:<8}{data.strftime('%d/%m/%Y %H:%M'):<18}{status:<12}{moeda(total):>14}")

    id_pedido = ler_inteiro("\nNúmero de um pedido para ver os itens (0 para voltar): ", minimo=0)

    if id_pedido == 0:
        return

    itens = detalhar_pedido(cliente["id"], id_pedido)

    if not itens:
        print("Pedido não encontrado.")
        return

    print(f"\nItens do pedido #{id_pedido}")
    for titulo, quantidade, preco, subtotal in itens:
        print(f"  {quantidade}x {cortar(titulo, 40)} - {moeda(preco)} (subtotal {moeda(subtotal)})")


def menu_cancelar_pedido(cliente):
    id_pedido = ler_inteiro("Número do pedido a cancelar: ", minimo=1)

    if not ler_sim_nao(f"Cancelar o pedido #{id_pedido}? (s/n): "):
        print("Cancelamento abortado.")
        return

    try:
        cancelar_pedido(cliente["id"], id_pedido)
        print("Pedido cancelado e estoque devolvido.")
    except ValueError as e:
        print(e)


def menu_perfil(cliente):
    nome, email, telefone = buscar_cliente(cliente["id"])

    print(f"\nNome: {nome}\nEmail: {email}\nTelefone: {telefone or '-'}")
    print("\n1 - Alterar nome")
    print("2 - Alterar telefone")
    print("0 - Voltar")
    opcao = ler_inteiro("Opção: ", minimo=0, maximo=2, max_digitos=1, permite_cancelar=False)

    if opcao == 1:
        novo_nome = ler_texto("Novo nome: ", 120)

        if atualizar_cliente(cliente["id"], novo_nome, telefone):
            cliente["nome"] = novo_nome

    elif opcao == 2:
        novo_telefone = ler_telefone(f"Novo telefone com DDD (até {TELEFONE_MAX} números): ")
        atualizar_cliente(cliente["id"], nome, novo_telefone)


def menu_excluir_conta(cliente):
    print("Esta ação não pode ser desfeita.")

    if not ler_sim_nao("Deseja realmente excluir sua conta? (s/n): "):
        print("Exclusão cancelada.")
        return False

    senha = ler_senha("Confirme sua senha: ", validar_tamanho=False)
    email = buscar_cliente(cliente["id"])[1]

    if login(email, senha) is None:
        print("Senha incorreta. Conta mantida.")
        return False

    return excluir_cliente(cliente["id"])


def menu_cliente(cliente):
    while True:
        print(f"\n=== Treeworld | {cliente['nome']} ===")
        print("1 - Ver jogos")
        print("2 - Buscar jogo")
        print("3 - Fazer pedido")
        print("4 - Meus pedidos")
        print("5 - Cancelar pedido")
        print("6 - Meu perfil")
        print("7 - Excluir minha conta")
        print("0 - Sair da conta")

        opcao = ler_inteiro(
            "Digite a opção desejada: ", minimo=0, maximo=7, max_digitos=1, permite_cancelar=False
        )

        try:
            if opcao == 1:
                menu_listagem()
            elif opcao == 2:
                menu_busca()
            elif opcao == 3:
                menu_novo_pedido(cliente)
            elif opcao == 4:
                menu_meus_pedidos(cliente)
            elif opcao == 5:
                menu_cancelar_pedido(cliente)
            elif opcao == 6:
                menu_perfil(cliente)
            elif opcao == 7:
                if menu_excluir_conta(cliente):
                    break
            elif opcao == 0:
                print("Sessão encerrada.")
                break
        except OperacaoCancelada:
            print("\nOperação cancelada.")
        except ConnectionError as e:
            print(e)
        except Exception as e:
            print(f"Erro inesperado: {e}")
