# anasem.py
# Analise semantica do compilador de Fortran 77.

class SymbolTable:
    VALID_TYPES = ("integer", "real", "logical")

    def __init__(self):
        self.addresses = {}     # {nome: endereco}
        self.types = {}         # {nome: tipo}
        self.arrays = {}        # {nome: {'base_address': int, 'size': int, 'type': str}}
        self.next_address = 0   # proximo endereco livre

    def add_variable(self, name, var_type):
        if var_type not in self.VALID_TYPES:
            raise ValueError(f"tipo desconhecido '{var_type}' na declaracao de '{name}'.")
        if name in self.addresses:
            raise ValueError(f"variavel '{name}' ja foi declarada.")

        self.addresses[name] = self.next_address
        self.types[name] = var_type
        self.next_address += 1

    def add_array(self, name, var_type, size):
        if var_type not in self.VALID_TYPES:
            raise ValueError(f"tipo desconhecido '{var_type}' na declaracao de array '{name}'.")
        if name in self.addresses or name in self.arrays:
            raise ValueError(f"array '{name}' ja foi declarado.")
        base = self.next_address
        self.arrays[name] = {'base_address': base, 'size': size, 'type': var_type}
        self.next_address += size
        return base

    def get_array_info(self, name):
        return self.arrays[name]

    def get_address(self, name):
        return self.addresses[name]

    def get_type(self, name):
        return self.types[name]


def is_numeric(t):
    """True se o tipo for integer ou real."""
    return t in ("integer", "real")


def types_compatible(target, source):
    """True se uma expressao do tipo 'source' pode ser atribuida a uma variavel do tipo 'target'."""
    if target == source:
        return True
    # Fortran 77 permite conversao automatica entre integer e real
    if is_numeric(target) and is_numeric(source):
        return True
    return False


def infer_type(expr, symbol_table):
    """Infere o tipo de uma expressao. Devolve None se nao for possivel inferir."""
    if not isinstance(expr, tuple):
        return None

    kind = expr[0]

    if kind == "number":
        # o lexer ja produz int ou float
        return "real" if isinstance(expr[1], float) else "integer"

    if kind == "string":
        return "string"

    if kind == "boolean":
        return "logical"

    if kind == "variable":
        return symbol_table.types.get(expr[1])

    if kind == "arithmetic":
        # ('arithmetic', op, e1, e2) - promocao para real se algum operando for real
        left = infer_type(expr[2], symbol_table)
        right = infer_type(expr[3], symbol_table)
        if left == "real" or right == "real":
            return "real"
        return "integer"

    if kind == "comparison":
        return "logical"

    if kind == "logic":
        return "logical"

    if kind == "call":
        name = expr[1]
        if name == "mod":
            return "integer"
        if name in symbol_table.arrays:
            return symbol_table.arrays[name]['type']
        return None
    
    if kind == "array_access":
        name = expr[1]
        return symbol_table.arrays.get(name, {}).get("type")

    return None


def check_expression(expr, symbol_table):
    """Valida que todas as variaveis usadas na expressao estao declaradas
    e que os tipos dos operandos sao compativeis com cada operador."""
    if not isinstance(expr, tuple):
        return

    kind = expr[0]

    if kind == "variable":
        name = expr[1]
        if name not in symbol_table.addresses:
            raise ValueError(f"variavel '{name}' usada mas nao declarada.")
        return

    if kind == "arithmetic":
        # ('arithmetic', op, e1, e2) - ambos os operandos tem de ser numericos
        check_expression(expr[2], symbol_table)
        check_expression(expr[3], symbol_table)
        left_t = infer_type(expr[2], symbol_table)
        right_t = infer_type(expr[3], symbol_table)
        if left_t is not None and not is_numeric(left_t):
            raise ValueError(f"operando esquerdo de '{expr[1]}' tem de ser numerico, e do tipo {left_t}.")
        if right_t is not None and not is_numeric(right_t):
            raise ValueError(f"operando direito de '{expr[1]}' tem de ser numerico, e do tipo {right_t}.")
        return

    if kind == "logic":
        # ('logic', op, e1, e2) ou ('logic', 'negation', e) - operandos tem de ser logical
        if expr[1] == "negation":
            check_expression(expr[2], symbol_table)
            t = infer_type(expr[2], symbol_table)
            if t is not None and t != "logical":
                raise ValueError(f"operando de .NOT. tem de ser logical, e do tipo {t}.")
        else:
            check_expression(expr[2], symbol_table)
            check_expression(expr[3], symbol_table)
            left_t = infer_type(expr[2], symbol_table)
            right_t = infer_type(expr[3], symbol_table)
            if left_t is not None and left_t != "logical":
                raise ValueError(f"operando esquerdo de '{expr[1].upper()}' tem de ser logical, e do tipo {left_t}.")
            if right_t is not None and right_t != "logical":
                raise ValueError(f"operando direito de '{expr[1].upper()}' tem de ser logical, e do tipo {right_t}.")
        return

    if kind == "call":
        # ('call', nome, args)
        name = expr[1]
        args = expr[2]
        for arg in args:
            check_expression(arg, symbol_table)
        if name == "mod":
            if len(args) != 2:
                raise ValueError(f"funcao 'mod' requer exactamente 2 argumentos, recebeu {len(args)}.")
            for i, arg in enumerate(args):
                t = infer_type(arg, symbol_table)
                if t is not None and not is_numeric(t):
                    raise ValueError(f"argumento {i+1} de 'mod' tem de ser numerico, e do tipo {t}.")
        elif name in symbol_table.arrays:
            if len(args) != 1:
                raise ValueError(f"acesso ao array '{name}' requer exactamente 1 indice, recebeu {len(args)}.")
            idx_t = infer_type(args[0], symbol_table)
            if idx_t is not None and idx_t != "integer":
                raise ValueError(f"indice de array '{name}' tem de ser integer, e do tipo {idx_t}.")
        else:
            raise ValueError(f"funcao/array '{name}' nao declarado.")
        return
    
    if kind == "array_access":
        name = expr[1]
        index = expr[2]
        # Array deve ser declarado
        if name not in symbol_table.arrays:
            raise ValueError(f"array '{name}' nao declarado.")

        check_expression(index, symbol_table)

        t = infer_type(index, symbol_table)
        if t is not None and t != "integer":
            raise ValueError(f"indice de array '{name}' tem de ser integer.")
        return

    # comparison e outros: recursar nos filhos sem validar tipos especificos
    for child in expr[1:]:
        if isinstance(child, tuple):
            check_expression(child, symbol_table)
        elif isinstance(child, list):
            for item in child:
                check_expression(item, symbol_table)


def check_instruction(instr, symbol_table):
    """Valida o uso de variaveis numa instrucao (e nos seus sub-nos)."""
    kind = instr[0]

    if kind in ("declare", "declare_array"):
        return  # ja processado na primeira passagem

    if kind == "assign":
        # ('assign', label, var, expr)
        var = instr[2]
        if var not in symbol_table.addresses:
            raise ValueError(f"variavel '{var}' usada mas nao declarada.")
        check_expression(instr[3], symbol_table)
        # Compatibilidade de tipos
        var_t = symbol_table.get_type(var)
        expr_t = infer_type(instr[3], symbol_table)
        if expr_t is not None and not types_compatible(var_t, expr_t):
            raise ValueError(f"tipos incompativeis em atribuicao a '{var}': variavel e {var_t}, expressao e {expr_t}.")

    elif kind == "print":
        # ('print', label, [exprs])
        for expr in instr[2]:
            check_expression(expr, symbol_table)

    elif kind == "read":
        # ('read', label, [items])
        for item in instr[2]:
            if item[0] == "variable":
                name = item[1]
                if name not in symbol_table.addresses:
                    raise ValueError(f"variavel '{name}' usada mas nao declarada.")
            
            elif item[0] == "array_access":
                name = item[1]
                index = item[2]
                # Verificar se o array foi declarado
                if name not in symbol_table.arrays:
                    raise ValueError(f"array '{name}' nao declarado.")
                # Indice tem de ser inteiro
                t = infer_type(index, symbol_table)
                if t is not None and t != "integer":
                    raise ValueError(f"indice de array '{name}' tem de ser integer.")

    elif kind == "if":
        # ('if', label, cond, then_instrs, else_instrs)
        check_expression(instr[2], symbol_table)
        cond_t = infer_type(instr[2], symbol_table)
        if cond_t is not None and cond_t != "logical":
            raise ValueError(f"condicao de IF tem de ser logical, e do tipo {cond_t}.")
        for sub in instr[3]:
            check_instruction(sub, symbol_table)
        if instr[4] is not None:
            for sub in instr[4]:
                check_instruction(sub, symbol_table)

    elif kind == "do":
        # ('do', label, label_do, var, ini, fim, corpo)
        var = instr[3]
        if var not in symbol_table.addresses:
            raise ValueError(f"variavel '{var}' usada mas nao declarada.")
        check_expression(instr[4], symbol_table)
        check_expression(instr[5], symbol_table)
        for sub in instr[6]:
            check_instruction(sub, symbol_table)

    # 'goto' nao usa variaveis (so labels) - ignorado nesta fase


def semantics(ast):
    symbol_table = SymbolTable()

    # 1a passagem: registar declaracoes na tabela
    for unit in ast:
        if unit[0] == "program":
            instructions = unit[2]
            for instr in instructions:
                if instr[0] == "declare":
                    # ('declare', label, tipo, [nomes])
                    var_type = instr[2]
                    names = instr[3]
                    for name in names:
                        symbol_table.add_variable(name, var_type)
                elif instr[0] == "declare_array":
                    # ('declare_array', label, tipo, nome, tamanho)
                    symbol_table.add_array(instr[3], instr[2], instr[4])

    # 2a passagem: validar uso de variaveis
    for unit in ast:
        if unit[0] == "program":
            instructions = unit[2]
            for instr in instructions:
                check_instruction(instr, symbol_table)

    return symbol_table