from lexer import lexer
from parser import parser
from anasem import semantics
from tradutor import Translator
import os


TEST_DIR = "tests"
OUTPUT_DIR = "outputVM_tests"


def run_test(code, filename):
    print("\n==========================")
    print(f"Running {filename}")
    print("==========================")

    lexer.lineno = 1

    ast = parser.parse(code, lexer=lexer)

    if not ast:
        print("Erro no parser")
        return

    print("\nAST:")
    print(ast)

    try:
        st = semantics(ast)
    except Exception as e:
        print("\nERRO SEMÂNTICO:")
        print(e)
        return

    print("\nSemântica OK")

    try:
        translator = Translator(ast, st)
        code_vm = translator.translate()
    except Exception as e:
        print("\nERRO NA TRADUÇÃO:")
        print(e)
        return

    print("\nEWVM CODE:")
    print(code_vm)

    output_filename = filename.replace(".f", ".vm")
    output_path = os.path.join(OUTPUT_DIR, output_filename)

    with open(output_path, "w") as f:
        f.write(code_vm.strip() + "\n")


def main():
    # Criar pasta output se não existir
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for file in sorted(os.listdir(TEST_DIR)):
        if file.endswith(".f"):
            path = os.path.join(TEST_DIR, file)

            with open(path, "r") as f:
                code = f.read()

            run_test(code, file)


if __name__ == "__main__":
    main()