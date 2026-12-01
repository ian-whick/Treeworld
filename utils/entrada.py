import re
from decimal import Decimal

import pwinput

PALAVRA_CANCELAR = "cancelar"
MAX_TENTATIVAS_LOGIN = 3
TELEFONE_MIN = 10
TELEFONE_MAX = 13
PRECO_MAX = Decimal("99999999.99")

REGEX_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
REGEX_USUARIO = re.compile(r"^[A-Za-z0-9_.-]+$")
REGEX_NUMERO = re.compile(r"[0-9]+")
REGEX_PRECO = re.compile(r"[0-9]{1,8}([.,][0-9]{1,2})?")


class OperacaoCancelada(Exception):
    pass


def _ler(mensagem, permite_cancelar=True):
    valor = input(mensagem)

    if permite_cancelar and valor.strip().lower() == PALAVRA_CANCELAR:
        raise OperacaoCancelada()

    return valor


def ler_texto(mensagem, max_len, min_len=1):
    while True:
        valor = _ler(mensagem).strip()

        if not valor:
            print("Este campo é obrigatório. Digite algo para continuar.")
        elif len(valor) < min_len:
            print(f"Digite pelo menos {min_len} caracteres.")
        elif len(valor) > max_len:
            print(f"Máximo de {max_len} caracteres (você digitou {len(valor)}).")
        else:
            return valor


def ler_email(mensagem):
    while True:
        email = ler_texto(mensagem, 120).lower()

        if REGEX_EMAIL.match(email):
            return email

        print("Digite um email válido (exemplo: nome@dominio.com).")


def ler_usuario(mensagem):
    while True:
        usuario = ler_texto(mensagem, 50, min_len=3).lower()

        if REGEX_USUARIO.match(usuario):
            return usuario

        print("Use apenas letras, números, ponto, hífen ou sublinhado (sem espaços).")


def ler_telefone(mensagem):
    while True:
        bruto = _ler(mensagem)
        digitos = re.sub(r"[\s()\-+.]", "", bruto)

        if not digitos:
            print("O telefone é obrigatório. Digite algo para continuar.")
        elif not REGEX_NUMERO.fullmatch(digitos):
            print("Digite apenas números (parênteses, espaço e hífen são aceitos).")
        elif len(digitos) > TELEFONE_MAX:
            print(f"O telefone pode ter no máximo {TELEFONE_MAX} números (você digitou {len(digitos)}).")
        elif len(digitos) < TELEFONE_MIN:
            print(f"O telefone deve ter pelo menos {TELEFONE_MIN} números, com DDD.")
        else:
            return digitos


def ler_inteiro(mensagem, minimo=None, maximo=None, max_digitos=9, permite_cancelar=True):
    while True:
        texto = _ler(mensagem, permite_cancelar).strip()

        if not texto:
            print("Digite um número. Não é possível deixar em branco.")
        elif not REGEX_NUMERO.fullmatch(texto):
            print("Digite apenas números inteiros, sem letras, espaços ou símbolos.")
        elif len(texto) > max_digitos:
            print(f"Máximo de {max_digitos} dígito(s).")
        else:
            numero = int(texto)

            if (minimo is not None and numero < minimo) or (maximo is not None and numero > maximo):
                if minimo is not None and maximo is not None:
                    print(f"Digite um número entre {minimo} e {maximo}.")
                elif minimo is not None:
                    print(f"O número deve ser no mínimo {minimo}.")
                else:
                    print(f"O número deve ser no máximo {maximo}.")
            else:
                return numero


def ler_preco(mensagem):
    while True:
        texto = _ler(mensagem).strip()

        if not texto:
            print("O preço é obrigatório. Digite algo para continuar.")
        elif not REGEX_PRECO.fullmatch(texto):
            print("Use o formato 79,90 (apenas números e até 2 casas decimais).")
        else:
            preco = Decimal(texto.replace(",", "."))

            if preco <= 0:
                print("O preço deve ser maior que zero.")
            elif preco > PRECO_MAX:
                print("Preço acima do limite permitido.")
            else:
                return preco


def ler_sim_nao(mensagem):
    while True:
        resposta = _ler(mensagem).strip().lower()

        if resposta in ("s", "sim"):
            return True
        if resposta in ("n", "nao", "não"):
            return False

        print("Digite 's' para sim ou 'n' para não.")


def ler_senha(mensagem, validar_tamanho=True, min_len=4, max_bytes=72, permite_cancelar=True):
    while True:
        senha = pwinput.pwinput(mensagem, mask="*")

        if permite_cancelar and senha.strip().lower() == PALAVRA_CANCELAR:
            raise OperacaoCancelada()

        if not senha.strip():
            print("A senha é obrigatória.")
        elif len(senha.encode("utf-8")) > max_bytes:
            print(f"A senha pode ter no máximo {max_bytes} caracteres.")
        elif validar_tamanho and len(senha) < min_len:
            print(f"A senha deve ter pelo menos {min_len} caracteres.")
        else:
            return senha
