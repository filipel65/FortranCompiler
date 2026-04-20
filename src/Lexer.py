import ply.lex as lex
import re

# Palavras importantes (já definidas) no FORTRAN ->
keywords = {
    "program": "PROGRAM",
	"print": "PRINT",
    "end": "END",
    "integer": "INTEGER",
	"read": "READ",
	"do": "DO",
	"continue": "CONTINUE",
    "logical": "LOGICAL",
    "real": "REAL",
    "if": "IF",
    "then": "THEN",
    "else": "ELSE",
	"endif": "ENDIF",
    "goto": "GOTO",
	"function": "FUNCTION",
	"return": "RETURN",
}

# Simbolos Particulares
tokens = [
    "ID", "NUMBER", "STRING",
    "PLUS", "MINUS", "TIMES", "DIVIDE",
    "ASSIGN",
	"EQUAL", "DIFFERENT", "LESS", "LE", "GREATER", "GE",
	"AND", "OR", "NOT", "TRUE", "FALSE",
    "LPAREN", "RPAREN", "COMMA",
] + list(keywords.values())

# Operações Matemáticas
t_PLUS		= r"\+"
t_MINUS		= r"-"
t_TIMES		= r"\*"
t_DIVIDE	= r"/"

# Atribuição de variáveis
t_ASSIGN	= r"="

# Operações de comparação
t_EQUAL		= r"\.EQ\."
t_DIFFERENT	= r"\.NE\."
t_LESS		= r"\.LT\."
t_LE		= r"\.LE\."
t_GREATER	= r"\.GT\."
t_GE		= r"\.GE\."

# Operações de lógica
t_AND	= r"\.AND\."
t_OR	= r"\.OR\."
t_NOT	= r"\.NOT\."
t_TRUE	= r"\.TRUE\."
t_FALSE	= r"\.FALSE\."

# "Linguagem currente"
t_LPAREN	= r"\("
t_RPAREN	= r"\)"
t_COMMA		= r","


t_ignore = ' \t'


def t_NUMBER(t):
	r"\d+(\.\d+)?"
	t.value = float(t.value) if '.' in t.value else int(t.value)
	return t

def t_STRING(t):
    r"(\"[^\"]*\"|\'[^\']*\')" # Ou aceita com aspas ou com pelicas
    t.value = t.value[1:-1]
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




lexer = lex.lex(reflags=re.IGNORECASE)

