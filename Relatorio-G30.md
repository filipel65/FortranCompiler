# Compilador FORTRAN Simplificado com PLY



## 1. Introdução

Este projeto tem como objetivo o desenvolvimento de um compilador simplificado para linguagem FORTRAN

A linguagem suporta:
- Declarações de variáveis
- Atribuições
- Expressões aritméticas, lógicas e relacionais
- Estruturas de controlo (`if`, `do`)
- Entrada e saída (`read`, `print`)
- Funções


## 2. Arquitetura do Sistema

O sistema encontra-se dividido em alguns ficheiros:
- 'Lexer.py'    -> responsável pela análise léxica
- 'Parser.py'   -> responsável pela análise sintática



## 3. Análise Léxica


### 3.1 Tokens

Os tokens definidos incluem:
- Identificadores/variáveis: 'VAR'
- Tipos das variáveis: 'NUMBER', 'STRING', 'BOOLEAN'
- Operadores aritméticos: '+', '-', '*', '/'
- Operadores relacionais: '.eq.', '.ne.', '.lt.', '.le.', '.gt.', '.ge.'
- Operadores lógicos: '.and.', '.or.', '.not.'
- Símbolos: '(', ')', ','

Para além disso, há palavras da linguagem FORTRAN que sempre aparecem da mesma forma, às quais foi decidido chamar-lhes "keywords"

Foi decidido que o projeto fosse case-insensitive (não diferencia letras maiúsculas e minúsculas), o que afeta a linguagem no caso de nomear variáveis, mas como FORTRAN já é case-insensitive, não achamos problema em adotar este método.


### 3.2 Números

Os números suportam:
- Inteiros
- Reais
- Notação científica

O tipo é automaticamente convertido para int ou float conforme necessário.


### 3.3 Strings

As strings podem ser definidas com:
- Aspas     -> "texto"
- Pelicas   -> 'texto'

Qualquer que seja, são removidas durante o processamento.


### 3.4 Identificadores e Keywords

As variáveis são reconhecidos por uma expressão regular geral, sendo posteriormente verificado se correspondem a alguma "keyword".


### 3.5 Erros

Quando é encontrado algum erro, este é impresso, em conjunto com o seu número de linha. Depois, é ignorado para a análise continuar.



## 4. Análise Sintática


### 4.1 Estrutura da AST

A AST foi representada usando tuplos.

#### Programas
Os programas são representados por:
-> ("program", nome do programa, lista de instruções)

#### Funções
As funções são representadas por:
-> ("function", tipo de retorno, nome da função, argumentos, lista de instruções)

#### Instruções

Todas as instruções têm os dois primeiros campos dos seus tuplos em comum
-> Primeiro campo é sempre o tipo da instrução (explicação mais detalhada ao longo do relatório)
-> Uma "label" opcional que pode aparecer ou não no inicio da linha.

Inicialmente, a label foi integrada na definição de "instructions", o que originou conflitos devido à ambiguidade introduzida pelo uso de 'NUMBER' em múltiplos contextos (labels e expressões). Para resolver este problema, optou-se por associar uma "opt_label" a cada regra individual de instruction.

##### Declarações
As instruções de declaração são representadas por:
-> ("declare", label, tipo da variável, lista de variáveis)
Obs.: lista de variáveis, porque na mesma linha podem ser declaradas mais do que 1 variável.

Também temos as declarações de arrays, que são representadas por:
-> ("declare_array", label, tipo do array, nome do array, número de elementos do array)

##### Atribuições
As instruções de atribuição são representadas por:
-> ("assign", label, nome da variável, expressão)

##### Impressões
As instruções de impressão (print) são representadas por:
-> ("print", label, lista de expressões)
Obs.: lista de expressões, porque pode querer imprimir várias variáveis.

##### Leitura
As instruções de leitura são representadas por:
-> ("read", label, lista de variáveis)
Obs.: lista de variáveis, já que pode se querer ler mais do que uma.

##### Condicionais
As instruções de condição são representadas por:
-> ("if", label, expressão de condição, instruções caso obedeça à condição, instruções caso não obedeça à condição)
Obs.: instruções caso não obedeça (else) pode não existir, já que nem todos os 'ifs' têm 'else'.

##### Ciclos
As instruções de ciclo (DO) são representadas por:
-> ("do", label, label para o CONTINUE, nome da variável, expressão inicial, expressão final, corpo do ciclo)
Obs.: expressão inicial e final representam quando o ciclo começa e acaba. Label para o continue é para dizer quando o código do ciclo termina.

##### GOTO
As instruções GOTO são representadas por:
-> ("goto", label, label de escape)
A label de escape permite alterar o fluxo de execução do programa, transferindo controlo para uma instrução identificada com essa label.


#### Expressões

As expressões representam valores ou operações que podem ser avaliadas durante a execução do programa.
Estas podem ser escritas dentro de parênteses, para saber quais expressões devem ser "feitas" primeiro.
Também por esse motivo foi criada uma lista de prioridades, tal como a multiplicação e a divisão virem antes da soma e da subtração.

##### Aritméticas
Todas as expressões aritméticas são representadas por:
-> ("arithmetic", tipo da operação, expressão 1, expressão 2)

##### Relacionais
Todas as expressões relacionais (comparativas) são representadas por:
-> ("comparison", tipo da comparação, expressão 1, expressão 2)

##### Lógica
Há duas expressões ('AND' e 'OR') representadas por:
-> ("logic", tipo da ligação, expressão 1, expressão 2)

Já a outra, é a única não binária, sendo a negação da expressão, representada por:
-> ("logic", "negation", expressão)

##### Tipos de Expressões
Uma expressão na sua forma mais simplificada pode ser um número ou uma palavra.

De acordo com o que foi definido, podemos ter:
-> Número:      ("number", número em si)
-> Variável:    ("variable", variável em si)
-> String:      ("string", string em si)
-> Booleano:    ("boolean", booleano em si)

##### Chamada de funções
Serve para atribuir valores de funções a variáveis. A representação é:
-> ("call", nome da variável, argumentos da função)
Obs.: a variável é para onde o resultado da função vai (normalmente).



#### Ponto de Entrada

Inicialmente, decidimos por usar "program" como ponto inicial, mas depressa percebemos que não foi uma boa ideia.
Isto porque o parser só perceberia um programa/função do ficheiro/script que estivesse a ler. O que se quer dizer é que assim que chegasse ao primeiro 'END', o parser parava de analisar.
Logo, decidimos adotar uma estratégia de que programa ou função estariam um nível abaixo na hierarquia, por assim dizer.




