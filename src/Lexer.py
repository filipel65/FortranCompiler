import ply.lex as lex

# Palavras importantes (já definidas) no FORTRAN
keywords = {
    "program": "PROGRAM",
    "end": "END",
    "integer": "INTEGER",
    "real": "REAL",
    "logical": "LOGICAL",
    "if": "IF",
    "then": "THEN",
    "else": "ELSE",
    "do": "DO",
    "goto": "GOTO",
	"stop": "STOP",
	"pause": "PAUSE",
	"return": "RETURN",
	"assign": "ASSIGN",
	"continue": "CONTINUE",
	"print": "PRINT",
	"read": "READ",
}


tokens = [
    "ID",
    "NUMBER", "STRING",
    "PLUS", "MINUS", "TIMES", "DIVIDE",
    "EQUALS",
    "LPAREN", "RPAREN",
    "COMMA",
] + list(keywords.values())


t_ignore = ' \t'


t_PLUS    = r"\+"
t_MINUS   = r"-"
t_TIMES   = r"\*"
t_DIVIDE  = r"/"
t_EQUALS  = r"="
t_LPAREN  = r"\("
t_RPAREN  = r"\)"
t_COMMA   = r","


def t_NUMBER(t):
	r"\d+(\.\d+)?"
	t.value = float(t.value) if '.' in t.value else int(t.value)
	return t

def t_STRING(t):
    r"'([^']*)'"
    t.value = t.value[1:-1] # Para remover
    return t

def t_ID(t):
	r"[a-zA-Z][a-zA-Z0-9_]*"
	t.value = t.value.lower()
	t.type = keywords.get(t.value, "ID")
	return t

def t_newline(t):
	r"\n+"
	t.lexer.lineno += len(t.value)

def t_COMMENT(t):
	r"!.*"
	pass

def t_error(t):
	print(f"Caracter ilegal: {t.value[0]}")
	t.lexer.skip(1)




lexer = lex.lex()



data = """
program hello
print *, 'Ola, Mundo!'
end
"""

lexer.input(data)

for tok in lexer:
    print(tok)
