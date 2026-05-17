# PL-G30

## Grupo
* João Miguel Cerqueira Lima Abreu A104265;
* Duarte Ribeiro Barbosa A104184;
* Filipe Lopes Fernandes A104185.

## Estrutura
- `src/lexer.py` — Análise léxica
- `src/parser.py` — Análise sintática
- `src/anasem.py` — Análise semântica
- `src/tradutor.py` — Gerador de código EWVM
- `src/compiler.py` — Orquestrador
- `src/tests/` — Programas de teste em Fortran 77
- `src/outputVM_tests/` — Código EWVM gerado pelos testes

## Como compilar um programa

```bash
cd src
python3 compiler.py tests/ex1.f -o outputVM_tests/ex1.vm
```

## Como correr o código gerado
Aceder a https://ewvm.epl.di.uminho.pt, colar o conteúdo do `.vm`, definir o
input se aplicável, e clicar em Run.

## Dependências
- Python 3
- PLY (`pip install ply`)
