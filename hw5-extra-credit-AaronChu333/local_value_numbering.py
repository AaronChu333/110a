import re
from collections import defaultdict

def LVN(program):
    new_program = []
    new_vars = []
    replaced_count = 0
    
    # Split into basic blocks
    basic_blocks = split_into_basic_blocks(program)
    
    for block in basic_blocks:
        # Process each basic block
        numbered_block, block_vars, block_replaced = process_basic_block(block)
        new_program.extend(numbered_block)
        new_vars.extend(block_vars)
        replaced_count += block_replaced
    
    return new_program, new_vars, replaced_count

def split_into_basic_blocks(program):
    blocks = []
    current_block = []
    
    for line in program:
        stripped = line.strip()
        # Check if line is a label or branch
        if stripped.endswith(':') or stripped.startswith('branch(') or stripped.startswith('beq('):
            if current_block:
                blocks.append(current_block)
                current_block = []
            blocks.append([line])
        else:
            current_block.append(line)
    
    if current_block:
        blocks.append(current_block)
    
    return blocks

def process_basic_block(block):
    if len(block) == 0 or block[0].strip().endswith(':') or \
       block[0].strip().startswith('branch(') or block[0].strip().startswith('beq('):
        return block, [], 0
    
    value_table = {}
    var_map = {}
    new_block = []
    new_vars = []
    replaced_count = 0
    counter = 0
    
    # First pass: collect all virtual registers
    vr_set = set()
    for line in block:
        stripped = line.strip()
        if '=' in stripped:
            dest = stripped.split('=')[0].strip()
            if is_virtual_reg(dest):
                vr_set.add(dest)
    
    # Second pass: process instructions
    for line in block:
        stripped = line.strip()
        if '=' not in stripped:
            new_block.append(line)
            continue
            
        dest, rest = stripped.split('=', 1)
        dest = dest.strip()
        rest = rest.strip()
        
        if not is_virtual_reg(dest):
            new_block.append(line)
            continue
            
        # Parse instruction
        op, args = parse_instruction(rest)
        if op is None:
            new_block.append(line)
            continue
            
        # Get value numbers for args
        numbered_args = []
        for arg in args:
            if arg in var_map:
                numbered_args.append(var_map[arg])
            else:
                numbered_args.append(arg)
        
        # Create value key
        if op in ['addi', 'muli'] and len(numbered_args) == 2:
            # Handle commutativity for addi and muli
            if numbered_args[0] > numbered_args[1]:
                value_key = (op, numbered_args[1], numbered_args[0])
            else:
                value_key = (op, numbered_args[0], numbered_args[1])
        else:
            value_key = (op,) + tuple(numbered_args)
        
        # Check if we've seen this value before
        if value_key in value_table:
            # Replace with copy operation
            existing_var = value_table[value_key]
            new_block.append(f"{dest} = {existing_var};")
            var_map[dest] = var_map.get(existing_var, existing_var)
            replaced_count += 1
        else:
            # Add to value table
            value_table[value_key] = dest
            var_map[dest] = f"{dest}_{counter}"
            counter += 1
            
            # Reconstruct instruction with original args (not numbered)
            new_instr = f"{dest} = {op}({', '.join(args)});"
            new_block.append(new_instr)
    
    # Add variable declarations for numbered vars
    for vr in vr_set:
        if vr in var_map:
            new_vars.append(f"virtual_reg {var_map[vr]};")
    
    return new_block, new_vars, replaced_count

def is_virtual_reg(var):
    return var.startswith('vr') or var.startswith('_new_name')

def parse_instruction(s):
    s = s.strip()
    if not s.endswith(';'):
        return None, []
    
    s = s[:-1].strip()  # Remove semicolon
    if '(' not in s or ')' not in s:
        return None, []
    
    op = s.split('(')[0].strip()
    args_str = s[len(op)+1:-1]
    args = [arg.strip() for arg in args_str.split(',')]
    
    return op, args