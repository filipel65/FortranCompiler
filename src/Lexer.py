import ply.lex as lex
import re

# Palavras importantes (já definidas) no FORTRAN ->
keywords = {
    "program": "PROGRAM",
    "end": "END",
	"print": "PRINT",
	"read": "READ",
	"do": "DO",
	"continue": "CONTINUE",
	"goto": "GOTO",
	"integer": "INTEGER",
    "logical": "LOGICAL",
    "real": "REAL",
    "if": "IF",
    "then": "THEN",
    "else": "ELSE",
	"endif": "ENDIF",
	"function": "FUNCTION",
	"return": "RETURN",
}

# Simbolos Particulares
tokens = [
    "ID", "NUMBER", "STRING",
	"COMMENT",
    "PLUS", "MINUS", "TIMES", "DIVIDE",
    "ASSIGN",
	"EQUAL", "DIFFERENT", "LESS", "LE", "GREATER", "GE",
	"AND", "OR", "NOT", "BOOLEAN",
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
t_EQUAL		= r"\.(EQ|eq)\."
t_DIFFERENT	= r"\.(NE|ne)\."
t_LESS		= r"\.(LT|lt)\."
t_LE		= r"\.(LE|le)\."
t_GREATER	= r"\.(GT|gt)\."
t_GE		= r"\.(GE|ge)\."

# Operações de lógica
t_AND	= r"\.(AND|and)\."
t_OR	= r"\.(OR|or)\."
t_NOT	= r"\.(NOT|not)\."

def t_BOOLEAN(t):
	r"\.((TRUE|FALSE)|(true|false))\."
	t.value = True if (t.value == ".TRUE." or t.value == ".true.") else False
	return t

# "Linguagem currente"
t_LPAREN	= r"\("
t_RPAREN	= r"\)"
t_COMMA		= r","


t_ignore = ' \t'


def t_NUMBER(t):
    r"\d+(\.\d+)?([eE][+-]?\d+)?" # Qualquer número ou em notação científica
    if '.' in t.value or 'e' in t.value.lower():
        t.value = float(t.value)
    else:
        t.value = int(t.value)
    return t


def t_STRING(t):
    r"(\"[^\"]*\"|\'[^\']*\')" # Ou aceita com aspas ou com pelicas, mas não as 2 ao mesmo tempo
    t.value = t.value[1:-1] # Retirar as aspas/pelicas
    return t

def t_ID(t):
	r"[A-Za-z_][A-Za-z0-9_]*"
	val = t.value.lower()
	t.type = keywords.get(val, "ID")
	t.value = val
	return t

def t_COMMENT(t):
	r"![^\n]*"
	t.value = t.value[1:] # Tira o ! para deixar o comentátio em si
	t.value = t.value.strip() # Remove espaços/tabs antes e depois
	pass

def t_newline(t):
	r"\n+"
	t.lexer.lineno += len(t.value)

def t_error(t):
	print(f"Caracter ilegal: {t.value[0]}")
	t.lexer.skip(1)


lexer = lex.lex()

