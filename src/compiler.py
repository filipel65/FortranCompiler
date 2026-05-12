# Compilador de Fortran 77 para a EWVM.

import sys
import argparse

from Lexer import lexer
from Parser import parser


def compile_file(input_path):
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

    # 3. Mostrar a AST 
    print(ast)


def parse_args():
    arg_parser = argparse.ArgumentParser(description="Compilador de Fortran 77 para a EWVM.")
    arg_parser.add_argument("input_file", help="ficheiro de entrada (.f)")
    return arg_parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    compile_file(args.input_file)