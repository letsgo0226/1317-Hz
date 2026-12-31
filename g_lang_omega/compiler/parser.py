import ast
from .lexer import lex
def parse(source):
    lex(source)
    try:tree=ast.parse(source,mode="exec")
    except (SyntaxError,RecursionError,ValueError) as e:raise ValueError("syntax error") from e
    if sum(1 for _ in ast.walk(tree))>256:raise ValueError("AST budget")
    return tree
