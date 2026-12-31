# Bounded native operational semantics and segmentation
Registers form contiguous tape positions 0..R-1; host initial tape all
zeros (blank/uninitialized). Symbols: 0 blank, 1 false, 2 true, 3..11
integer -4..4 by value+7. Distinct types and blank are disjoint.
G.run [q,h,t,r,n] receives 0 initial q/head, dense register tape, generated
row list [q,read,q',write,move] with move in -1,0,1. All rows deterministic,
≤4096 rows; table construction branches on actual finite operand symbols.
Arithmetic finite lookup table is generated at compile time for every
possible operand pair, not computed from evaluated program input. Writes
use actual reached native states and table output. Terminal q1 success,
q2 true branch, q3 false branch, q4 runtime error. No terminal rules.
Host validates halted output and exact contiguous tape shape and write
scope. Each segment resets h=0 and carries tape + explicit IR PC; not a
general arbitrary TM checkpoint or arbitrary sparse-window coinduction.
Segment bound = 4*R+16 native reserved transitions; actual native count
unavailable from G.run. The host reports upper bound, not exact step count.
Max 128 IR segments; exhaustion aborts with no result. Native initial
tape ≤48 far below G4096; args ≤100000 bytes; subprocess timeout 12s.
No guarantee on aggregate elapsed time beyond finite segment/time bounds.

Independent reference interpreter evaluates checked source AST without IR
or table; compiler first validates grammar/types. Independent finite table
model checked 729 operand/operator cases (9×9×9); five actual direct native
cases checked against the model and 22 programs against reference.
