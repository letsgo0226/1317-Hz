"""Type rules for the bounded G_LANG scalar subset."""
import ast
INT="Int";BOOL="Bool"
LO=-4;HI=4
def type_value(v):
    if type(v)==bool:return BOOL
    if type(v)==int and LO<=v<=HI:return INT
    raise ValueError("literal outside finite Bool/Int domain")
def annotation(n):
    if not isinstance(n,ast.Name) or n.id not in ("int","bool"):raise ValueError("declared scalar annotation required")
    return INT if n.id=="int" else BOOL
BINARY={ast.Add:"ADD",ast.Sub:"SUB",ast.Mult:"MUL"}
COMPARE={ast.Eq:"EQ",ast.NotEq:"NE",ast.Lt:"LT",ast.LtE:"LE",ast.Gt:"GT",ast.GtE:"GE"}
UNARY={ast.Not:"NOT",ast.USub:"NEG"}
def binary_type(op,a,b):
    if op in ("ADD","SUB","MUL","LT","LE","GT","GE") and a==b==INT:return INT if op in ("ADD","SUB","MUL") else BOOL
    if op in ("EQ","NE") and a==b:return BOOL
    raise ValueError("binary type mismatch")
def unary_type(op,t):
    if op=="NOT" and t==BOOL:return BOOL
    if op=="NEG" and t==INT:return INT
    raise ValueError("unary type mismatch")
