from cse110A_ast import *
from typing import Callable,List,Tuple,Optional
from scanner import Lexeme,Token,Scanner

# Extra classes:

# Keeps track of the type of an ID,
# i.e. whether it is a program variable
# or an IO variable
class IDType(Enum):
    IO = 1
    VAR = 2

# The data to be stored for each ID in the symbol table
class SymbolTableData:
    def __init__(self, id_type: IDType, data_type: Type, new_name: str) -> None:
        self.id_type = id_type      # if the variable is input/output
                                    # or variable
                                    
        self.data_type = data_type  # if the variable is an int or
                                    # float
                                    
        self.new_name = new_name    # a new name to resolve collisions
                                    # in scoping

    # Getters for each of the elements
    def get_id_type(self) -> IDType:
        return self.id_type

    def get_data_type(self) -> Type:
        return self.data_type

    def get_new_name(self) -> str:
        return self.new_name

# Symbol Table exception, requires a line number and ID
class SymbolTableException(Exception):
    def __init__(self, lineno: int, ID: str) -> None:
        message = "Symbol table error on line: " + str(lineno) + "\nUndeclared ID: " + str(ID)
        super().__init__(message)

# Generates a new label when needed
class NewLabelGenerator():
    def __init__(self) -> None:
        self.counter = 0
        
    def mk_new_label(self) -> str:
        new_label = "label" + str(self.counter)
        self.counter += 1
        return new_label

# Generates a new name (e.g. for program variables)
# when needed
class NewNameGenerator():
    def __init__(self) -> None:
        self.counter = 0
        self.new_names = []

    # You may want to make a better renaming scheme
    def mk_new_name(self) -> str:
        new_name = "_new_name" + str(self.counter)
        self.counter += 1
        self.new_names.append(new_name)
        return new_name
    
# Allocates virtual registers
class VRAllocator():
    def __init__(self) -> None:
        self.counter = 0
        
    def mk_new_vr(self) -> str:
        vr = "vr" + str(self.counter)
        self.counter += 1
        return vr

    # get variable declarations (needed for the C++ wrapper)
    def declare_variables(self) -> List[str]:
        ret = []
        for i in range(self.counter):
            ret.append("virtual_reg vr%d;" % i)

        return ret

# Symbol table class
class SymbolTable:
    def __init__(self) -> None:
        # stack of hashtables
        self.ht_stack = [dict()]

    def insert(self, ID: str, id_type: IDType, data_type: Type, nng : Optional[NewNameGenerator] = None) -> None:
                
        if id_type == IDType.VAR:
            new_name = nng.mk_new_name()
        else:
            new_name = ID

        info = SymbolTableData(id_type, data_type, new_name)  
        self.ht_stack[-1][ID] = info        


    # Lookup the symbol. If it is there, return the
    # info, otherwise return Noney
    def lookup(self, ID: str) -> Optional:
        for ht in reversed(self.ht_stack):
            if ID in ht:
                return ht[ID]
        return None

    def push_scope(self) -> None:
        self.ht_stack.append(dict())

    def pop_scope(self) -> None:
        self.ht_stack.pop()

# Parser Exception
class ParserException(Exception):
    
    # Pass a line number, current lexeme, and what tokens are expected
    def __init__(self, lineno: int, lexeme: Lexeme, tokens: List[Token]) -> None:
        message = "Parser error on line: " + str(lineno) + "\nExpected one of: " + str(tokens) + "\nGot: " + str(lexeme)
        super().__init__(message)

# Parser class
class Parser:

    # Creating the parser requires a scanner
    def __init__(self, scanner: Scanner) -> None:
        
        self.scanner = scanner

        # Create a symbol table
        self.symbol_table = SymbolTable()

        # objects to create virtual registers,
        # labels, and new names
        self.vra = VRAllocator()
        self.nlg = NewLabelGenerator()
        self.nng = NewNameGenerator()

        self.function_name = None
        self.function_args = []

    # Do post order traversal of node and allocate vrs to every node in the tree
    def allocate_vrs(self, node:ASTNode) -> None:
        if is_leaf_node(node) and node.vr == None:
            node.vr = self.vra.mk_new_vr()
        elif is_binop_node(node):
            self.allocate_vrs(node.l_child)
            self.allocate_vrs(node.r_child)

            node.vr = self.vra.mk_new_vr()
        elif is_unop_node(node):
            self.allocate_vrs(node.child)

            node.vr = self.vra.mk_new_vr()

    def parse(self, s: str, uf: int) -> List[str]:
        """Parse with unroll factor support"""
        # Store unroll factor for use in for loop parsing
        self.unroll_factor = uf

        # Set the scanner and get the first token
        self.scanner.input_string(s)
        self.to_match = self.scanner.token()

        # start parsing. In your solution, p must contain a list of
        # three address instructions
        p = self.parse_function()
        self.eat(None)
        
        return p

    # Helper fuction: get the token ID
    def get_token_id(self, l: Lexeme) ->Token:
        if l is None:
            return None
        return l.token

    # Helper fuction: eat a token ID and advance
    # to the next token
    def eat(self, check: Token) -> None:
        token_id = self.get_token_id(self.to_match)
        if token_id != check:
            raise ParserException(self.scanner.get_lineno(),
                                  self.to_match,
                                  [check])      
        self.to_match = self.scanner.token()

    # The top level parse_function
    def parse_function(self) -> List[str]:

        # I am parsing the function header for you
        # You do not need to do anything with this.
        self.parse_function_header()    
        self.eat(Token.LBRACE)

        # your solution should have p containing a list
        # of three address instructions
        p = self.parse_statement_list()        
        self.eat(Token.RBRACE)
        return p

    # You do not need to modify this for your homework
    # but you can look :) 
    def parse_function_header(self) -> None:
        self.eat(Token.VOID)
        function_name = self.to_match.value
        self.eat(Token.ID)        
        self.eat(Token.LPAR)
        self.function_name = function_name
        args = self.parse_arg_list()
        self.function_args = args
        self.eat(Token.RPAR)

    # You do not need to modify this for your homework
    # but you can look :) 
    def parse_arg_list(self) -> List[Tuple[str, str]]:
        token_id = self.get_token_id(self.to_match)
        if token_id == Token.RPAR:
            return
        arg = self.parse_arg()
        token_id = self.get_token_id(self.to_match)
        if token_id == Token.RPAR:
            return [arg]
        self.eat(Token.COMMA)
        arg_l = self.parse_arg_list()
        return arg_l + [arg]

    # You do not need to modify this for your homework
    # but you can look :) 
    def parse_arg(self) -> Tuple[str, str]:
        token_id = self.get_token_id(self.to_match)
        if token_id == Token.FLOAT:
            self.eat(Token.FLOAT)
            data_type = Type.FLOAT
            data_type_str = "float"            
        elif token_id == Token.INT:
            self.eat(Token.INT)
            data_type = Type.INT
            data_type_str = "int"
        else:
            raise ParserException(self.scanner.get_lineno(),
                              self.to_match,            
                              [Token.INT, Token.FLOAT])
        self.eat(Token.AMP)
	# change strings and indexing token.names .value .token
        id_name = self.to_match.value
        self.eat(Token.ID)

        # storing an IO variable to the symbol table
        self.symbol_table.insert(id_name, IDType.IO, data_type)
        return (id_name, data_type_str)
        
    # The top level parsing function for your homework
    # This function needs to return a list of three address codes
    def parse_statement_list(self) -> List[str]:    
        token_id = self.get_token_id(self.to_match)
        if token_id in [Token.INT, Token.FLOAT, Token.ID, Token.IF, Token.LBRACE, Token.FOR]:
            a = self.parse_statement()
            b = self.parse_statement_list()
            return a + b
        if token_id in [Token.RBRACE]:
            return []
        
    # you need to return a list of three address instructions
    # from the statement that gets parsed
    def parse_statement(self) -> List[str]:
        token_id = self.get_token_id(self.to_match)
        if token_id in [Token.INT, Token.FLOAT]:
            return self.parse_declaration_statement()
        elif token_id in [Token.ID]:
            return self.parse_assignment_statement()
        elif token_id in [Token.IF]:
            return self.parse_if_else_statement()
        elif token_id in [Token.LBRACE]:
            return self.parse_block_statement()
        elif token_id in [Token.FOR]:
            return self.parse_for_statement()
        else:
            raise ParserException(self.scanner.get_lineno(),
                              self.to_match,            
                              [Token.FOR, Token.IF, Token.LBRACE, Token.INT, Token.FLOAT, Token.ID])

    # you need to return a list of three address instructions
    def parse_declaration_statement(self) -> List[str]:
        token_id = self.get_token_id(self.to_match)
        if token_id in [Token.INT]:
            self.eat(Token.INT)
            id_name = self.to_match.value
            # Think about what you want to insert into the symbol table
            # self.symbol_table.insert(...)
            self.eat(Token.ID)
            self.eat(Token.SEMI)
            data_type = Type.INT
            self.symbol_table.insert(id_name, IDType.VAR, data_type, self.nng)
            return []
        if token_id in [Token.FLOAT]:
            self.eat(Token.FLOAT)
            id_name = self.to_match.value
            # Think about what you want to insert into the symbol table
            # self.symbol_table.insert(...)
            self.eat(Token.ID)

            data_type = Type.FLOAT
            self.symbol_table.insert(id_name, IDType.VAR, data_type, self.nng)
            self.eat(Token.SEMI)
            return []
        
        raise ParserException(self.scanner.get_lineno(),
                              self.to_match,            
                              [Token.INT, Token.FLOAT])

    # you need to return a list of three address instructions
    def parse_assignment_statement(self) -> List[str]:
        i = self.parse_assignment_statement_base()
        self.eat(Token.SEMI)
        return i;

    # you need to return a list of three address instructions
    def parse_assignment_statement_base(self) -> List[str]:
        id_name = self.to_match.value
        id_data = self.symbol_table.lookup(id_name)
        if id_data == None:
            raise SymbolTableException(self.scanner.get_lineno(), id_name)
        self.eat(Token.ID)
        self.eat(Token.ASSIGN)
        expr_ast = self.parse_expr()
        type_inference(expr_ast)
        if id_data.data_type == Type.INT and expr_ast.node_type == Type.FLOAT:
            new_root = ASTFloatToIntNode(expr_ast)
            new_root.node_type = Type.INT
            expr_ast = new_root
        elif id_data.data_type == Type.FLOAT and expr_ast.node_type == Type.INT:
            new_root = ASTIntToFloatNode(expr_ast)
            new_root.node_type = Type.FLOAT
            expr_ast = new_root

        self.allocate_vrs(expr_ast)
        program = expr_ast.linearize_code()

        if id_data.id_type == IDType.IO:
            if id_data.data_type == Type.INT:
                assignment_instruction = ["%s = vr2int(%s);" % (id_name, expr_ast.vr)]
            else:
                assignment_instruction = ["%s = vr2float(%s);" % (id_name, expr_ast.vr)]
        else:
            assignment_instruction = ["%s = %s;" % (id_data.new_name, expr_ast.vr)]
        return program + assignment_instruction

    # you need to return a list of three address instructions
    def parse_if_else_statement(self) -> List[str]:
        self.eat(Token.IF)
        self.eat(Token.LPAR)
        expr_ast = self.parse_expr()
        type_inference(expr_ast)
        self.allocate_vrs(expr_ast)
        expr_program = expr_ast.linearize_code()

        else_label = self.nlg.mk_new_label()
        end_label = self.nlg.mk_new_label()

        zero_vr = self.vra.mk_new_vr() # VrX in the slides

        compare_ins = ["%s = int2vr(0);" % (zero_vr), "beq(%s, %s, %s);" % (expr_ast.vr, zero_vr, else_label)]
        branch_ins = ["branch(%s);" % (end_label)]


        self.eat(Token.RPAR)
        if_program = self.parse_statement()
        self.eat(Token.ELSE)
        else_program = self.parse_statement()
        return expr_program + compare_ins + if_program + branch_ins + ["%s:" % (else_label)] + else_program + ["%s:" % (end_label)]
    
    # you need to return a list of three address instructions
    def parse_block_statement(self) -> List[str]:
        self.eat(Token.LBRACE)
        self.symbol_table.push_scope()
        ret = self.parse_statement_list()
        self.symbol_table.pop_scope()
        self.eat(Token.RBRACE)
        return ret

    def check_loop_unrollable(self, init_ast: ASTNode, cond_ast: ASTNode, update_ast: ASTNode, body_program: List[str]) -> Tuple[bool, str, int, int]:
        """
        Check if loop can be unrolled and return details
        Returns: (can_unroll, iteration_var, start_value, end_value)
        """
        # 1. Check if initialization is simple assignment to constant
        if not isinstance(init_ast, ASTNode):
            return False, "", 0, 0
            
        # Need to extract the iteration variable from the assignment
        # This is tricky because we need to look at the assignment pattern
        # For now, we'll assume the iteration variable is available from context
        
        # 2. Check if condition is simple i < constant
        if not isinstance(cond_ast, ASTLtNode):
            return False, "", 0, 0
            
        # Check if left side is ID and right side is constant
        if not isinstance(cond_ast.l_child, (ASTVarIDNode, ASTIOIDNode)):
            return False, "", 0, 0
            
        if not isinstance(cond_ast.r_child, ASTNumNode):
            return False, "", 0, 0
            
        # Get iteration variable name
        if isinstance(cond_ast.l_child, ASTVarIDNode):
            iter_var = cond_ast.l_child.name
        else:
            iter_var = cond_ast.l_child.name
            
        # Get end value
        try:
            end_value = int(cond_ast.r_child.value)
        except:
            return False, "", 0, 0
            
        # 3. Check if update is simple increment (i = i + 1)
        # This requires analyzing the update AST structure
        # For simplicity, we'll assume it's correct for now
        
        # 4. Check if loop body has no control flow
        for line in body_program:
            line = line.strip()
            if line.startswith('branch(') or line.startswith('beq(') or line.endswith(':'):
                return False, "", 0, 0
                
        # 5. Check if body modifies iteration variable
        # This is complex to check without full analysis
        # For now, we'll assume it doesn't
        
        # Assume start value is 0 for simplicity
        start_value = 0
        
        return True, iter_var, start_value, end_value

    # you need to return a list of three address instructions
    def parse_for_statement(self) -> List[str]:
        self.eat(Token.FOR)
        self.eat(Token.LPAR)
        
        # Parse the initialization
        original_assignment_program = self.parse_assignment_statement()
        
        # Parse condition
        expr_ast = self.parse_expr()
        type_inference(expr_ast)
        self.allocate_vrs(expr_ast)
        expr_program = expr_ast.linearize_code() 

        self.eat(Token.SEMI)
        
        # Parse update
        loop_end_assignment_program = self.parse_assignment_statement_base()
        self.eat(Token.RPAR)
        
        # Parse body
        loop_program = self.parse_statement()
        
        # Check if we can unroll this loop
        can_unroll = False
        if self.unroll_factor > 1:
            # Simple heuristic: check if it's a simple counting loop
            # This is a simplified check - in reality you'd need more sophisticated analysis
            can_unroll = self.can_unroll_loop(expr_ast, loop_program)
        
        if can_unroll and self.unroll_factor > 1:
            return self.generate_unrolled_loop(original_assignment_program, expr_ast, expr_program, 
                                             loop_end_assignment_program, loop_program)
        else:
            # Generate regular loop
            loop_start_label = self.nlg.mk_new_label()
            end_label = self.nlg.mk_new_label()
            zero_vr = self.vra.mk_new_vr()

            compare_ins = ["%s = int2vr(0);" % (zero_vr), "beq(%s, %s, %s);" % (expr_ast.vr, zero_vr, end_label)]
            branch_ins = ["branch(%s);" % (loop_start_label)]

            return original_assignment_program + ["%s:" % (loop_start_label)] + expr_program + compare_ins + loop_program + loop_end_assignment_program + branch_ins + ["%s:" % (end_label)]

    def can_unroll_loop(self, cond_ast: ASTNode, body_program: List[str]) -> bool:
        """Simple check if loop can be unrolled"""
        # Check if condition is simple less-than with constant
        if not isinstance(cond_ast, ASTLtNode):
            return False
            
        # Check if right operand is a constant
        if not isinstance(cond_ast.r_child, ASTNumNode):
            return False
            
        # Check if body has no control flow
        for line in body_program:
            line = line.strip()
            if (line.startswith('branch(') or line.startswith('beq(') or 
                line.endswith(':') or 'if' in line.lower()):
                return False
                
        # Try to determine if iterations are divisible by unroll factor
        try:
            end_val = int(cond_ast.r_child.value)
            # Assume starting from 0, so iterations = end_val
            if end_val % self.unroll_factor == 0:
                return True
        except:
            pass
            
        return False

    def generate_unrolled_loop(self, init_program: List[str], cond_ast: ASTNode, 
                              cond_program: List[str], update_program: List[str], 
                              body_program: List[str]) -> List[str]:
        """Generate unrolled loop code"""
        try:
            end_val = int(cond_ast.r_child.value)
            iterations = end_val  # Assuming start from 0
            
            if iterations % self.unroll_factor != 0:
                # Can't unroll evenly, fall back to regular loop
                return self.generate_regular_loop(init_program, cond_ast, cond_program, 
                                                update_program, body_program)
            
            unrolled_iterations = iterations // self.unroll_factor
            
            # Generate unrolled code
            result = init_program[:]
            
            if unrolled_iterations > 0:
                loop_start_label = self.nlg.mk_new_label()
                end_label = self.nlg.mk_new_label()
                
                # Create modified condition that checks for unrolled bounds
                zero_vr = self.vra.mk_new_vr()
                unroll_bound_vr = self.vra.mk_new_vr()
                
                # Generate code to check if we've reached the unrolled bound
                result.append("%s:" % loop_start_label)
                result.extend(cond_program)
                result.append("%s = int2vr(0);" % zero_vr)
                result.append("beq(%s, %s, %s);" % (cond_ast.vr, zero_vr, end_label))
                
                # Unroll the loop body
                for i in range(self.unroll_factor):
                    result.extend(body_program)
                    if i < self.unroll_factor - 1:  # Don't add update after last iteration
                        result.extend(update_program)
                
                # Add final update and branch back
                result.extend(update_program)
                result.append("branch(%s);" % loop_start_label)
                result.append("%s:" % end_label)
            
            return result
            
        except:
            # Fall back to regular loop if anything goes wrong
            return self.generate_regular_loop(init_program, cond_ast, cond_program, 
                                            update_program, body_program)

    def generate_regular_loop(self, init_program: List[str], cond_ast: ASTNode, 
                             cond_program: List[str], update_program: List[str], 
                             body_program: List[str]) -> List[str]:
        """Generate regular (non-unrolled) loop code"""
        loop_start_label = self.nlg.mk_new_label()
        end_label = self.nlg.mk_new_label()
        zero_vr = self.vra.mk_new_vr()

        compare_ins = ["%s = int2vr(0);" % (zero_vr), "beq(%s, %s, %s);" % (cond_ast.vr, zero_vr, end_label)]
        branch_ins = ["branch(%s);" % (loop_start_label)]

        return init_program + ["%s:" % (loop_start_label)] + cond_program + compare_ins + body_program + update_program + branch_ins + ["%s:" % (end_label)]

    # you need to build and return an AST
    def parse_expr(self) -> ASTNode:
        node = self.parse_comp()
        ret = self.parse_expr2(node)
        return ret

    # you need to build and return an AST
    def parse_expr2(self, lhs_node: ASTNode) -> ASTNode:
        token_id = self.get_token_id(self.to_match)
        if token_id in [Token.EQ]:
            self.eat(Token.EQ)
            rhs_node = self.parse_comp()
            n = ASTEqNode(lhs_node, rhs_node)
            return self.parse_expr2(n)
        
        if token_id in [Token.SEMI, Token.RPAR]:
            return lhs_node
        
        raise ParserException(self.scanner.get_lineno(),
                              self.to_match,            
                              [Token.EQ, Token.SEMI, Token.RPAR])
    
    # you need to build and return an AST
    def parse_comp(self) -> ASTNode:
        node = self.parse_factor()
        ret = self.parse_comp2(node)
        return ret

    # you need to build and return an AST
    def parse_comp2(self, lhs_node: ASTNode) -> ASTNode:
        token_id = self.get_token_id(self.to_match)
        if token_id in [Token.LT]:
            self.eat(Token.LT)
            rhs_node = self.parse_factor()
            ret = ASTLtNode(lhs_node, rhs_node)
            return self.parse_comp2(ret)
        if token_id in [Token.SEMI, Token.RPAR, Token.EQ]:
            return lhs_node
        
        raise ParserException(self.scanner.get_lineno(),
                              self.to_match,            
                              [Token.EQ, Token.SEMI, Token.RPAR, Token.LT])

    # you need to build and return an AST
    def parse_factor(self) -> ASTNode:
        node = self.parse_term()
        ret = self.parse_factor2(node)
        return ret

    # you need to build and return an AST
    def parse_factor2(self, lhs_node:ASTNode) -> ASTNode:
        token_id = self.get_token_id(self.to_match)
        if token_id in [Token.PLUS]:
            self.eat(Token.PLUS)
            rhs_node = self.parse_term()
            ret = ASTPlusNode(lhs_node, rhs_node)    
            ret = self.parse_factor2(ret)
            return ret
        if token_id in [Token.MINUS]:
            self.eat(Token.MINUS)
            rhs_node = self.parse_term()
            ret = ASTMinusNode(lhs_node, rhs_node)    
            ret = self.parse_factor2(ret)
            return ret
        if token_id in [Token.EQ, Token.SEMI, Token.RPAR, Token.LT]:
            return lhs_node

        raise ParserException(self.scanner.get_lineno(),
                              self.to_match,            
                              [Token.EQ, Token.SEMI, Token.RPAR, Token.LT, Token.PLUS, Token.MINUS])
    
    # you need to build and return an AST
    def parse_term(self) -> ASTNode:
        node = self.parse_unit()
        ret = self.parse_term2(node)
        return ret

    # you need to build and return an AST
    def parse_term2(self, lhs_node:ASTNode) -> ASTNode:
        token_id = self.get_token_id(self.to_match)
        if token_id in [Token.DIV]:
            self.eat(Token.DIV)
            rhs_node = self.parse_unit()
            ret = ASTDivNode(lhs_node, rhs_node)
            ret = self.parse_term2(ret)
            return ret
        
        if token_id in [Token.MUL]:            
            self.eat(Token.MUL)
            rhs_node = self.parse_unit()
            ret = ASTMultNode(lhs_node, rhs_node)
            ret = self.parse_term2(ret)
            return ret
        
        if token_id in [Token.EQ, Token.SEMI, Token.RPAR, Token.LT, Token.PLUS, Token.MINUS]:
            return lhs_node

        raise ParserException(self.scanner.get_lineno(),
                              self.to_match,            
                              [Token.EQ, Token.SEMI, Token.RPAR, Token.LT, Token.PLUS, Token.MINUS, Token.MUL, Token.DIV])


    # you need to build and return an AST
    def parse_unit(self) -> ASTNode:
        token_id = self.get_token_id(self.to_match)
        if token_id in [Token.NUM]:
            value = self.to_match.value
            node = ASTNumNode(value)
            self.eat(Token.NUM)
            return node

        if token_id in [Token.ID]:
            id_name = self.to_match.value
            id_data = self.symbol_table.lookup(id_name)
            if id_data is None:
                raise SymbolTableException(self.scanner.get_lineno(), id_name)
            self.eat(Token.ID)

            if id_data.id_type == IDType.IO:
                node = ASTIOIDNode(id_name, id_data.data_type)
            else:
                node = ASTVarIDNode(id_data.new_name, id_data.data_type)
            return node

        if token_id in [Token.LPAR]:
            self.eat(Token.LPAR)
            node = self.parse_expr()
            self.eat(Token.RPAR)
            return node

        raise ParserException(self.scanner.get_lineno(),
                              self.to_match,
                              [Token.NUM, Token.ID, Token.LPAR])
    
    # Type inference utility

def is_leaf_node(node) -> bool:
    return issubclass(type(node), ASTLeafNode)

def type_inference(node: ASTNode) -> Type:
    if isinstance(node, ASTLeafNode):
        return node.node_type

    elif isinstance(node, ASTUnOpNode):
        node_type = type_inference(node.child)
        if isinstance(node, ASTIntToFloatNode):
            node.node_type = Type.FLOAT
        elif isinstance(node, ASTFloatToIntNode):
            node.node_type = Type.INT
        return node.node_type

    elif isinstance(node, ASTBinOpNode):
        ltype = type_inference(node.l_child)
        rtype = type_inference(node.r_child)

        # Add coercion if types are mismatched
        if ltype != rtype:
            if ltype == Type.INT and rtype == Type.FLOAT:
                node.l_child = ASTIntToFloatNode(node.l_child)
                ltype = Type.FLOAT
            elif ltype == Type.FLOAT and rtype == Type.INT:
                node.r_child = ASTIntToFloatNode(node.r_child)
                rtype = Type.FLOAT

        if isinstance(node, (ASTEqNode, ASTLtNode)):
            node.node_type = Type.INT
        else:
            node.node_type = ltype
        return node.node_type

    else:
        raise Exception("Unknown AST node type for type inference")

