import re
from enum import Enum
from typing import Callable, List, Tuple, Optional

class Token(Enum):
    LPAR = "("
    RPAR = ")"
    LBRACE = "{"
    RBRACE = "}"
    SEMI = ";"
    ASSIGN = "="
    PLUS = "+"
    MINUS = "-"
    TIMES = "*"
    DIVIDE = "/"
    EQUALITY = "=="
    LESS_THAN = "<"
    GREATER_THAN = ">"
    ID = "ID"
    NUM = "NUM"
    FLOAT = "FLOAT"
    INT = "int"
    FLOAT_VARIABLE = "float"
    IF = "if"
    ELSE = "else"
    FOR = "for"
    IGNORE = "IGNORE"

class Lexeme:
    def __init__(self, token: Token, value: str) -> None:
        self.token = token
        self.value = value

    def __str__(self) -> str:
        return f"({self.token.name}, \"{self.value}\")"

def idy(l: Lexeme) -> Lexeme:
    return l

tokens: List[Tuple[Token, str, Callable[[Lexeme], Optional[Lexeme]]]] = [
    (Token.IGNORE, r"[ \t\r\n]+", lambda l: None),
    (Token.IF, r"\bif\b", idy),
    (Token.ELSE, r"\belse\b", idy),
    (Token.FOR, r"\bfor\b", idy),
    (Token.INT, r"\bint\b", idy),
    (Token.FLOAT_VARIABLE, r"\bfloat\b", idy),
    (Token.EQUALITY, r"==", idy),
    (Token.LESS_THAN, r"<", idy),
    (Token.GREATER_THAN, r">", idy),
    (Token.ASSIGN, r"=", idy),
    (Token.PLUS, r"\+", idy),
    (Token.MINUS, r"-", idy),
    (Token.TIMES, r"\*", idy),
    (Token.DIVIDE, r"/", idy),
    (Token.LPAR, r"\(", idy),
    (Token.RPAR, r"\)", idy),
    (Token.LBRACE, r"\{", idy),
    (Token.RBRACE, r"\}", idy),
    (Token.SEMI, r";", idy),
    (Token.FLOAT, r"\d+\.\d+", idy),
    (Token.NUM, r"\d+", idy),
    (Token.ID, r"[a-zA-Z_]\w*", idy),
]

class Scanner:
    def __init__(self, tokens: List[Tuple[Token, str, Callable[[Lexeme], Optional[Lexeme]]]]) -> None:
        self.actions = {}
        regex_parts = []
        self.lineno = 1

        for token_type, pattern, action in tokens:
            group_name = token_type.name
            self.actions[group_name] = (token_type, action)
            regex_parts.append(f"(?P<{group_name}>{pattern})")

        self.master_regex = re.compile("|".join(regex_parts))

    def input_string(self, input_string: str) -> None:
        self.istring = input_string

    def get_lineno(self) -> int:
        return self.lineno

    def token(self) -> Optional[Lexeme]:
        while self.istring:
            match = self.master_regex.match(self.istring)
            if not match:
                raise Exception(f"Scanner error on line {self.lineno}")

            for groupname, value in match.groupdict().items():
                if value:
                    token_type, action = self.actions[groupname]
                    self.istring = self.istring[len(value):]
                    if token_type == Token.IGNORE:
                        self.lineno += value.count('\n')
                        break
                    return action(Lexeme(token_type, value))
        return None
