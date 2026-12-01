from menus.admin_menu import tela_login_admin
from menus.cliente_menu import tela_cadastro, tela_login
from utils.entrada import OperacaoCancelada, ler_inteiro


def main():
    while True:
        print("\n=== Treeworld ===")
        print("1 - Cadastrar cliente")
        print("2 - Fazer login")
        print("3 - Área do administrador")
        print("4 - Sair do sistema")

        opcao = ler_inteiro(
            "Digite a opção desejada: ", minimo=1, maximo=4, max_digitos=1, permite_cancelar=False
        )

        try:
            if opcao == 1:
                tela_cadastro()
            elif opcao == 2:
                tela_login()
            elif opcao == 3:
                tela_login_admin()
            elif opcao == 4:
                print("Saindo do sistema...")
                break
        except OperacaoCancelada:
            print("\nOperação cancelada.")
        except ConnectionError as e:
            print(e)
        except Exception as e:
            print(f"Erro inesperado: {e}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nSistema encerrado.")
