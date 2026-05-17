# Compilador FORTRAN Simplificado com PLY



## 1. Introdução

Este projeto tem como objetivo o desenvolvimento de um compilador simplificado para linguagem FORTRAN.

A linguagem suporta:
- Declarações de variáveis
- Atribuições
- Expressões aritméticas, lógicas e relacionais
- Estruturas de controlo (`if`, `do`)
- Entrada e saída (`read`, `print`)
- Funções

O compilador traduz código FORTRAN para código da EWVM disponibilizada pela equipa docente.


## 2. Arquitetura do Sistema

O sistema encontra-se dividido nos seguintes ficheiros:
- `Lexer.py`    -> responsável pela análise léxica
- `Parser.py`   -> responsável pela análise sintática
- `anasem.py`   -> responsável pela análise semântica
- `tradutor.py` -> responsável pela geração de código EWVM
- `compiler.py` -> orquestrador que liga todas as fases

O fluxo de compilação é:

```
ficheiro.f -> Lexer -> Parser -> Anasem -> Tradutor -> ficheiro.vm
              tokens   AST       AST + ST   código EWVM
```

Cada fase só começa quando a anterior termina com sucesso. Se houver erro, o processo é interrompido com uma mensagem clara em `stderr`.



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


### 3.5 Comentários

Os comentários em FORTRAN começam com `!` e estendem-se até ao fim da linha.
Foi decidido não analisá-los, já que iriam ser ignorados de qualquer das maneiras.


### 3.6 Erros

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

Inicialmente, a label só aparecia no tuplo da instrução quando existia, o que tornava os tuplos de tamanhos variáveis. Para facilitar a fase seguinte (análise semântica), uniformizou-se a estrutura: o segundo elemento do tuplo é **sempre** o label, sendo `None` quando não há label no código fonte. Isto evita ter de verificar o tamanho do tuplo a cada acesso.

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
-> ("read", label, lista de itens)
Obs.: lista de itens, já que se pode querer ler variáveis ou elementos de um array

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

Para não criar problemas entre devolver um valor de função e acessar um elemento de array (já que ambas podêm ter o mesmo formato no fortran), foram criadas algmas funções para diferenciar o 'expression' explicitamente nesses casos.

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



## 5. Análise Semântica


### 5.1 Objetivo

A análise semântica recebe a AST produzida pelo parser e tem dois objetivos:
- Validar o programa (deteção de erros que não são sintáticos, como uso de variáveis não declaradas ou tipos incompatíveis).
- Construir uma **tabela de símbolos** que regista cada variável com o seu tipo e endereço de memória, informação essencial para o tradutor.


### 5.2 Tabela de Símbolos

Implementada como uma classe `SymbolTable` com:
- `addresses`: dicionário `{nome: endereço}` que mapeia cada variável a uma posição de memória na EWVM
- `types`: dicionário `{nome: tipo}` que guarda o tipo de cada variável
- `arrays`: dicionário com metadados de arrays (endereço base, tamanho, tipo dos elementos)
- `next_address`: contador para atribuir endereços sequencialmente

O endereço começa em 0 e é incrementado a cada nova variável declarada. Para arrays, são reservadas tantas posições consecutivas quantos os elementos do array.

Os tipos válidos são `integer`, `real` e `logical`. Qualquer outro é rejeitado.


### 5.3 Validações Realizadas

A análise semântica é feita em **duas passagens** sobre a AST:

1. **Primeira passagem** — percorre as declarações e popula a tabela de símbolos. Deteta:
   - Tipos inválidos
   - Variáveis declaradas mais do que uma vez

2. **Segunda passagem** — percorre as restantes instruções e valida o uso das variáveis. Deteta:
   - Uso de variáveis não declaradas
   - Tipos incompatíveis em atribuições (ex: atribuir uma string a uma variável `integer`)
   - Condição de `IF` que não seja do tipo `logical`
   - Operandos não numéricos em operações aritméticas
   - Operandos não lógicos em operações `.AND.`, `.OR.` e `.NOT.`

Para fazer estas validações, foi implementada uma função auxiliar `infer_type` que infere o tipo de uma expressão a partir da AST. Esta função é reutilizada no tradutor.


### 5.4 Função MOD

A função built-in `MOD(a, b)` é tratada como um caso especial. O parser representa-a com a mesma estrutura usada para chamadas de função (`("call", "mod", [a, b])`). Na análise semântica:
- Valida-se que tem exatamente 2 argumentos
- Valida-se que ambos são numéricos
- O tipo de retorno é `integer`


### 5.5 Promoção Automática de Tipos

Em FORTRAN 77, atribuições entre `integer` e `real` são permitidas (com conversão automática). A análise semântica aceita esta promoção em ambas as direções, deixando para o tradutor a tarefa de emitir as instruções de conversão.



## 6. Geração de Código


### 6.1 EWVM

A máquina virtual alvo é a EWVM, uma máquina de pilha com instruções principais como:
- **Empilhar/desempilhar:** `PUSHI`, `PUSHF`, `PUSHS`, `PUSHG addr`, `STOREG addr`
- **Aritmética integer:** `ADD`, `SUB`, `MUL`, `DIV`, `MOD`
- **Aritmética float:** `FADD`, `FSUB`, `FMUL`, `FDIV`
- **Conversões:** `ITOF` (integer → float), `FTOI` (float → integer), `ATOI`, `ATOF`
- **Comparações:** `INF`, `INFEQ`, `SUP`, `SUPEQ`, `EQUAL`, mais versões `F...` para reais
- **Controlo:** `JUMP label`, `JZ label`
- **I/O:** `READ`, `WRITEI`, `WRITEF`, `WRITES`, `WRITELN`
- **Início/fim:** `START`, `STOP`


### 6.2 Estrutura do Tradutor

O tradutor está implementado na classe `Translator`, que recebe a AST e a tabela de símbolos. Tem três métodos principais:
- `translate()` — emite `START`, percorre o programa e emite `STOP` no fim
- `translate_instruction(instr)` — despacha conforme o tipo de instrução
- `translate_expression(expr)` — despacha conforme o tipo de expressão, deixando o valor no topo da pilha

O código gerado é acumulado numa lista e devolvido como uma única string no fim.


### 6.3 Tradução de Expressões

Cada tipo de expressão é traduzido emitindo as instruções EWVM correspondentes:
- **Números literais** → `PUSHI` (inteiros) ou `PUSHF` (reais)
- **Strings literais** → `PUSHS "texto"`
- **Booleanos** → `PUSHI 0` ou `PUSHI 1`
- **Variáveis** → `PUSHG addr`, com o endereço vindo da tabela de símbolos
- **Aritméticas** → operandos seguidos da operação (`ADD`, `SUB`, etc.)
- **Comparações** → operandos seguidos de `INF`, `SUP`, `EQUAL`, etc.

Para os operadores lógicos, e como a EWVM não tem instruções `AND` ou `OR` diretas, usaram-se truques aritméticos:
- `.and.` → `MUL` (1*1=1, qualquer*0=0)
- `.or.` → `ADD` (em contexto de `JZ`, qualquer valor diferente de 0 é considerado verdadeiro)
- `.not.` → `NOT`


### 6.4 Promoção de Tipos

Quando uma operação envolve operandos de tipos diferentes (`integer` e `real`), o tradutor promove o `integer` para `real` com `ITOF` antes da operação, e usa as versões `F...` das instruções. O mesmo se aplica em atribuições — se o tipo da expressão não bate com o da variável, é emitida uma conversão antes do `STOREG`.


### 6.5 Tradução de Instruções

- **`print`** — para cada expressão, traduz e emite a instrução de escrita certa (`WRITEI`, `WRITEF` ou `WRITES`). No fim emite `WRITELN`.
- **`assign`** — traduz a expressão, aplica conversão de tipo se necessário, emite `STOREG`.
- **`read`** — para cada variável, emite `READ`, depois `ATOI` ou `ATOF` consoante o tipo, depois `STOREG`.
- **`if`** — traduz a condição, salta com `JZ` para o `else` (ou para o fim, se não houver `else`). Usa labels únicos gerados internamente (`else_N`, `endif_N`).
- **`do`** — inicializa a variável, emite a comparação `var <= fim`, traduz o corpo, incrementa a variável e volta ao início. O label do `CONTINUE` em FORTRAN é mapeado para um label `L<numero>` na EWVM.
- **`goto`** — emite `JUMP L<destino>`.

Para evitar colisões entre labels do código FORTRAN e labels internos do tradutor, os primeiros são prefixados com `L` (ex: `10 CONTINUE` em FORTRAN gera `L10:` na EWVM).



## 7. Compilador

O ficheiro `compiler.py` é o orquestrador que liga todas as fases. Recebe um ficheiro `.f` como entrada e produz um ficheiro `.vm` como saída.

O fluxo é:
1. **Leitura** do ficheiro de entrada.
2. **Análise léxica + sintática** com `parser.parse()`, produzindo a AST.
3. **Análise semântica** com `semantics(ast)`, produzindo a tabela de símbolos.
4. **Geração de código** com `Translator(ast, symbol_table).translate()`.
5. **Escrita** do código gerado no ficheiro `.vm`.

Em qualquer fase, erros levam à terminação imediata com mensagem clara em `stderr` e código de saída 1. Os erros semânticos (que são `ValueError` levantados pela análise semântica) são apanhados e prefixados com `"Erro semantico:"` para dar contexto.

Por defeito, o ficheiro de saída tem o mesmo nome do input mas com extensão `.vm`. Pode ser sobreposto com a opção `-o`.



## 8. Testes

O compilador foi testado com os exemplos do enunciado:

| Exemplo | Estado |
|---|---|
| 1. Olá Mundo | OK |
| 2. Fatorial | OK |
| 3. Verificação de Número Primo | OK |
| 4. Soma de Lista de Inteiros | Análise semântica OK; gerador rejeita acesso a arrays (ver secção 9) |
| 5. Conversor de Bases | Não suportado — usa funções definidas pelo utilizador (ver secção 9) |

Os ficheiros `.f` de teste encontram-se em `src/tests/` e os respetivos `.vm` gerados (apenas dos exemplos que compilam) em `src/outputVM_tests/`. Cada `.vm` foi validado manualmente na EWVM com inputs típicos do enunciado.



## 9. Dificuldades e Limitações


### 9.1 Dificuldades Encontradas

- **Uniformização da AST.** A representação inicial dos labels nas instruções produzia tuplos de tamanhos variáveis (com ou sem label), o que complicava a análise semântica. A solução foi normalizar o label para a segunda posição do tuplo, sendo `None` quando ausente.

- **Conflitos no parser causados pelos labels.** Os labels são `NUMBER`, mas `NUMBER` também aparece em expressões. Para evitar ambiguidades, foi criada uma regra `opt_label` específica para cada regra de instrução.

- **Distinção entre acesso a array e chamada de função.** Em FORTRAN, `NUMS(I)` e `MOD(N, B)` têm sintaxe idêntica. A decisão foi deixar o parser produzir o mesmo nó (`call`) para ambos, e fazer a distinção na análise semântica consultando a tabela de símbolos.

- **Falta de instruções AND/OR na EWVM.** A solução foi simular com aritmética (`MUL` para AND, `ADD` para OR), aproveitando que a EWVM trata qualquer valor não-zero como verdadeiro em `JZ`.

- **Decisão de promoção de tipos.** Há vários sítios onde é preciso emitir `ITOF` ou `FTOI`: em operações aritméticas mistas, em comparações, e em atribuições. A lógica é semelhante em todos, mas tem detalhes diferentes.

- **Acesso a elementos de arrays na EWVM.** A EWVM requer instruções específicas (`STOREN`/`LOADN`, ou `STORE n`/`LOAD n` com operando) e um protocolo de empilhamento para aceder a posições de um array, distinto do utilizado para variáveis simples. Não foi possível implementar este protocolo corretamente a tempo da entrega. Para evitar gerar `.vm` que falham em runtime na EWVM, optou-se por o gerador rejeitar explicitamente o acesso a arrays com uma exceção clara.


### 9.2 Limitações Conhecidas

- **Funções definidas pelo utilizador.** O parser aceita declarações de funções, mas a análise semântica e o tradutor não as tratam. O Exemplo 5 do enunciado (Conversor de Bases) depende disto.
- **Geração de código para arrays.** A tabela de símbolos e a análise semântica suportam arrays completamente (declaração, validação de índices, distinção entre acesso a array e chamada de função). O parser também aceita declarações e acessos. No entanto, a geração de código para `NUMS(I)` (em leitura, escrita ou atribuição) não foi totalmente concluída devido ao protocolo específico da EWVM mencionado em 9.1. O gerador levanta `NotImplementedError` quando encontra um acesso a array, em vez de produzir um `.vm` incorreto. Por isso o Exemplo 4 (Soma de Array) não gera ficheiro `.vm` final.
- **Validação de labels do GOTO.** A análise semântica não verifica se o label de destino de um `GOTO` existe efetivamente no programa.
- **Optimização de código.** Não foi implementada nenhuma otimização — o código gerado segue diretamente a estrutura da AST.



## 10. Como Executar


### Requisitos
- Python 3
- Biblioteca PLY (`pip install ply`)


### Compilar um programa

```
python compiler.py exemplo.f
```

Isto produz `exemplo.vm` no mesmo diretório.

Para especificar um nome de saída diferente:

```
python compiler.py exemplo.f -o saida.vm
```


### Correr o programa

1. Aceder a https://ewvm.epl.di.uminho.pt
2. Copiar o conteúdo do `.vm` gerado
3. Colar no editor da EWVM
4. Se o programa usa `READ`, preencher o campo Input antes de executar
5. Carregar em **Run**



## 11. Conclusão

O projeto resultou num compilador funcional para um subconjunto representativo do FORTRAN 77, capaz de gerar código executável para a EWVM. As principais construções da linguagem (declarações, atribuições, expressões, controlo de fluxo, I/O) estão suportadas e foram validadas com exemplos do enunciado.

A divisão do trabalho em fases bem separadas (lexer, parser, semântica, tradutor) permitiu desenvolver e testar cada componente isoladamente antes de integrar. A uniformização da AST entre as fases revelou-se uma decisão importante, simplificando bastante o código que a consome.

Como trabalho futuro, seria interessante completar o suporte a funções definidas pelo utilizador e à atribuição a elementos de arrays, o que cobriria todos os exemplos do enunciado.
