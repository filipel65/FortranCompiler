import ply.lex as lex
import re

# Palavras importantes (já definidas) no FORTRAN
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
    "VAR", "NUMBER", "STRING",
	"COMMENT",
    "PLUS", "MINUS", "TIMES", "DIVIDE",
    "ASSIGN",
	"EQUALS", "DIFFERENT", "LESS", "LE", "GREATER", "GE",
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
t_EQUALS		= r"\.[eE][qQ]\."
t_DIFFERENT	= r"\.[nN][eE]\."
t_LESS		= r"\.[lL][tT]\."
t_LE		= r"\.[lL][eE]\."
t_GREATER	= r"\.[gG][tT]\."
t_GE		= r"\.[gG][eE]\."

# Operações de lógica
t_AND	= r"\.[Aa][Nn][Dd]\."
t_OR	= r"\.[Oo][Rr]\."
t_NOT	= r"\.[Nn][Oo][Tt]\."

def t_BOOLEAN(t):
	r"\.([Tt][Rr][Uu][Ee]|[Ff][Aa][Ll][Ss][Ee])\."
	t.value = True if (t.value.lower() == ".true.") else False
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

def t_VAR(t):
	r"[A-Za-z_][A-Za-z0-9_]*"
	val = t.value.lower()
	t.type = keywords.get(val, "VAR")
	t.value = val
	return t

# Comentários vão ser ignorados neste compilador
def t_COMMENT(t):
	r"![^\n]*"
	t.value = t.value[1:] # Tira o ! para deixar o comentátio em si
	t.value = t.value.strip() # Remove espaços/tabs antes e depois
	pass

def t_newline(t):
	r"\n+"
	t.lexer.lineno += len(t.value)

def t_error(t):
	print(f"Caracter ilegal: '{t.value[0]}' na linha {t.lineno}")
	t.lexer.skip(1)


lexer = lex.lex()
