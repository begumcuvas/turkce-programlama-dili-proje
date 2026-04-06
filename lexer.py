import re

# Token Types
NUMBER = 'SAYI'
STRING = 'METİN'
BOOLEAN = 'MANTIKSAL'
IDENTIFIER = 'KİMLİK'

# Operators
PLUS = 'ARTI'
MINUS = 'EKSİ'
MUL = 'ÇARPIM'
DIV = 'BÖLÜM'
ASSIGN = 'ATAMA'

# Comparators
EQ_EQ = 'EŞİTTİR'
NOT_EQ = 'EŞİT_DEĞİL'
GT = 'BÜYÜKTÜR'
LT = 'KÜÇÜKTÜR'
GTE = 'BÜYÜK_EŞİT'
LTE = 'KÜÇÜK_EŞİT'

# Logical
AND = 'VE'
OR = 'VEYA'

# Punctuation
LPAREN = 'SOL_PARANTEZ'
RPAREN = 'SAĞ_PARANTEZ'
LBRACE = 'SOL_SÜSLÜ'
RBRACE = 'SAĞ_SÜSLÜ'
COMMA = 'VİRGÜL'

# Keywords
KEYWORDS = {
    'eğer': 'EĞER',
    'yoksa': 'YOKSA',
    'iken': 'İKEN',
    'işlev': 'İŞLEV',
    'döndür': 'DÖNDÜR',
    'yazdır': 'YAZDIR',
    'oku': 'OKU',
    'doğru': BOOLEAN,
    'yanlış': BOOLEAN,
    've': AND,
    'veya': OR
}

EOF = 'EOF'

class Token:
    def __init__(self, type_, value=None):
        self.type = type_
        self.value = value

    def __repr__(self):
        if self.value is not None:
            return f'Token({self.type}, {repr(self.value)})'
        return f'Token({self.type})'

class Lexer:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.current_char = self.text[self.pos] if len(self.text) > 0 else None
        self.line = 1
        self.column = 1

    def error(self):
        raise Exception(f'Geçersiz karakter: {self.current_char} (Satır: {self.line}, Sütun: {self.column})')

    def advance(self):
        self.pos += 1
        if self.current_char == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1

        if self.pos > len(self.text) - 1:
            self.current_char = None  # End of input
        else:
            self.current_char = self.text[self.pos]

    def peek(self):
        peek_pos = self.pos + 1
        if peek_pos > len(self.text) - 1:
            return None
        return self.text[peek_pos]

    def skip_whitespace(self):
        while self.current_char is not None and self.current_char.isspace():
            self.advance()

    def skip_comment(self):
        while self.current_char is not None and self.current_char != '\n':
            self.advance()
        self.advance() # Skip newline

    def number(self):
        result = ''
        is_float = False
        while self.current_char is not None and (self.current_char.isdigit() or self.current_char == '.'):
            if self.current_char == '.':
                if is_float:
                    break
                is_float = True
            result += self.current_char
            self.advance()

        if is_float:
            return Token(NUMBER, float(result))
        return Token(NUMBER, int(result))

    def string(self):
        result = ''
        self.advance() # Skip starting quote
        while self.current_char is not None and self.current_char != '"':
            result += self.current_char
            self.advance()
        
        if self.current_char is None:
            raise Exception(f'Kapatılmamış metin (Satır: {self.line})')
            
        self.advance() # Skip closing quote
        return Token(STRING, result)

    def identifier(self):
        result = ''
        # Accept letters, digits, underscores, and Turkish characters
        while self.current_char is not None and (self.current_char.isalnum() or self.current_char == '_' or self.current_char in 'çğıöşüÇĞIÖŞÜ'):
            result += self.current_char
            self.advance()

        token_type = KEYWORDS.get(result, IDENTIFIER)
        if token_type == BOOLEAN:
            return Token(BOOLEAN, True if result == 'doğru' else False)
        return Token(token_type, result if token_type == IDENTIFIER else None)

    def get_next_token(self):
        while self.current_char is not None:

            if self.current_char.isspace():
                self.skip_whitespace()
                continue

            if self.current_char == '#' or (self.current_char == '/' and self.peek() == '/'):
                self.skip_comment()
                continue

            if self.current_char.isalpha() or self.current_char in 'çğıöşüÇĞIÖŞÜ_':
                return self.identifier()

            if self.current_char.isdigit():
                return self.number()

            if self.current_char == '"':
                return self.string()

            if self.current_char == '=':
                if self.peek() == '=':
                    self.advance()
                    self.advance()
                    return Token(EQ_EQ)
                self.advance()
                return Token(ASSIGN)

            if self.current_char == '!':
                if self.peek() == '=':
                    self.advance()
                    self.advance()
                    return Token(NOT_EQ)
                self.error()

            if self.current_char == '<':
                if self.peek() == '=':
                    self.advance()
                    self.advance()
                    return Token(LTE)
                self.advance()
                return Token(LT)

            if self.current_char == '>':
                if self.peek() == '=':
                    self.advance()
                    self.advance()
                    return Token(GTE)
                self.advance()
                return Token(GT)

            if self.current_char == '+':
                self.advance()
                return Token(PLUS)

            if self.current_char == '-':
                self.advance()
                return Token(MINUS)

            if self.current_char == '*':
                self.advance()
                return Token(MUL)

            if self.current_char == '/':
                self.advance()
                return Token(DIV)

            if self.current_char == '(':
                self.advance()
                return Token(LPAREN)

            if self.current_char == ')':
                self.advance()
                return Token(RPAREN)

            if self.current_char == '{':
                self.advance()
                return Token(LBRACE)

            if self.current_char == '}':
                self.advance()
                return Token(RBRACE)

            if self.current_char == ',':
                self.advance()
                return Token(COMMA)

            self.error()

        return Token(EOF)
