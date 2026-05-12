import ply.yacc as yacc
from Lexer import tokens


# Definir prioridades
precedence = (
    ("right", "NOT"),
    ("left", "OR"),
    ("left", "AND"),
    ("nonassoc", "EQUALS", "DIFFERENT", "LESS", "LE", "GREATER", "GE"),
    ("left", "PLUS", "MINUS"),
    ("left", "TIMES", "DIVIDE"),
)
# Definir um programa -> conjunto de instruções
def p_program(p):
    """
    program : PROGRAM VAR instructions END
    """
    p[0] = ("program", p[2], p[3])

#Definir uma função -> conjunto de instruções com valor de retorno
def p_function(p):
    """
    function : INTEGER FUNCTION VAR LPAREN args_values RPAREN instructions RETURN END
             | LOGICAL FUNCTION VAR LPAREN args_values RPAREN instructions RETURN END
             | REAL FUNCTION VAR LPAREN args_values RPAREN instructions RETURN END
    """
    p[0] = ("function", p[1], p[3], p[5], p[7]) # tipo de retorno, nome, argumentos, corpo da função

# Definir instruções -> tudo o que é possivel fazer
# Podemos ter várias instruções, mas acabamos com 1 instrução
def p_instructions(p):
    """
    instructions : instructions instruction
                 | instruction
    """
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = [p[1]]

# Cada instrução vai ser um def diferente #

# Declaração
def p_instruction_declaration(p):
    """
    instruction : opt_label INTEGER var_list
                | opt_label REAL var_list
                | opt_label LOGICAL var_list
    """
    if p[1] is None:
        p[0] = ("declare", p[2], p[3])
    else:
        p[0] = ("declare", p[1], p[2], p[3])

# Atribuição
def p_instruction_assignment(p):
    """
    instruction : opt_label VAR ASSIGN expression
    """
    if p[1] is None:
        p[0] = ("assign", p[2], p[4])
    else:
        p[0] = ("assign", p[1], p[2], p[4])


# Print
def p_instruction_print(p):
    """
    instruction : opt_label PRINT TIMES COMMA print_list
    """
    if p[1] is None:
        p[0] = ("print", p[5])
    else:
        p[0] = ("print", p[1], p[5])

# definir read
def p_instruction_read(p):
    """
    instruction : opt_label READ TIMES COMMA read_list
    """
    if p[1] is None:
        p[0] = ("read", p[5])
    else:
        p[0] = ("read", p[1], p[5])

# definir if
def p_instruction_conditional(p):
    """
    instruction : opt_label IF LPAREN expression RPAREN THEN instructions else_list ENDIF
    """
    if p[1] is None:
        p[0] = ("if", p[4], p[7], p[8])
    else:
        p[0] = ("if", p[1], p[4], p[7], p[8])

# definir do
def p_instruction_do(p):
    """
    instruction : opt_label DO NUMBER VAR ASSIGN expression COMMA expression instructions NUMBER CONTINUE
    """
    if p[1] is None:
        p[0] = ("do", p[3], p[4], p[6], p[8], p[9]) # do, label do DO, variavel, expr inicial, expr final, corpo DO
    else:
        p[0] = ("do", p[1], p[3], p[4], p[6], p[8], p[9]) # do, label anterior, label do DO, variavel, expr inicial, expr final, corpo DO


# Goto
def p_instruction_goto(p):
    """
    instruction : opt_label GOTO NUMBER
    """
    if p[1] is None:
        p[0] = ("goto", p[3])
    else:
        p[0] = ("goto", p[1], p[3])



# Expressão #
# Numérica
def p_expression_arithmetic(p):
    """
    expression : expression PLUS expression
               | expression MINUS expression
               | expression TIMES expression
               | expression DIVIDE expression
    """
    p[0] = ("arithmetic", p[2], p[1], p[3])

# Relacional
def p_expression_comparison(p):
    """
    expression : expression EQUALS expression
               | expression DIFFERENT expression
               | expression LESS expression
               | expression LE expression
               | expression GREATER expression
               | expression GE expression
    """
    p[0] = ("comparison", p[2], p[1], p[3])

# Lógica
def p_expression_logic(p):
    """
    expression : expression AND expression
               | expression OR expression
               | NOT expression
    """
    if len(p) == 4:
        p[0] = ("logic", p[2], p[1], p[3])
    else:
        p[0] = ("logic", "negation", p[2])

# Formas atómicas de uma expressão #
def p_expression_paren(p):
    """
    expression : LPAREN expression RPAREN
    """
    p[0] = p[2]

def p_expression_number(p):
    """
    expression : NUMBER
    """
    p[0] = ("number", p[1])

def p_expression_var(p):
    """
    expression : VAR
    """
    p[0] = ("variable", p[1])

def p_expression_string(p):
    """
    expression : STRING
    """
    p[0] = ("string", p[1])

def p_expression_boolean(p):
    """
    expression : BOOLEAN
    """
    p[0] = ("boolean", p[1])

# Atribuição de variáveis a funções
def p_expression_function_call(p):
    """
    expression : VAR LPAREN args_values RPAREN
    """
    p[0] = ("call", p[1], p[3]) # chamar a função, variavel da atribuição do resultado, argumentos

    
def p_empty(p):
    """
    empty :
    """
    p[0] = None

def p_error(p):
    print("Erro sintático", p)




# Definir Auxiliares #

def p_print_list(p):
    """
    print_list : print_list COMMA expression
               | expression
    """
    if len(p) == 4:
        p[0] = p[1] + [p[3]] # Adicionar expression à print_list
    else:
        p[0] = [p[1]] # Criar a lista inicial com expression

def p_var_list(p):
    """
    var_list : var_list COMMA VAR
             | VAR
    """
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[1]]

def p_read_list(p):
    """
    read_list : read_list COMMA VAR
              | VAR
    """
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = p[1]

def p_else_list(p):
    """
    else_list : ELSE instructions
              | empty
    """
    if len(p) == 3:
        p[0] = p[2]
    else:
        p[0] = None


def p_args_values(p):
    """
    args_values : args_values COMMA expression
               | expression
               | empty
    """
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    elif p[1] is None:
        p[0] = []
    else:
        p[0] = [p[1]]


# label é coisa opcional
def p_optional_label(p):
    """
    opt_label : NUMBER
              | empty
    """
    p[0] = p[1]


# Definir o coemço e o fim do script
def p_file(p):
    """
    file : file unit
         | unit
    """
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = [p[1]]

def p_unit(p):
    """
    unit : program
         | function
    """
    p[0] = p[1]

start = "file"
parser = yacc.yacc()