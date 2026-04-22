from Lexer import lexer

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
if (l .Eq. .false.) then
    print *, "Falso"
else
    print *, "Verdadeiro"
endif
end
"""



lexer.input(data2)

for tok in lexer:
    print(tok)
