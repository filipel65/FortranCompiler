import ply.yacc as yacc
from Lexer import tokens


# Definir um programa -> conjunto de instruções
def p_program(p):
    """
    program : PROGRAM ID instructions END
    """
    p[0] = ("program", p[2], p[3])

# Definir instruções -> tudo o que é possivel fazer (pode ser várias instuções ou só 1)
# Podemos ter várias instruções, mas acabamos com 1 instrução
def p_instructions(p):
    """
    instructions: instructions instruction
                | instruction
    """
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = [p[1]]

