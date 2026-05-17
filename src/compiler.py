# compiler.py
# Compilador de Fortran 77 para a EWVM.

import sys
import os
import argparse

from lexer import lexer
from parser import parser
from anasem import semantics
from tradutor import Translator


def compile_file(input_path, output_path=None):
    # 1. Ler o codigo fonte do ficheiro
    try:
        with open(input_path, "r", encoding="utf-8") as f:
            code = f.read()
    except FileNotFoundError:
        print(f"Erro: ficheiro '{input_path}' nao encontrado.", file=sys.stderr)
        sys.exit(1)

    # 2. Analise lexica + sintatica -> produz a AST
    ast = parser.parse(code, lexer=lexer)
    if ast is None:
        print("Erro: falha na analise sintatica.", file=sys.stderr)
        sys.exit(1)

    # 3. Analise semantica -> produz a tabela de simbolos
    try:
        symbol_table = semantics(ast)
    except ValueError as e:
        print(f"Erro semantico: {e}", file=sys.stderr)
        sys.exit(1)

    # 4. Geracao de codigo EWVM
    vm_code = Translator(ast, symbol_table).translate()

    # 5. Escrita do ficheiro .vm (mesmo nome do input com extensao .vm, se nao especificado)
    if output_path is None:
        base, _ = os.path.splitext(input_path)
        output_path = base + ".vm"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(vm_code)

    print(f"Compilado com sucesso: {output_path}")


def parse_args():
    arg_parser = argparse.ArgumentParser(description="Compilador de Fortran 77 para a EWVM.")
    arg_parser.add_argument("input_file", help="ficheiro de entrada (.f)")
    arg_parser.add_argument("-o", "--output", help="ficheiro de saida (.vm)", default=None)
    return arg_parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    compile_file(args.input_file, args.output)