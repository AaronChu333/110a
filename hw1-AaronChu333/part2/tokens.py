from enum import Enum

class Token(Enum):
    ID = "ID"
    NUM = "NUM"
    HNUM = "HNUM"
    INCR = "INCR"
    PLUS = "PLUS"
    MULT = "MULT"
    SEMI = "SEMI"
    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    LBRACE = "LBRACE"
    RBRACE = "RBRACE"
    ASSIGN = "ASSIGN"
    IGNORE = "IGNORE"
    IF = "IF"
    ELSE = "ELSE"
    WHILE = "WHILE"
    INT = "INT"
    FLOAT = "FLOAT"

class Lexeme:
    def __init__(self, token: Token, value: str) -> None:
        self.token = token
        self.value = value

    def __str__(self):
        return "(" + str(self.token) + "," + "\"" + self.value + "\"" + ")" 

def idy(l: Lexeme) -> Lexeme:
    return l

tokens = [    
    (Token.IF, "if", idy),
    (Token.ELSE, "else", idy),
    (Token.WHILE, "while", idy),
    (Token.INT, "int", idy),
    (Token.FLOAT, "float", idy),
    
    (Token.INCR, "\+\+", idy),
    (Token.PLUS, "\+", idy),
    (Token.MULT, "\*", idy),
    (Token.LPAREN, "\(", idy),
    (Token.RPAREN, "\)", idy),
    (Token.LBRACE, "\{", idy),
    (Token.RBRACE, "\}", idy),
    (Token.ASSIGN, "=", idy),
    (Token.SEMI, ";", idy),

    (Token.HNUM,   r"0[xX][0-9a-fA-F]+", idy),
    (Token.NUM, r"\d+\.\d+|\.\d+|\d+", idy),
    (Token.ID, r"[a-zA-Z_][a-zA-Z0-9_]*", idy),

    (Token.IGNORE, r"[ \t\n\r]+", idy)
]