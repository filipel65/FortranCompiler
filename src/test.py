from lexer import lexer
from parser import parser
from anasem import semantics
from tradutor import Translator
import os


TEST_DIR = "tests"


def run_test(code, filename):
    print("\n==========================")
    print(f"Running {filename}")
    print("==========================")

    # RESET LEXER
    lexer.lineno = 1

    # 1. PARSER
    ast = parser.parse(code, lexer=lexer)

    if not ast:
        print("Erro no parser")
        return

    print("\nAST:")
    print(ast)

    # 2. SEMÂNTICA
    try:
        st = semantics(ast)
    except Exception as e:
        print("\nERRO SEMÂNTICO:")
        print(e)
        return

    print("\nSemântica OK")

    # 3. TRADUÇÃO (EWVM)
    try:
        translator = Translator(ast, st)
        code_vm = translator.translate()
    except Exception as e:
        print("\nERRO NA TRADUÇÃO:")
        print(e)
        return

    print("\nEWVM CODE:")
    print(code_vm)


def main():
    for file in sorted(os.listdir(TEST_DIR)):
        if file.endswith(".f"):
            path = os.path.join(TEST_DIR, file)

            with open(path, "r") as f:
                code = f.read()

            run_test(code, file)


if __name__ == "__main__":
    main()