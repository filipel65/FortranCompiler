from Lexer import lexer
from Parser import parser

data1 = """
program test
integer x 
x = 10
if (x .eq. 10) then
    print *, 'OK'
else
    read *, x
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


lexer.input(data1)
result = parser.parse(data1, lexer=lexer)

print("\n===== AST =====\n")
print(result)