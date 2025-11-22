import re
from functools import reduce
from time import time
import argparse
import pdb
import sys
sys.path.append("../part2/")
from tokens import tokens,Token,Lexeme
from typing import Callable,List,Tuple,Optional

# No line number this time
class ScannerException(Exception):
    pass

class SOSScanner:
    def __init__(self, tokens: List[Tuple[Token, str, Callable[[Lexeme], Lexeme]]]) -> None:
        self.actions = {}
        regex_parts = []

        for token_tuple in tokens:
            token_type = token_tuple[0]
            pattern = token_tuple[1]
            action = token_tuple[2]
            group_name = token_type.name

            self.actions[group_name] = (token_type, action)
            regex_parts.append(f"(?P<{group_name}>{pattern})")

        self.master_regex = re.compile("|".join(regex_parts))

    def input_string(self, input_string: str) -> None:
        self.istring = input_string

    def token(self) -> Optional[Lexeme]:
        while self.istring:
            match = self.master_regex.match(self.istring)
            if not match:
                raise ScannerException()

            matched_token = None
            for groupname, value in match.groupdict().items():
                if value:
                    token_type, action = self.actions[groupname]
                    matched_token = (token_type, value, action)
                    break

            if matched_token is None:
                raise ScannerException()

            token_type, lexeme_str, action = matched_token
            ret = action(Lexeme(token_type, lexeme_str))
            self.istring = self.istring[len(lexeme_str):]

            if ret.token != Token.IGNORE:
                return ret

        return None

if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument('file_name', type=str)
    parser.add_argument('--verbose', '-v', action='store_true')
    args = parser.parse_args()
    
    f = open(args.file_name)    
    f_contents = f.read()
    f.close()

    verbose = args.verbose

    s = SOSScanner(tokens)
    s.input_string(f_contents)

    start = time()
    while True:
        t = s.token()
        if t is None:
            break
        if (verbose):
            print(t)
    end = time()
    print("time to parse (seconds): ",str(end-start))  