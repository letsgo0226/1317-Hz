# G–AXIS–Ω v1.0 specification

## Immutable bit coordinates
MSB first, exactly 10536 bits from original G, SHA-256
94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a.
Row-major, zero-based, shapes (10536), (24,439), (8,3,439),
(2,2,2,3,439) have the same product; no bit is added or removed.
For shape d and coordinate c, index folds i <- i*d_j+c_j; inverse
repeated divmod from the last coordinate. All ranks and axis bounds
validated. Projection selects exactly one bit, no interpolation.
The finite Lean model encodes 8 Booleans as one byte and proves reshape
roundtrips at ranks 2,3,5; Python exhaustively checks all coordinates of
all four shapes against actual G. Rank 1 is the original vector.

## Functional product
X=S×L×M×T×W×N is separate from bit tensor geometry. Its six values are
bounded tagged payloads (axis, data, evidence) with deterministic
tuple encoding/decoding. The concrete runtime responsibilities are:

| Axis | Input | Output / transition | Invariant & external dependency |
|---|---|---|---|
| S | fixed core bytes | hash, quine, reversible shapes | immutable G; shell+Python |
| L | finite table or fixed tiny example | bounded deterministic native result | ≤4096 symbols/rules and ≤100000 steps per native call; G.run |
| M | explicit local note/query | local SQLite record or attributed local result | no automatic upload; canonical memory and read-only legacy adapter |
| T | axis/stage within bound | atomic checkpoint and checked resume | stage ≤100000; only metadata, no privileges restored; local filesystem |
| W | approved public query | attributed public HTTPS result or real failure | user consent/allowlist, 429 stop, actual probe; prior pinned transport |
| N | Unicode text/edition | attributed retrieval display | not full language understanding or independent generative model |

AxisProjection selects tagged payload. AxisInjection replaces matching
field only. AxisTransformation uses one explicitly registered type map.
AxisComposition permits a typed chain of at most 32 operators, budget
covering every hop; any mismatch/authorization failure raises an error.
The abstract functional product is not claimed to encode all external
world states or all real memory.

## Nine typed operators
Each takes X_i × Context -> X_j. Precondition for each: input Value has
matching source axis; gate authorized=true, revoked=false, validated=true,
integer budget covering at least one hop. Postcondition: target tag
matches specified destination, data and evidence label exactly conserved.
Failure: invalid type, bound, gate or composition raises ValueError;
no side effects.

| Operator | Source -> target | Meaning of emitted candidate |
|---|---|---|
| LanguageToLogic | N→L | bounded logic candidate |
| LanguageToMemory | N→M | local note candidate |
| LanguageToNetwork | N→W | public query candidate |
| NetworkToMemory | W→M | attributed retrieval note candidate |
| NetworkToLanguage | W→N | attributed textual presentation |
| MemoryToLogic | M→L | candidate premise, not fact |
| LogicToLanguage | L→N | candidate finite result display |
| TimeToMemory | T→M | checkpoint metadata candidate |
| SelfReferenceToVerification | S→S | candidate self verification |

These are intentionally typed descriptor retags and finite composition,
not universal semantic cross-axis transformations. No save, real query,
proof or execution is inferred from retagging; actual effects occur only
through the separate canonical runtime's explicit commands and checks.
No UNVERIFIED label upgrades. Public retrieval is not verified truth.
Higher order H0=X, H(n+1)=End(Hn) is a research schema, not an implemented
infinite hierarchy: only bounded explicit sequences of registered operators
are executed, no arbitrary code evaluation or fixed point assumed.

## Checkpoints
Version/core hash, selected axis, bounded stage and UTC timestamp only.
SHA-256 over canonical JSON checks accidental corruption; a local actor
who can rewrite both data and digest is not cryptographically prevented.
Atomic replacement with fsync on file, not crash-proof transactional OS
guarantee. Resume validates schema, version, hash, stage and axis. It does
not restore network, permission or financial/medical state. No private
conversation content stored in AXIS checkpoint.
