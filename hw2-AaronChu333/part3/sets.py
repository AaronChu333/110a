def main():
    # {Rule number: (FIRST set, FOLLOW set)}
    sets = {
        0: ({"INT", "FLOATTYPE", "ID", "IF", "FOR", "LBRACE"}, {"$end"}),
        1: ({"INT", "FLOATTYPE", "ID", "IF", "FOR", "LBRACE"}, {"$end"}),
        2: ({"INT", "FLOATTYPE", "ID", "IF", "FOR", "LBRACE"}, {"RBRACE", "$end"}),
        3: ({"INT", "FLOATTYPE", "ID", "IF", "FOR", "LBRACE"}, {"RBRACE", "$end"}),
        4: ({"",}, {"RBRACE", "$end"}),
        5: ({"INT", "FLOATTYPE"}, {"INT", "FLOATTYPE", "ID", "IF", "FOR", "LBRACE", "RBRACE", "ELSE", "$end"}),
        6: ({"ID"}, {"INT", "FLOATTYPE", "ID", "IF", "FOR", "LBRACE", "RBRACE", "ELSE", "$end"}),
        7: ({"IF"}, {"INT", "FLOATTYPE", "ID", "IF", "FOR", "LBRACE", "RBRACE", "ELSE", "$end"}),
        8: ({"FOR"}, {"INT", "FLOATTYPE", "ID", "IF", "FOR", "LBRACE", "RBRACE", "ELSE", "$end"}),
        9: ({"LBRACE"}, {"INT", "FLOATTYPE", "ID", "IF", "FOR", "LBRACE", "RBRACE", "ELSE", "$end"}),
        10: ({"INT"}, {"ID"}),
        11: ({"FLOATTYPE"}, {"ID"}),
        12: ({"ID"}, {"SEMI"}),
        13: ({"ID"}, {"RPAREN"}),
        14: ({"IF"}, {"INT", "FLOATTYPE", "ID", "IF", "FOR", "LBRACE", "RBRACE", "ELSE", "$end"}),
        15: ({"FOR"}, {"INT", "FLOATTYPE", "ID", "IF", "FOR", "LBRACE", "RBRACE", "ELSE", "$end"}),
        16: ({"LBRACE"}, {"INT", "FLOATTYPE", "ID", "IF", "FOR", "LBRACE", "RBRACE", "ELSE", "$end"}),
        17: ({"NUMBER", "FLOAT", "ID", "LPAREN"}, {"SEMI", "RPAREN"}),
        18: ({"NUMBER", "FLOAT", "ID", "LPAREN"}, {"SEMI", "RPAREN"}),
        19: ({"NUMBER", "FLOAT", "ID", "LPAREN"}, {"SEMI", "RPAREN"}),
        20: ({"NUMBER", "FLOAT", "ID", "LPAREN"}, {"SEMI", "RPAREN"}),
        21: ({"NUMBER", "FLOAT", "ID", "LPAREN"}, {"EQUALITY", "LESS_THAN", "SEMI", "RPAREN"}),
        22: ({"PLUS"}, {"EQUALITY", "LESS_THAN", "SEMI", "RPAREN"}),
        23: ({"MINUS"}, {"EQUALITY", "LESS_THAN", "SEMI", "RPAREN"}),
        24: ({"",}, {"EQUALITY", "LESS_THAN", "SEMI", "RPAREN"}),
        25: ({"NUMBER", "FLOAT", "ID", "LPAREN"}, {"PLUS", "MINUS", "EQUALITY", "LESS_THAN", "SEMI", "RPAREN"}),
        26: ({"TIMES"}, {"PLUS", "MINUS", "EQUALITY", "LESS_THAN", "SEMI", "RPAREN"}),
        27: ({"DIVIDE"}, {"PLUS", "MINUS", "EQUALITY", "LESS_THAN", "SEMI", "RPAREN"}),
        28: ({"",}, {"PLUS", "MINUS", "EQUALITY", "LESS_THAN", "SEMI", "RPAREN"}),
        29: ({"NUMBER"}, {"TIMES", "DIVIDE", "PLUS", "MINUS", "EQUALITY", "LESS_THAN", "SEMI", "RPAREN"}),
        30: ({"FLOAT"}, {"TIMES", "DIVIDE", "PLUS", "MINUS", "EQUALITY", "LESS_THAN", "SEMI", "RPAREN"}),
        31: ({"ID"}, {"TIMES", "DIVIDE", "PLUS", "MINUS", "EQUALITY", "LESS_THAN", "SEMI", "RPAREN"}),
        32: ({"LPAREN"}, {"TIMES", "DIVIDE", "PLUS", "MINUS", "EQUALITY", "LESS_THAN", "SEMI", "RPAREN"})
    }

    print("Rule Number | FIRST Sets    | FOLLOW Sets")
    print("-" * 50)

    for rule_number, (first_set, follow_set) in sets.items():
        first_formatted = ', '.join(sorted(s for s in first_set if s))
        follow_formatted = ', '.join(sorted(s for s in follow_set if s))
        print(f"{rule_number:12} | {first_formatted:15} | {follow_formatted}")

if __name__ == "__main__":
    main()
