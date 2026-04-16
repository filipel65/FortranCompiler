import ply.lex
import re


tokens = ( "PROGRAM", "PRINT", "END")

def t_PROGRAM(t):
	r"PROGRAM"
	return t

def t_PRINT(t):
	r"PRINT"
	return t

def t_END(t):
	r"END"
	return t


# Ignorar tabs e espaços
t_ignore = ' \t'


with open("program.f", "r", encoding="utf-8") as fd:
	linha1 = fd.readline()

	if re.match(r"\s*PROGRAM\s*[a-zA-Z]\S*", linha1):
		print("Programa tem título!")
		palavras1 = linha1.split(" ")
		palavras1[-1] = palavras1[-1][:-1]
		for atual in palavras1:
			print(atual)



fd.close

