# Types
Two scalar types Bool and Int[-4,4]. bool is not int. Literals are checked;
unary negation preserves Int (overflow fails), not requires Bool. Arithmetic
and integer ordering require Int operands. Equality requires matching type.
Short-circuit and/or require Bool operands and compile to explicit BRANCH
and COPY so nonselected runtime overflow is not evaluated. Assignment
preserves type. Branch/loop condition Bool. Functions have annotated scalar
parameters/results and one return expression; each body typechecked even
if unused, calls inlined only acyclic. Finite literal selection requires
homogeneous elements and constant in-range index; all elements evaluated.
Lean TypeSoundness proves its explicit typed sublanguage (Bool, finite
Int addition, Boolean not): successful evaluation has declared type.
No theorem claims type safety of arbitrary Python or full implemented syntax.
