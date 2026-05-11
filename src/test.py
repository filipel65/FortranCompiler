from Lexer import lexer
from Parser import parser

data1 = """
program test
integer x 
x = 10
if (x .eq. 10) then
    print *, 'OK'
endif
end
"""


data2 = """
program test
!    Querias Tudo não  era!
logical l
l = .false.
end
"""


lexer.input(data2)

for tok in lexer:
    print(tok)


result = parser.parse(data2, lexer=lexer)

print("\n===== AST =====\n")
print(result)