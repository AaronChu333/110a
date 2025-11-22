from scanner import Scanner, tokens, Token, Lexeme
from typing import List, Optional

class ParserException(Exception):
    def __init__(self, lineno: int, lexeme: Lexeme, tokens: List[Token]) -> None:
        expected = ", ".join(t.name for t in tokens)
        message = f"Parser error on line: {lineno}\nExpected one of: {expected}\nGot: {lexeme}"
        super().__init__(message)

class SymbolTable:
    def __init__(self) -> None:
        self.stack = [{}]  

    def push_scope(self) -> None:
        self.stack.append({})

    def pop_scope(self) -> None:
        if len(self.stack) > 1:  
            self.stack.pop()

    def insert(self, ID: str, info=None) -> None:
        if ID in self.stack[-1]:
            raise Exception(f"Duplicate declaration of {ID}")
        self.stack[-1][ID] = info

    def lookup(self, ID: str):
        for scope in reversed(self.stack):
            if ID in scope:
                return scope[ID]
        return None
    
class SymbolTableException(Exception):
    def __init__(self, lineno: int, ID: str) -> None:
        message = f"Symbol table error on line: {lineno}\nUndeclared ID: {ID}"
        super().__init__(message)


class Parser:
    def __init__(self, scanner: Scanner, use_symbol_table: bool) -> None:
        self.scanner = scanner
        self.current = None
        self.next = None
        self.use_symbol_table = use_symbol_table
        self.symbol_table = SymbolTable() if use_symbol_table else None

    def advance(self):
        self.current = self.next
        self.next = self.scanner.token()


    def match(self, expected_token: Token):
        if self.current and self.current.token == expected_token:
            self.advance()
        else:
            lineno = self.scanner.get_lineno()
            raise ParserException(lineno, self.current, [expected_token])

    def parse(self, s: str):
        self.scanner.input_string(s)
        self.next = self.scanner.token()
        self.advance()
        self.program()

    def program(self):
        self.statement_list()

    def statement_list(self):
        while self.current and self.current.token in {
            Token.INT, Token.FLOAT_VARIABLE, Token.ID, Token.IF, Token.FOR, Token.LBRACE
        }:
            self.statement()

    def statement(self):
        token = self.current.token
        lineno = self.scanner.get_lineno()

        if token in (Token.INT, Token.FLOAT_VARIABLE):
            self.declaration()

        elif token == Token.ID:
            self.assignment()

        elif token == Token.IF:
            self.if_statement()
        elif token == Token.FOR:
            self.for_statement()

        elif token == Token.LBRACE:
            self.block()

        else:
            raise ParserException(lineno, self.current, [
                Token.INT, Token.FLOAT_VARIABLE, Token.ID, 
                Token.IF, Token.FOR, Token.LBRACE
            ])

    def declaration(self):
        var_type = self.current.token
        self.match(var_type)  

        if self.current.token != Token.ID:
            raise ParserException(self.scanner.get_lineno(), self.current, [Token.ID])
        
        name = self.current.value
        if self.use_symbol_table:
            self.symbol_table.insert(name, var_type) 
        self.match(Token.ID)
        self.match(Token.SEMI)


    def assignment(self):
        if self.symbol_table and not self.symbol_table.lookup(self.current.value):
            raise SymbolTableException(self.scanner.get_lineno(), self.current.value)
        self.match(Token.ID)
        self.match(Token.ASSIGN)
        self.expression()
        self.match(Token.SEMI)

    def assignment_no_semi(self):
        if self.symbol_table and not self.symbol_table.lookup(self.current.value):
            raise SymbolTableException(self.scanner.get_lineno(), self.current.value)
        self.match(Token.ID)
        self.match(Token.ASSIGN)
        self.expression()

    def if_statement(self):
        self.match(Token.IF)
        self.match(Token.LPAR)
        self.expression()
        self.match(Token.RPAR)
        self.statement()

        if self.current and self.current.token == Token.ELSE:
            self.match(Token.ELSE)
            self.statement()

    def for_statement(self):
        self.match(Token.FOR)
        self.match(Token.LPAR)
        self.assignment_no_semi() 
        self.match(Token.SEMI)
        self.expression()
        self.match(Token.SEMI)
        self.assignment_no_semi()
        self.match(Token.RPAR)
        self.statement()

    def block(self):
        if self.symbol_table:
            self.symbol_table.push_scope()
        self.match(Token.LBRACE)
        self.statement_list()
        self.match(Token.RBRACE)
        if self.symbol_table:
            self.symbol_table.pop_scope()


    def expression(self):
        self.simple_expr()
        if self.current and self.current.token in {Token.EQUALITY, Token.LESS_THAN, Token.GREATER_THAN}:
            self.advance()
            self.simple_expr()

    def simple_expr(self):
        self.term()
        while self.current and self.current.token in {Token.PLUS, Token.MINUS}:
            self.advance()
            self.term()

    def term(self):
        self.factor()
        while self.current and self.current.token in {Token.TIMES, Token.DIVIDE}:
            self.advance()
            self.factor()

    def factor(self):
        if self.current.token == Token.LPAR:
            self.match(Token.LPAR)
            self.expression()
            self.match(Token.RPAR)
        elif self.current.token == Token.ID:
            if self.symbol_table and not self.symbol_table.lookup(self.current.value):
                raise SymbolTableException(self.scanner.get_lineno(), self.current.value)
            self.advance()
        elif self.current.token in {Token.NUM, Token.FLOAT}:
            self.advance()
        else:
            lineno = self.scanner.get_lineno()
            raise ParserException(lineno, self.current, [
                Token.LPAR, Token.ID, Token.NUM, Token.FLOAT
            ])
