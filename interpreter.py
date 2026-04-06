from parser import *

class ReturnException(Exception):
    def __init__(self, value):
        self.value = value

class Memory(object):
    def __init__(self, parent=None):
        self.members = {}
        self.parent = parent

    def get(self, name):
        if name in self.members:
            return self.members[name]
        elif self.parent:
            return self.parent.get(name)
        else:
            raise Exception(f'Tanımlanmamış değişken: "{name}"')

    def set(self, name, value):
        # We need to find if we overwrite or make a new var
        # In a simpler language, just assign it in current scope
        self.members[name] = value

class Interpreter(object):
    def __init__(self, tree):
        self.tree = tree
        self.global_memory = Memory()
        self.functions = {} # Stores SubProgram nodes
        
        # Build-in functions mappings could go here if any complex ones

    def error(self, err_msg):
        raise Exception(f'Çalışma Zamanı Hatası: {err_msg}')

    def visit(self, node, memory):
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node, memory)

    def generic_visit(self, node, memory):
        raise Exception(f'Ziyaret metodu bulunamadı {type(node).__name__}')

    def visit_Program(self, node, memory):
        for stmt in node.statements:
            self.visit(stmt, memory)

    def visit_Compound(self, node, memory):
        # Could create inner scope here, but keeping it flat for simplicity inside blocks, except functions
        for child in node.children:
            self.visit(child, memory)

    def visit_Assign(self, node, memory):
        var_name = node.left.value
        val = self.visit(node.right, memory)
        memory.set(var_name, val)

    def visit_Var(self, node, memory):
        var_name = node.value
        val = memory.get(var_name)
        return val

    def visit_Num(self, node, memory):
        return node.value

    def visit_StringLiteral(self, node, memory):
        return node.value

    def visit_BoolLiteral(self, node, memory):
        return node.value

    def visit_UnaryOp(self, node, memory):
        val = self.visit(node.expr, memory)
        if node.op.type == PLUS:
            return +val
        elif node.op.type == MINUS:
            return -val

    def visit_BinOp(self, node, memory):
        if node.op.type == AND:
            return self.visit(node.left, memory) and self.visit(node.right, memory)
        elif node.op.type == OR:
            return self.visit(node.left, memory) or self.visit(node.right, memory)

        left = self.visit(node.left, memory)
        right = self.visit(node.right, memory)

        if node.op.type == PLUS:
            return left + right
        elif node.op.type == MINUS:
            return left - right
        elif node.op.type == MUL:
            return left * right
        elif node.op.type == DIV:
            if right == 0:
                self.error("Sıfıra bölme hatası!")
            # if both int, maybe floor div? Usually dynamic languages use float div.
            return left / right

        elif node.op.type == EQ_EQ:
            return left == right
        elif node.op.type == NOT_EQ:
            return left != right
        elif node.op.type == GT:
            return left > right
        elif node.op.type == LT:
            return left < right
        elif node.op.type == GTE:
            return left >= right
        elif node.op.type == LTE:
            return left <= right

    def visit_PrintStatement(self, node, memory):
        val = self.visit(node.expr, memory)
        # convert boolean true/false to doğru/yanlış when printing possibly, but native str is fine
        if type(val) is bool:
            print("doğru" if val else "yanlış")
        else:
            print(val)

    def visit_InputStatement(self, node, memory):
        prompt_text = ""
        if node.prompt:
            prompt_text = node.prompt.value
        
        user_input = input(prompt_text)
        
        # Try to parse as int or float, else keep string
        try:
            val = int(user_input)
        except ValueError:
            try:
                val = float(user_input)
            except ValueError:
                val = user_input
                
        memory.set(node.var_node.value, val)

    def visit_IfStatement(self, node, memory):
        condition = self.visit(node.condition, memory)
        if condition:
            self.visit(node.if_block, memory)
        elif node.else_block:
            self.visit(node.else_block, memory)

    def visit_WhileStatement(self, node, memory):
        while self.visit(node.condition, memory):
            self.visit(node.block, memory)

    def visit_SubProgram(self, node, memory):
        self.functions[node.name] = node

    def visit_FunctionCall(self, node, memory):
        func_name = node.name
        if func_name not in self.functions:
            self.error(f'Tanımlanmamış işlev: "{func_name}"')

        func_node = self.functions[func_name]
        
        if len(node.current_args) != len(func_node.params):
             self.error(f'"{func_name}" için beklenen argüman sayısı {len(func_node.params)}, verilen {len(node.current_args)}')

        func_memory = Memory(parent=self.global_memory)
        # Assign arguments
        for param, arg_expr in zip(func_node.params, node.current_args):
             arg_val = self.visit(arg_expr, memory)
             func_memory.set(param.value, arg_val)

        # Call function
        try:
            self.visit(func_node.block, func_memory)
        except ReturnException as r:
            return r.value
        
        return None # if void function

    def visit_ReturnStatement(self, node, memory):
        val = self.visit(node.expr, memory)
        raise ReturnException(val)

    def interpret(self):
        try:
            self.visit(self.tree, self.global_memory)
        except Exception as e:
            print(f"Cuvasca Yorumlayıcı Hatası: {str(e)}")

def run_cuvasca(code_text):
    lexer = Lexer(code_text)
    parser = Parser(lexer)
    try:
        tree = parser.parse()
        interpreter = Interpreter(tree)
        interpreter.interpret()
    except Exception as e:
        print(e)
