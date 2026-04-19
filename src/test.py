from Lexer import lexer

data = """
program test
integer x
x = 10
if (x .eq. 10) then
    print *, 'OK'
endif
end
"""

lexer.input(data)

for tok in lexer:
    print(tok)
