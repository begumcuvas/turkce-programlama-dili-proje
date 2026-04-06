from lexer import *

class AST:
    pass

class BinOp(AST):
    def __init__(self, left, op, right):
        self.left = left
        self.token = self.op = op
        self.right = right

class UnaryOp(AST):
    def __init__(self, op, expr):
        self.token = self.op = op
        self.expr = expr

class Num(AST):
    def __init__(self, token):
        self.token = token
        self.value = token.value

class StringLiteral(AST):
    def __init__(self, token):
        self.token = token
        self.value = token.value

class BoolLiteral(AST):
    def __init__(self, token):
        self.token = token
        self.value = token.value

class Compound(AST):
    """Represents a '{ ... }' block."""
    def __init__(self):
        self.children = []

class Assign(AST):
    def __init__(self, left, op, right):
        self.left = left
        self.token = self.op = op
        self.right = right

class Var(AST):
    """Var token"""
    def __init__(self, token):
        self.token = token
        self.value = token.value

class NoOp(AST):
    pass

class PrintStatement(AST):
    def __init__(self, expr):
        self.expr = expr

class InputStatement(AST):
    def __init__(self, var_node, prompt=None):
        self.var_node = var_node
        self.prompt = prompt

class IfStatement(AST):
    def __init__(self, condition, if_block, else_block=None):
        self.condition = condition
        self.if_block = if_block
        self.else_block = else_block

class WhileStatement(AST):
    def __init__(self, condition, block):
        self.condition = condition
        self.block = block

class SubProgram(AST):
    def __init__(self, name, params, block):
        self.name = name
        self.params = params
        self.block = block

class ReturnStatement(AST):
    def __init__(self, expr):
        self.expr = expr

class FunctionCall(AST):
    def __init__(self, name, current_args):
        self.name = name
        self.current_args = current_args

class Program(AST):
    def __init__(self):
        self.statements = []


class Parser:
    def __init__(self, lexer):
        self.lexer = lexer
        self.current_token = self.lexer.get_next_token()

    def error(self, err_text="Geçersiz sözdizimi"):
        raise Exception(f'Hata: {err_text} (Satır: {self.lexer.line})')

    def eat(self, token_type):
        if self.current_token.type == token_type:
            self.current_token = self.lexer.get_next_token()
        else:
            self.error(f'Beklenen: {token_type}, Gelen: {self.current_token.type}')

    def program(self):
        # A program is a list of statements
        prog = Program()
        while self.current_token.type != EOF:
            stmt = self.statement()
            if stmt:
                prog.statements.append(stmt)
        return prog

    def block(self):
        # block contains statements surrounded by {}
        self.eat(LBRACE)
        nodes = self.statement_list()
        self.eat(RBRACE)
        
        root = Compound()
        for node in nodes:
            root.children.append(node)
        return root

    def statement_list(self):
        results = []
        while self.current_token.type != RBRACE and self.current_token.type != EOF:
            stmt = self.statement()
            if stmt:
                results.append(stmt)
        return results

    def statement(self):
        if self.current_token.type == IDENTIFIER:
            # could be assignment or function call
            # need to peek at next to figure out, wait, our lexer gives us the current token.
            # let's just parse identifier, it could be `id = expr` or `id(...)`
            return self.assignment_or_call()
            
        elif self.current_token.type == PRINT:
            return self.print_statement()
            
        elif self.current_token.type == INPUT:
            return self.input_statement()
            
        elif self.current_token.type == IF:
            return self.if_statement()
            
        elif self.current_token.type == WHILE:
            return self.while_statement()
            
        elif self.current_token.type == FUNC:
            return self.function_declaration()
            
        elif self.current_token.type == RETURN:
            return self.return_statement()

        else:
             # Just evaluate an expression
             expr = self.expr()
             return expr

    def print_statement(self):
        self.eat(PRINT)
        self.eat(LPAREN)
        expr = self.expr()
        self.eat(RPAREN)
        return PrintStatement(expr)

    def input_statement(self):
        self.eat(INPUT)
        self.eat(LPAREN)
        var_node = self.variable()
        
        prompt = None
        if self.current_token.type == COMMA:
            self.eat(COMMA)
            if self.current_token.type == STRING:
                prompt = StringLiteral(self.current_token)
                self.eat(STRING)
        self.eat(RPAREN)
        return InputStatement(var_node, prompt)

    def if_statement(self):
        self.eat(IF)
        self.eat(LPAREN)
        condition = self.expr()
        self.eat(RPAREN)
        
        if_block = self.block()
        
        else_block = None
        if self.current_token.type == ELSE:
            self.eat(ELSE)
            else_block = self.block()
            
        return IfStatement(condition, if_block, else_block)

    def while_statement(self):
        self.eat(WHILE)
        self.eat(LPAREN)
        condition = self.expr()
        self.eat(RPAREN)
        
        block = self.block()
        return WhileStatement(condition, block)

    def function_declaration(self):
        self.eat(FUNC)
        func_name = self.current_token.value
        self.eat(IDENTIFIER)
        
        self.eat(LPAREN)
        params = []
        if self.current_token.type == IDENTIFIER:
            params.append(Var(self.current_token))
            self.eat(IDENTIFIER)
            while self.current_token.type == COMMA:
                self.eat(COMMA)
                params.append(Var(self.current_token))
                self.eat(IDENTIFIER)
        self.eat(RPAREN)
        
        block = self.block()
        return SubProgram(func_name, params, block)

    def return_statement(self):
        self.eat(RETURN)
        expr = self.expr()
        return ReturnStatement(expr)

    def assignment_or_call(self):
        # We look at the current token IDENTIFIER, and check if next is ( or =
        # In our LL(1) parse, we peek isn't in Lexer, but we can do it because we know the type is Id
        var_token = self.current_token
        self.eat(IDENTIFIER)
        
        if self.current_token.type == ASSIGN:
            assign_op = self.current_token
            self.eat(ASSIGN)
            right = self.expr()
            return Assign(Var(var_token), assign_op, right)
            
        elif self.current_token.type == LPAREN:
            # function call
            self.eat(LPAREN)
            args = []
            if self.current_token.type != RPAREN:
                args.append(self.expr())
                while self.current_token.type == COMMA:
                    self.eat(COMMA)
                    args.append(self.expr())
            self.eat(RPAREN)
            return FunctionCall(var_token.value, args)
            
        else:
             self.error("Atama (=) veya Fonksiyon Çağrısı ( ) bekleniyor.")


    def variable(self):
        node = Var(self.current_token)
        self.eat(IDENTIFIER)
        return node

    def factor(self):
        token = self.current_token
        if token.type == NUMBER:
            self.eat(NUMBER)
            return Num(token)
        elif token.type == STRING:
            self.eat(STRING)
            return StringLiteral(token)
        elif token.type == BOOLEAN:
            self.eat(BOOLEAN)
            return BoolLiteral(token)
        elif token.type == PLUS:
            self.eat(PLUS)
            node = UnaryOp(token, self.factor())
            return node
        elif token.type == MINUS:
            self.eat(MINUS)
            node = UnaryOp(token, self.factor())
            return node
        elif token.type == LPAREN:
            self.eat(LPAREN)
            node = self.expr()
            self.eat(RPAREN)
            return node
        elif token.type == IDENTIFIER:
            # Could be a variable or function call inside an expression
            var_token = self.current_token
            self.eat(IDENTIFIER)
            
            if self.current_token.type == LPAREN:
                self.eat(LPAREN)
                args = []
                if self.current_token.type != RPAREN:
                    args.append(self.expr())
                    while self.current_token.type == COMMA:
                        self.eat(COMMA)
                        args.append(self.expr())
                self.eat(RPAREN)
                return FunctionCall(var_token.value, args)
                
            return Var(var_token)
        else:
            self.error("Beklenmeyen ifade!")

    def term(self):
        node = self.factor()
        while self.current_token.type in (MUL, DIV):
            token = self.current_token
            if token.type == MUL:
                self.eat(MUL)
            elif token.type == DIV:
                self.eat(DIV)
            node = BinOp(left=node, op=token, right=self.factor())
        return node

    def arith_expr(self):
        node = self.term()
        while self.current_token.type in (PLUS, MINUS):
            token = self.current_token
            if token.type == PLUS:
                self.eat(PLUS)
            elif token.type == MINUS:
                self.eat(MINUS)
            node = BinOp(left=node, op=token, right=self.term())
        return node

    def comp_expr(self):
        node = self.arith_expr()
        if self.current_token.type in (EQ_EQ, NOT_EQ, GT, LT, GTE, LTE):
            token = self.current_token
            self.eat(token.type)
            node = BinOp(left=node, op=token, right=self.arith_expr())
        return node

    def expr(self):
        node = self.comp_expr()
        while self.current_token.value in ('ve', 'veya'):
            token = self.current_token
            self.eat(IDENTIFIER) # Our lexer gives identifier but validates it in logic or we can just eat IDENTIFIER as it was matched but wait...
            # The lexer actually sets KEYWORDS['ve'] -> AND conceptually? No, I returned token_type. 
            # Ah! I didn't add 've' and 'veya' to KEYWORDS properly with their own types. In lexer, they return IDENTIFIER.. wait:
            # Let me rethink.
            # In lexer: 'doğru': BOOLEAN, 'yanlış': BOOLEAN. The rest are IDENTIFIERs if not in KEYWORDS.
            # I must fix that if 've' is identifier. Let's just use string comparison for AND/OR.
            pass # See below.
            
        # Refined Logic parsing
        return node

    # A better expr():
    def expr(self):
        node = self.comp_expr()
        while self.current_token.value in ('ve', 'veya'):
            token = self.current_token
            # It comes as IDENTIFIER from lexer since I didn't explicitly map to AND/OR types in lexer words.
            self.eat(IDENTIFIER)
            # manually change type for AST
            token.type = AND if token.value == 've' else OR
            node = BinOp(left=node, op=token, right=self.comp_expr())
        return node

    def parse(self):
        return self.program()
