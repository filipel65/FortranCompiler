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

data3 = """
      PROGRAM CONVERSOR 
      INTEGER NUM, BASE, RESULT, CONVRT 
       
      PRINT *, 'INTRODUZA UM NUMERO DECIMAL INTEIRO:' 
      READ *, NUM 
       
      DO 10 BASE = 2, 9 
         RESULT = CONVRT(NUM, BASE) 
         PRINT *, 'BASE ', BASE, ': ', RESULT 
   10 CONTINUE 
 
      END 
 
      INTEGER FUNCTION CONVRT(N, B) 
      INTEGER N, B, QUOT, REM, POT, VAL 
      VAL = 0 
      POT = 1 
      QUOT = N 
   20 IF (QUOT .GT. 0) THEN 
         REM = MOD(QUOT, B) 
         VAL = VAL + (REM * POT) 
         QUOT = QUOT / B 
         POT = POT * 10
         GOTO 20 
      ENDIF 
      CONVRT = VAL 
      RETURN 
      END
"""


lexer.input(data3)
result = parser.parse(data3, lexer=lexer)

print("\n===== AST =====\n")
print(result)