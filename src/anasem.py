import sys

# tipos válidos em Fortran 77
VALID_TYPES = ['integer', 'real', 'logical']

# funções intrínsecas do Fortran 77 suportadas
# {nome: {'params': [...], 'return_type': str}}
INTRINSIC_FUNCTIONS = {
    'mod':   {'params': [{'name': 'a', 'type': 'integer'}, {'name': 'p', 'type': 'integer'}], 'return_type': 'integer'},
    'abs':   {'params': [{'name': 'a', 'type': 'real'}],    'return_type': 'real'},
    'iabs':  {'params': [{'name': 'a', 'type': 'integer'}], 'return_type': 'integer'},
    'sqrt':  {'params': [{'name': 'a', 'type': 'real'}],    'return_type': 'real'},
    'int':   {'params': [{'name': 'a', 'type': 'real'}],    'return_type': 'integer'},
    'real':  {'params': [{'name': 'a', 'type': 'integer'}], 'return_type': 'real'},
    'float': {'params': [{'name': 'a', 'type': 'integer'}], 'return_type': 'real'},
    'max':   {'params': [],                                  'return_type': 'real'},     # variádico
    'min':   {'params': [],                                  'return_type': 'real'},     # variádico
    'imax':  {'params': [],                                  'return_type': 'integer'},  # variádico
    'imin':  {'params': [],                                  'return_type': 'integer'},  # variádico
    'max0':  {'params': [],                                  'return_type': 'integer'},  # variádico
    'min0':  {'params': [],                                  'return_type': 'integer'},  # variádico
    'max1':  {'params': [],                                  'return_type': 'real'},     # variádico
    'min1':  {'params': [],                                  'return_type': 'real'},     # variádico
}


class SymbolTable:
    """
    Tabela de símbolos para um único âmbito (PROGRAM, FUNCTION ou SUBROUTINE).
    Regista variáveis simples, arrays e subprogramas definidos pelo utilizador,
    bem como as funções intrínsecas do Fortran 77.
    O espaço de memória é gerido por um apontador de base (GP/FP) com offsets.
    """

    def __init__(self, scope_name='PROGRAM', scope_type='program'):
        # nome e tipo do âmbito ('program', 'function', 'subroutine')
        self.scope_name = scope_name.upper()
        self.scope_type = scope_type  # 'program' | 'function' | 'subroutine'

        # variáveis simples: {nome: endereço (offset do GP/FP)}
        self.symbols = {}
        # tipos de variáveis simples: {nome: tipo}
        self.symbol_types = {}

        # metadados de arrays: {nome: {'base_address': offset, 'dimensions': [{'start': int, 'end': int, 'size': int}], 'element_type': str}}
        self.arrays = {}

        # subprogramas definidos pelo utilizador:
        # {nome: {'params': [{'name': str, 'type': str}], 'return_type': str | None, 'scope_type': str, 'label': str | None}}
        self.subprograms = {}

        # tipo de retorno desta função (None se for SUBROUTINE ou PROGRAM)
        self.return_type = None

        # contador para o próximo endereço de memória disponível neste âmbito
        self.next_address = 0

    # ------------------------------------------------------------------
    # Adição de símbolos
    # ------------------------------------------------------------------

    def add_symbol(self, name, type_info):
        """Adiciona uma variável simples à tabela de símbolos."""
        name_lower = name.lower()
        if self._is_declared(name_lower):
            raise ValueError(f"identificador '{name}' já declarado no âmbito '{self.scope_name}'.")

        type_lower = type_info.lower()
        if type_lower not in VALID_TYPES:
            raise ValueError(f"tipo desconhecido '{type_info}' para a variável '{name}'.")

        address = self.next_address
        self.symbols[name_lower] = address
        self.symbol_types[name_lower] = type_lower
        self.next_address += 1
        return address

    def add_array(self, name, dimensions, element_type_str):
        """
        Adiciona um array e reserva os endereços necessários.
        dimensions: lista de dicts {'start': int, 'end': int}
        Em Fortran 77, arrays unidimensionais com 'TIPO NOME(N)' têm start=1, end=N.
        """
        name_lower = name.lower()
        if self._is_declared(name_lower):
            raise ValueError(f"identificador '{name}' já declarado no âmbito '{self.scope_name}'.")

        element_type_lower = element_type_str.lower()
        if element_type_lower not in VALID_TYPES:
            raise ValueError(f"tipo de elemento desconhecido '{element_type_str}' para o array '{name}'.")

        total_size = 1
        dims_info = []
        for dim in dimensions:
            start = dim['start']
            end = dim['end']
            size = end - start + 1
            if size <= 0:
                raise ValueError(f"dimensão inválida para o array '{name}': end ({end}) < start ({start}).")
            total_size *= size
            dims_info.append({'start': start, 'end': end, 'size': size})

        base_addr = self.next_address
        self.arrays[name_lower] = {
            'base_address': base_addr,
            'dimensions': dims_info,
            'element_type': element_type_lower
        }
        self.next_address += total_size

    def add_subprogram(self, name, params, return_type, scope_type, label=None):
        """
        Regista a assinatura de uma FUNCTION ou SUBROUTINE definida pelo utilizador.
        return_type: tipo de retorno (str) para FUNCTION, None para SUBROUTINE.
        scope_type: 'function' | 'subroutine'
        """
        name_lower = name.lower()
        # subprogramas não conflituam com variáveis locais do âmbito pai —
        # mas não devem ser redefinidos
        if name_lower in self.subprograms:
            raise ValueError(f"subprograma '{name}' já definido.")

        if return_type is not None:
            return_type = return_type.lower()
            if return_type not in VALID_TYPES:
                raise ValueError(f"tipo de retorno desconhecido '{return_type}' para a função '{name}'.")

        self.subprograms[name_lower] = {
            'params': params,          # [{'name': str, 'type': str}]
            'return_type': return_type,
            'scope_type': scope_type,
            'label': label
        }

    # ------------------------------------------------------------------
    # Consultas
    # ------------------------------------------------------------------

    def _is_declared(self, name_lower):
        """Verifica se um nome já está declarado neste âmbito."""
        return (name_lower in self.symbols or
                name_lower in self.arrays or
                name_lower in self.subprograms)

    def lookup_identifier_type(self, name):
        """
        Devolve o tipo de um identificador (variável, array, subprograma ou intrínseca).
        Para arrays devolve 'array of <tipo>'.
        Para funções devolve o tipo de retorno.
        """
        name_lower = name.lower()
        if name_lower in self.symbol_types:
            return self.symbol_types[name_lower]
        if name_lower in self.arrays:
            return f"array of {self.arrays[name_lower]['element_type']}"
        if name_lower in self.subprograms:
            return self.subprograms[name_lower]['return_type']
        if name_lower in INTRINSIC_FUNCTIONS:
            return INTRINSIC_FUNCTIONS[name_lower]['return_type']
        raise ValueError(f"identificador '{name}' não declarado no âmbito '{self.scope_name}'.")

    def get_variable_address(self, name):
        """Devolve o endereço de memória de uma variável simples."""
        name_lower = name.lower()
        if name_lower in self.arrays:
            raise ValueError(f"'{name}' é um array; use get_array_info para aceder a elementos.")
        address = self.symbols.get(name_lower)
        if address is None:
            if name_lower in self.subprograms:
                raise ValueError(f"'{name}' é um subprograma, não uma variável.")
            raise ValueError(f"variável '{name}' não declarada no âmbito '{self.scope_name}'.")
        return address

    def get_array_info(self, name):
        """Devolve os metadados de um array."""
        name_lower = name.lower()
        if name_lower in self.symbols:
            raise ValueError(f"'{name}' é uma variável simples, não um array.")
        array_info = self.arrays.get(name_lower)
        if array_info is None:
            raise ValueError(f"array '{name}' não declarado no âmbito '{self.scope_name}'.")
        return array_info

    def get_subprogram_signature(self, name):
        """Devolve a assinatura de um subprograma definido pelo utilizador."""
        name_lower = name.lower()
        sig = self.subprograms.get(name_lower)
        if sig is None:
            raise ValueError(f"subprograma '{name}' não definido.")
        return sig

    def get_total_memory_slots(self):
        """Devolve o número total de endereços de memória alocados neste âmbito."""
        return self.next_address

    # ------------------------------------------------------------------
    # Inferência de tipos de expressões
    # ------------------------------------------------------------------

    def infer_expression_type(self, node):
        """
        Infere o tipo de uma expressão a partir do nó da AST.
        Segue as regras de promoção de tipos do Fortran 77:
          INTEGER op REAL  → REAL
          INTEGER op INTEGER → INTEGER
          REAL op REAL → REAL
          comparações / .AND. / .OR. / .NOT. → LOGICAL
        """
        if not isinstance(node, (list, tuple)) or not node:
            return None
        node_type = node[0]

        # literais
        if node_type == 'INTEGER_LITERAL':
            return 'integer'
        if node_type == 'REAL_LITERAL':
            return 'real'
        if node_type == 'LOGICAL_LITERAL':
            return 'logical'

        # unário negativo
        if node_type == 'UMINUS':
            return self.infer_expression_type(node[1])

        # identificador
        if node_type == 'ID':
            try:
                t = self.lookup_identifier_type(node[1])
                # se for array, o tipo do identificador sozinho não é válido
                # (só faz sentido com índice)
                if t and t.startswith('array of '):
                    return None
                return t
            except ValueError:
                return None

        # acesso a elemento de array: NOME(índice)
        if node_type == 'ARRAY_ACCESS':
            array_name_node = node[1]
            if not (isinstance(array_name_node, (list, tuple)) and array_name_node[0] == 'ID'):
                return None
            try:
                info = self.get_array_info(array_name_node[1])
                return info['element_type']
            except ValueError:
                return None

        # operações aritméticas
        if node_type in ['+', '-', '*', '/']:
            left_t = self.infer_expression_type(node[1])
            right_t = self.infer_expression_type(node[2])
            return _promote_numeric(left_t, right_t)

        # divisão inteira (ex.: DIV ou IDIV se o parser gerar este nó)
        if node_type in ['div', 'IDIV']:
            return 'integer'

        # exponenciação (**)
        if node_type == '**':
            left_t = self.infer_expression_type(node[1])
            right_t = self.infer_expression_type(node[2])
            return _promote_numeric(left_t, right_t)

        # operadores relacionais (.EQ. .NE. .LT. .GT. .LE. .GE.)
        if node_type in ['.eq.', '.ne.', '.lt.', '.gt.', '.le.', '.ge.',
                         '==', '/=', '<', '>', '<=', '>=']:
            return 'logical'

        # operadores lógicos (.AND. .OR. .NOT.)
        if node_type in ['.and.', '.or.', '.not.', 'and', 'or', 'not']:
            return 'logical'

        # chamada de função (FUNCTION_CALL ou INTRINSIC_CALL)
        if node_type in ['FUNCTION_CALL', 'INTRINSIC_CALL']:
            func_name = node[1]
            func_name_lower = func_name.lower()
            # primeiro tenta intrínsecas
            if func_name_lower in INTRINSIC_FUNCTIONS:
                return INTRINSIC_FUNCTIONS[func_name_lower]['return_type']
            # depois tenta subprogramas do utilizador
            try:
                sig = self.get_subprogram_signature(func_name_lower)
                return sig['return_type']
            except ValueError:
                print(f"WARNING: inferência de tipo falhou para a chamada '{func_name}'.", file=sys.stderr)
                return None

        return None


# ------------------------------------------------------------------
# Utilitários
# ------------------------------------------------------------------

def _promote_numeric(left_t, right_t):
    """Regra de promoção numérica do Fortran 77: INTEGER op REAL → REAL."""
    if left_t == 'real' or right_t == 'real':
        if left_t in ('real', 'integer') and right_t in ('real', 'integer'):
            return 'real'
    if left_t == 'integer' and right_t == 'integer':
        return 'integer'
    return None


def evaluate_constant_integer_expression(node):
    """
    Avalia expressões de índice de array que sejam constantes inteiras em tempo de compilação.
    Devolve o valor int ou None se não for avaliável estaticamente.
    """
    if not isinstance(node, (list, tuple)):
        return None
    if node[0] == 'INTEGER_LITERAL' and isinstance(node[1], int):
        return node[1]
    if node[0] == 'UMINUS' and \
       isinstance(node[1], (list, tuple)) and \
       node[1][0] == 'INTEGER_LITERAL' and isinstance(node[1][1], int):
        return -node[1][1]
    return None


# ------------------------------------------------------------------
# Processamento de declarações de tipo
# ------------------------------------------------------------------

def process_type_declaration(decl_node, symbol_table):
    """
    Processa um nó de declaração de tipo do Fortran 77.

    Formatos esperados da AST (a definir em anasin.py):

      Variável simples:
        ('TYPE_DECL', 'INTEGER', [('ID', 'N'), ('ID', 'I'), ('ID', 'FAT')])

      Array unidimensional (declaração implícita de dimensão na lista):
        ('TYPE_DECL', 'INTEGER', [('ARRAY_DECL', 'NUMS', [('INTEGER_LITERAL', 5)])])
        → start=1, end=5

      Array com limites explícitos:
        ('TYPE_DECL', 'INTEGER', [('ARRAY_DECL', 'NUMS', [('RANGE', start_node, end_node)])])
    """
    if not (isinstance(decl_node, (list, tuple)) and len(decl_node) == 3
            and decl_node[0] == 'TYPE_DECL'):
        raise ValueError(f"estrutura de TYPE_DECL inválida: {decl_node}")

    type_str = decl_node[1].lower()
    if type_str not in VALID_TYPES:
        raise ValueError(f"tipo desconhecido na declaração: '{decl_node[1]}'.")

    var_list = decl_node[2]
    if not isinstance(var_list, list):
        raise ValueError(f"lista de variáveis inválida em TYPE_DECL: {var_list}")

    for item in var_list:
        if not isinstance(item, (list, tuple)):
            raise ValueError(f"item de declaração inválido: {item}")

        if item[0] == 'ID':
            # variável simples
            symbol_table.add_symbol(item[1], type_str)

        elif item[0] == 'ARRAY_DECL':
            # array: ('ARRAY_DECL', nome, [dim_node, ...])
            arr_name = item[1]
            dim_nodes = item[2]
            if not isinstance(dim_nodes, list) or len(dim_nodes) == 0:
                raise ValueError(f"dimensões inválidas para o array '{arr_name}'.")

            dimensions = []
            for dim_node in dim_nodes:
                if isinstance(dim_node, (list, tuple)) and dim_node[0] == 'RANGE':
                    # ('RANGE', start_node, end_node)
                    start_val = evaluate_constant_integer_expression(dim_node[1])
                    end_val = evaluate_constant_integer_expression(dim_node[2])
                    if start_val is None or end_val is None:
                        raise ValueError(f"limites do array '{arr_name}' devem ser constantes inteiras.")
                    dimensions.append({'start': start_val, 'end': end_val})
                else:
                    # dimensão simples: NOME(N) → start=1, end=N
                    end_val = evaluate_constant_integer_expression(dim_node)
                    if end_val is None:
                        raise ValueError(f"dimensão do array '{arr_name}' deve ser uma constante inteira.")
                    dimensions.append({'start': 1, 'end': end_val})

            symbol_table.add_array(arr_name, dimensions, type_str)

        else:
            raise ValueError(f"formato de declaração não reconhecido: {item}")


# ------------------------------------------------------------------
# Ponto de entrada principal
# ------------------------------------------------------------------

def semantics(tree_root):
    """
    Constrói e devolve um dicionário de SymbolTables a partir da raiz da AST.

    Estrutura esperada da AST (definida em anasin.py):

      Programa principal:
        ('PROGRAM', nome, [declarações...], [instruções...])

      Funções/Subrotinas (na lista de unidades de compilação):
        ('FUNCTION',   tipo_retorno, nome, [params...], [declarações...], [instruções...])
        ('SUBROUTINE', nome,                [params...], [declarações...], [instruções...])

    Devolve:
      {
        'PROGRAM':         SymbolTable (âmbito global / programa principal),
        'FUNC_CONVRT':     SymbolTable (âmbito da função CONVRT),
        ...
      }
    """
    if not tree_root or not isinstance(tree_root, (list, tuple)):
        raise ValueError("AST inválida ou ausente.")

    # suporta dois formatos de raiz:
    #   1. nó único PROGRAM (sem subprogramas externos)
    #   2. lista de unidades de compilação [PROGRAM_node, FUNCTION_node, ...]
    if isinstance(tree_root[0], str):
        # nó único
        units = [tree_root]
    else:
        # lista de unidades
        units = tree_root

    symbol_tables = {}

    # primeira passagem: registar assinaturas de todos os subprogramas
    # para que chamadas entre unidades sejam resolvidas
    for unit in units:
        if not (isinstance(unit, (list, tuple)) and len(unit) >= 2):
            continue
        unit_kind = unit[0]
        if unit_kind == 'FUNCTION':
            # ('FUNCTION', tipo_retorno, nome, params, decls, stmts)
            ret_type = unit[1].lower()
            func_name = unit[2]
            params_nodes = unit[3] if len(unit) > 3 else []
            params = _extract_params(params_nodes)
            # regista na tabela do programa principal (se existir) ou numa tabela global
            _register_subprogram(symbol_tables, func_name, params, ret_type, 'function')

        elif unit_kind == 'SUBROUTINE':
            # ('SUBROUTINE', nome, params, decls, stmts)
            sub_name = unit[1]
            params_nodes = unit[2] if len(unit) > 2 else []
            params = _extract_params(params_nodes)
            _register_subprogram(symbol_tables, sub_name, params, None, 'subroutine')

    # segunda passagem: construir tabela de símbolos de cada unidade
    for unit in units:
        if not (isinstance(unit, (list, tuple)) and len(unit) >= 2):
            continue
        unit_kind = unit[0]

        if unit_kind == 'PROGRAM':
            # ('PROGRAM', nome, decls, stmts)
            prog_name = unit[1] if len(unit) > 1 else 'MAIN'
            st = SymbolTable(scope_name=prog_name, scope_type='program')
            decls = unit[2] if len(unit) > 2 else []
            _process_declarations(decls, st)
            # propaga subprogramas já registados para esta tabela
            for name, sig in symbol_tables.get('__global__', SymbolTable()).subprograms.items():
                st.subprograms[name] = sig
            symbol_tables['PROGRAM'] = st

        elif unit_kind == 'FUNCTION':
            ret_type = unit[1].lower()
            func_name = unit[2].upper()
            params_nodes = unit[3] if len(unit) > 3 else []
            decls = unit[4] if len(unit) > 4 else []
            st = SymbolTable(scope_name=func_name, scope_type='function')
            st.return_type = ret_type
            # parâmetros formais são declarados como variáveis locais
            _declare_params(params_nodes, st)
            _process_declarations(decls, st)
            symbol_tables[f'FUNC_{func_name}'] = st

        elif unit_kind == 'SUBROUTINE':
            sub_name = unit[1].upper()
            params_nodes = unit[2] if len(unit) > 2 else []
            decls = unit[3] if len(unit) > 3 else []
            st = SymbolTable(scope_name=sub_name, scope_type='subroutine')
            _declare_params(params_nodes, st)
            _process_declarations(decls, st)
            symbol_tables[f'SUB_{sub_name}'] = st

    if 'PROGRAM' not in symbol_tables:
        raise ValueError("AST não contém um nó PROGRAM válido.")

    return symbol_tables


# ------------------------------------------------------------------
# Auxiliares internos
# ------------------------------------------------------------------

def _extract_params(params_nodes):
    """
    Extrai a lista de parâmetros de um nó de parâmetros da AST.
    Formato esperado: [('PARAM', nome, tipo), ...]
    """
    params = []
    for p in params_nodes:
        if isinstance(p, (list, tuple)) and p[0] == 'PARAM' and len(p) == 3:
            params.append({'name': p[1].lower(), 'type': p[2].lower()})
    return params


def _declare_params(params_nodes, symbol_table):
    """Declara os parâmetros formais de uma função/subrotina como variáveis locais."""
    for p in params_nodes:
        if isinstance(p, (list, tuple)) and p[0] == 'PARAM' and len(p) == 3:
            symbol_table.add_symbol(p[1], p[2])


def _process_declarations(decls, symbol_table):
    """
    Processa a lista de nós de declaração de um âmbito e popula a tabela de símbolos.
    decls: lista de nós TYPE_DECL
    """
    if not decls:
        return
    for decl in decls:
        if isinstance(decl, (list, tuple)) and decl[0] == 'TYPE_DECL':
            process_type_declaration(decl, symbol_table)
        # outros tipos de declarações podem ser adicionados aqui no futuro


def _register_subprogram(symbol_tables, name, params, return_type, scope_type):
    """
    Regista a assinatura de um subprograma numa tabela global auxiliar
    para que seja acessível a outros âmbitos na primeira passagem.
    """
    if '__global__' not in symbol_tables:
        symbol_tables['__global__'] = SymbolTable(scope_name='__global__', scope_type='program')
    symbol_tables['__global__'].add_subprogram(name, params, return_type, scope_type)
