# tradutor.py
# Gerador de codigo da EWVM a partir da AST e tabela de simbolos.

from anasem import infer_type


class Translator:
    def __init__(self, ast, symbol_table):
        self.ast = ast
        self.st = symbol_table
        self.code = []         # linhas de codigo EWVM acumuladas
        self.label_count = 0   # contador para gerar labels unicos

    def new_label(self, prefix):
        """Gera um label unico para uso em controlo de fluxo."""
        self.label_count += 1
        return f"{prefix}_{self.label_count}"

    def translate(self):
        self.code.append("START")

        # Percorrer todas as unidades (program/function) da AST.
        # Por agora, so processamos os programas principais.
        for unit in self.ast:
            if unit[0] == "program":
                # ('program', nome, instructions)
                instructions = unit[2]
                for instr in instructions:
                    self.translate_instruction(instr)

        self.code.append("STOP")
        return "\n".join(self.code) + "\n"

    def translate_instruction(self, instr):
        kind = instr[0]

        # Se a instrucao tiver um label Fortran, emiti-lo antes do codigo.
        # (instr[1] e o label opcional na convencao uniformizada da AST)
        if isinstance(instr[1], int):
            self.code.append(f"L{instr[1]}:")

        if kind == "print":
            # ('print', label, [exprs])
            for expr in instr[2]:
                self.translate_expression(expr)
                t = infer_type(expr, self.st)
                if t == "real":
                    self.code.append("WRITEF")
                elif t == "string":
                    self.code.append("WRITES")
                else:
                    # integer, logical, ou tipo desconhecido (assumir integer)
                    self.code.append("WRITEI")
            self.code.append("WRITELN")
            return

        if kind == "assign":
            # ('assign', label, var, expr)
            var = instr[2]
            expr = instr[3]

            # Traduzir a expressao (deixa o valor no topo da pilha)
            self.translate_expression(expr)

            # Conversao de tipo se necessario
            var_t = self.st.get_type(var)
            expr_t = infer_type(expr, self.st)
            if var_t == "real" and expr_t == "integer":
                self.code.append("ITOF")
            elif var_t == "integer" and expr_t == "real":
                self.code.append("FTOI")

            # Guardar no endereco da variavel
            addr = self.st.get_address(var)
            self.code.append(f"STOREG {addr}")
            return

        if kind == "read":
            # ('read', label, [vars]) - [vars] e uma lista de nomes
            for item in instr[2]:
                self.code.append("READ")

                if item[0] == "variable":
                    name = item[1]
                    var_t = self.st.get_type(name)
                    if var_t == "real":
                        self.code.append("ATOF")
                    else:
                        self.code.append("ATOI")
                    addr = self.st.get_address(name)
                    self.code.append(f"STOREG {addr}")
                
                elif item[0] == "array_access":
                    name = item[1]
                    index = item[2]
                    # Valor do indice
                    self.translate_expression(index)
                    # ler valor
                    self.code.append("READ")
                    # converter tipo
                    var_t = self.st.get_array_info(name)["type"]
                    if var_t == "real":
                        self.code.append("ATOF")
                    else:
                        self.code.append("ATOI")
                    base = self.st.get_array_info(name)["base_address"]
                    # endereço base + indice
                    self.code.append(f"PUSHI {base}")
                    self.code.append("ADD")
                    self.code.append("STOREA")

            return

        if kind == "if":
            # ('if', label, cond, then_instrs, else_instrs)
            cond = instr[2]
            then_instrs = instr[3]
            else_instrs = instr[4]

            self.translate_expression(cond)

            if else_instrs is None:
                endif_label = self.new_label("endif")
                self.code.append(f"JZ {endif_label}")
                for sub in then_instrs:
                    self.translate_instruction(sub)
                self.code.append(f"{endif_label}:")
            else:
                else_label = self.new_label("else")
                endif_label = self.new_label("endif")
                self.code.append(f"JZ {else_label}")
                for sub in then_instrs:
                    self.translate_instruction(sub)
                self.code.append(f"JUMP {endif_label}")
                self.code.append(f"{else_label}:")
                for sub in else_instrs:
                    self.translate_instruction(sub)
                self.code.append(f"{endif_label}:")
            return

        if kind == "do":
            # ('do', label_anterior, label_do, var, ini, fim, corpo, label_continue)
            label_do = instr[2]
            var = instr[3]
            ini = instr[4]
            fim = instr[5]
            corpo = instr[6]

            var_addr = self.st.get_address(var)
            start_label = self.new_label("do")
            exit_label = f"L{label_do}"  # corresponde ao CONTINUE final

            # var = ini
            self.translate_expression(ini)
            self.code.append(f"STOREG {var_addr}")

            # inicio do ciclo
            self.code.append(f"{start_label}:")

            # testar var <= fim; se falso, sair
            self.code.append(f"PUSHG {var_addr}")
            self.translate_expression(fim)
            self.code.append("INFEQ")
            self.code.append(f"JZ {exit_label}")

            # corpo
            for sub in corpo:
                self.translate_instruction(sub)

            # var = var + 1
            self.code.append(f"PUSHG {var_addr}")
            self.code.append("PUSHI 1")
            self.code.append("ADD")
            self.code.append(f"STOREG {var_addr}")

            # volta ao teste
            self.code.append(f"JUMP {start_label}")

            # label de saida (CONTINUE)
            self.code.append(f"{exit_label}:")
            return

        if kind == "goto":
            # ('goto', label, destino)
            destino = instr[2]
            self.code.append(f"JUMP L{destino}")
            return

    def translate_expression(self, expr):
        """Traduz uma expressao, empilhando o seu valor na pilha da EWVM."""
        if not isinstance(expr, tuple):
            return

        kind = expr[0]

        if kind == "number":
            if isinstance(expr[1], float):
                self.code.append(f"PUSHF {expr[1]}")
            else:
                self.code.append(f"PUSHI {expr[1]}")
            return

        if kind == "string":
            self.code.append(f'PUSHS "{expr[1]}"')
            return

        if kind == "boolean":
            self.code.append(f"PUSHI {1 if expr[1] else 0}")
            return

        if kind == "variable":
            addr = self.st.get_address(expr[1])
            self.code.append(f"PUSHG {addr}")
            return

        if kind == "arithmetic":
            # ('arithmetic', op, e1, e2)
            op = expr[1]
            e1, e2 = expr[2], expr[3]

            # Determinar se o resultado e real (algum operando real)
            t1 = infer_type(e1, self.st)
            t2 = infer_type(e2, self.st)
            result_real = (t1 == "real" or t2 == "real")

            # Empilhar e1, promover para real se necessario
            self.translate_expression(e1)
            if result_real and t1 == "integer":
                self.code.append("ITOF")

            # Empilhar e2, promover para real se necessario
            self.translate_expression(e2)
            if result_real and t2 == "integer":
                self.code.append("ITOF")

            # Emitir a operacao (versao F... para reais)
            ops = {"+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV"}
            opcode = ops[op]
            if result_real:
                opcode = "F" + opcode
            self.code.append(opcode)
            return

        if kind == "comparison":
            # ('comparison', op, e1, e2)
            op = expr[1].lower()
            e1, e2 = expr[2], expr[3]

            # Determinar tipos e promover se necessario
            t1 = infer_type(e1, self.st)
            t2 = infer_type(e2, self.st)
            use_real = (t1 == "real" or t2 == "real")

            self.translate_expression(e1)
            if use_real and t1 == "integer":
                self.code.append("ITOF")
            self.translate_expression(e2)
            if use_real and t2 == "integer":
                self.code.append("ITOF")

            if op == ".eq.":
                self.code.append("EQUAL")
            elif op == ".ne.":
                self.code.append("EQUAL")
                self.code.append("NOT")
            else:
                ordering = {
                    ".lt.": "INF",
                    ".le.": "INFEQ",
                    ".gt.": "SUP",
                    ".ge.": "SUPEQ",
                }
                opcode = ordering[op]
                if use_real:
                    opcode = "F" + opcode
                self.code.append(opcode)
            return

        if kind == "logic":
            # ('logic', op, e1, e2)  ou  ('logic', 'negation', e)
            op = expr[1]

            if op == "negation":
                self.translate_expression(expr[2])
                self.code.append("NOT")
                return

            self.translate_expression(expr[2])
            self.translate_expression(expr[3])
            if op.lower() == ".and.":
                self.code.append("MUL")
            elif op.lower() == ".or.":
                self.code.append("ADD")
            return

        if kind == "array_access":
            name = expr[1]
            index = expr[2]

            self.code.append(f"PUSHI {self.st.get_array_info(name)['base_address']}")
            self.translate_expression(index)
            self.code.append("ADD")
            self.code.append("LOADA")
            return

        if kind == "call":
            # ('call', nome, args) - funcao built-in ou array (so MOD por agora)
            nome = expr[1].lower()
            args = expr[2]

            if nome == "mod":
                # MOD(a, b): empilhar a, empilhar b, emitir MOD
                self.translate_expression(args[0])
                self.translate_expression(args[1])
                self.code.append("MOD")
                return

            # outras funcoes/arrays serao tratadas em fases seguintes
            return