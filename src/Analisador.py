import ply.lex
import re


tokens = ( "PROGRAM", "PRINT", "END")

def t_PROGRAM(str):
	r"PROGRAM"
	return str

def t_PRINT(str):
	r"PRINT"
	return str

def t_END(str):
	r"END"
	return str


with open("program.f", "r", encoding="utf-8") as fd:
	linha1 = fd.readline()

	if re.match(r"\s*PROGRAM\s*[a-zA-Z]\S*", linha1):
		print("Programa tem título!")
		palavras1 = linha1.split(" ")
		for atual in palavras1:
			print(atual,"\n")



fd.close

