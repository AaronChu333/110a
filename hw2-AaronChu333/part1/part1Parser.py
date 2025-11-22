import argparse
import ply.yacc as yacc

# Import lexer and tokens
from part1Lexer import lexer, tokens


def p_program(p):
    'program : statement_list'

def p_statement_list(p):
    '''statement_list : statement statement_list
                      | '''

def p_statement(p):
    '''statement : variable_declaration
                 | assignment_statement
                 | if_else_statement
                 | for_loop_statement
                 | block_statement'''

def p_variable_declaration(p):
    '''variable_declaration : INT ID SEMI
                             | FLOATTYPE ID SEMI'''

def p_assignment_statement(p):
    'assignment_statement : ID ASSIGN expression SEMI'

def p_assignment_no_semi(p):
    'assignment_no_semi : ID ASSIGN expression'
#I needed this because I was failing a for-loop test on gradescope, and I remembered that the last part inside a for loop much not have a semicolon, but for just the normal assignment statement it does expect a semiscolon. Gradescope wasn't parsing the for loops correctly.    

def p_if_else_statement(p):
    'if_else_statement : IF LPAREN expression RPAREN statement ELSE statement'

def p_for_loop_statement(p):
    'for_loop_statement : FOR LPAREN assignment_statement expression SEMI assignment_no_semi RPAREN statement'


def p_block_statement(p):
    'block_statement : LBRACE statement_list RBRACE'


def p_expression(p):
    'expression : comparison'

def p_comparison(p):
    '''comparison : addition EQUALITY addition
                  | addition LESS_THAN addition
                  | addition'''
    # Comparisons is the lowest level

def p_addition(p):
    '''addition : addition PLUS multiplication
                | addition MINUS multiplication
                | multiplication'''
    # Addition and subtraction come after multiplication/division in precedence

def p_multiplication(p):
    '''multiplication : multiplication TIMES base
                      | multiplication DIVIDE base
                      | base'''
    # Multiplication and division have higher precedence than addition/subtraction

def p_base(p):
    '''base : NUMBER
            | FLOAT
            | ID
            | LPAREN expression RPAREN'''
    # Base expressions are the components.


def p_error(p):
    if p:
        print(f"Syntax error at {p.value} on line {p.lineno}")
    else:
        print("Syntax error at EOF")


ply_parser = yacc.yacc()



if __name__ == "__main__":
    arg_parser = argparse.ArgumentParser()
    arg_parser.add_argument('file_name', type=str, help="Input file containing the text to parse.")
    args = arg_parser.parse_args()

    try:
        with open(args.file_name, 'r') as file:
            f_contents = file.read()
    except FileNotFoundError:
        print(f"Error: File '{args.file_name}' not found.")
        exit()

    try:
        result = ply_parser.parse(f_contents, lexer=lexer)
        if result is None:
            print("Input matches the grammar.")
        else:
            print("Input does not match the grammar.")
    except Exception as e:
        print(f"Error during parsing: {e}")
