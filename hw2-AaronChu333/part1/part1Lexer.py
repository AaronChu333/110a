import ply.lex as lex

# Reserved keywords
reserved = {
    'int': 'INT',
    'float': 'FLOATTYPE',
    'if': 'IF',
    'else': 'ELSE',
    'for': 'FOR'
}

# List of token names
tokens = [
    'ID', 'NUMBER', 'FLOAT',
    'PLUS', 'MINUS', 'TIMES', 'DIVIDE',
    'ASSIGN', 'EQUALITY', 'LESS_THAN',
    'LPAREN', 'RPAREN', 'LBRACE', 'RBRACE', 'SEMI'
] + list(reserved.values())

# Simple token regex
t_EQUALITY   = r'=='
t_ASSIGN     = r'='
t_LESS_THAN  = r'<'
t_PLUS       = r'\+'
t_MINUS      = r'-'
t_TIMES      = r'\*'
t_DIVIDE     = r'/'
t_LPAREN     = r'\('
t_RPAREN     = r'\)'
t_LBRACE     = r'\{'
t_RBRACE     = r'\}'
t_SEMI       = r';'
t_ignore     = ' \t'

# Token rules
def t_ID(t):
    r"[a-zA-Z_][a-zA-Z0-9_]*"
    t.type = reserved.get(t.value, 'ID')
    return t

def t_FLOAT(t):
    r'\d+\.\d+|\.\d+'
    t.value = float(t.value)
    return t

def t_NUMBER(t):
    r'\d+'
    t.value = int(t.value)
    return t

def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

def t_error(t):
    print(f"Illegal character '{t.value[0]}' at line {t.lineno}")
    t.lexer.skip(1)

# Build the lexer
lexer = lex.lex()
