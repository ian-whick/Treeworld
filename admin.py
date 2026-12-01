from services.admin_service import cadastrar_admin
from utils.entrada import OperacaoCancelada, ler_senha, ler_usuario


def main():
    print("=== Criar administrador do Treeworld ===")
    print("Digite 'cancelar' em qualquer pergunta para sair sem criar.\n")

    usuario = ler_usuario("Usuário (3 a 50 caracteres, sem espaços): ")

    while True:
        senha = ler_senha("Senha (mínimo 8 caracteres): ", min_len=8)
        confirmacao = ler_senha("Confirme a senha: ", validar_tamanho=False)

        if senha == confirmacao:
            break

        print("As senhas não conferem. Digite novamente ou digite 'cancelar' para sair.")

    if cadastrar_admin(usuario, senha):
        print(f"Administrador '{usuario}' criado com sucesso!")


if __name__ == "__main__":
    try:
        main()
    except OperacaoCancelada:
        print("\nOperação cancelada. Nenhum administrador foi criado.")
    except (KeyboardInterrupt, EOFError):
        print("\nEncerrado.")
