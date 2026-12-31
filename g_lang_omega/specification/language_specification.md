# G–LANG–Ω v1.0.0 bounded executable subset

Immutable G: 1317 bytes, SHA-256
94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a.
The G_LANG parser uses Python AST syntax as inert data, not Python execution.
No eval, exec, imported user modules, open, eval-generated code or host OS
commands. Supported source has optional typed pure single-return function
definitions, scalar assignments, if/else, while, and final return expression.
Variable declarations must occur before entering branches/loops; later
assignment must preserve type. Nonrecursive function calls inline the
typed body; recursion and arbitrary runtime CALL frames not implemented.
Homogeneous finite tuple/list literal of 1–8 scalar expressions can be
selected only by nonnegative constant index. There are no general mutable
arrays, user-defined types, dynamic index, records or arbitrary Python.

Bool True/False, checked bounded Int [-4,4], +,-,*, unary negation,
same-type equality/inequality, integer order, Boolean not and short-circuit
and/or. Arithmetic overflow, unsupported AST nodes, missing annotations,
type mismatch, out-of-bound literal, malformed input fail closed.
Integer division, floating point, exceptions, arbitrary recursion,
other source-language interoperability and self-hosting are unsupported.
compiler.g is an executable bounded G_LANG specimen exercising function
and loop, NOT a compiler written in itself. No universal full compiler
or independent AI claimed.

IR: WRITE constant, COPY, UNARY, BINARY, COMPARE, BRANCH, JUMP, RETURN.
READ and MOVE are realized as actual native table transitions within
instruction segments; native halt is absence of rule at designated terminal
state. ENCODE/DECODE implemented in host typed symbol codec, not separate
source instructions. CALL modeled by compile-time pure inlining only.
A full general READ/WRITE/MOVE/BRANCH/JUMP/CALL/RETURN/COPY/COMPARE/
ENCODE/DECODE/HALT instruction set is not claimed.

## Real execution
Lexer/token limits → parser/AST bounds → typed IR → generated deterministic
native transition table per IR instruction → actual G.run on immutable
core → verified terminal state/head/tape continuation → result.
Host owns IR program counter; G tables perform register arithmetic,
reads, writes, comparisons and branch selection. Host jump targets derive
from emitted IR and native q. Native output must halt, return q∈{1,2,3},
head zero, preserve register positions/types and not change unexpected
cells. ERROR=4 rejects overflow or uninitialized read without returning
a successful result. No arbitrary generated shell program.
See native_semantics.md.

Flat lang_core.py is deterministic concatenation of trusted reviewed
implementation modules for existing canonical installer; build_flat.py
reproduces bytes. This is not self-hosting nor automatic program invention.
The canonical UI has separate inherited public HTTPS and local memory
capabilities; source programs do not inherit them.
