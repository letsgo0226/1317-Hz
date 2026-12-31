# G–LANG–Ω 1.0.0 online entry
The canonical launcher remains `~/G`. Installation uses a pinned commit,
installer checksum, manifest checksum, pre/post-activation self-test,
atomic activation and backup (unrecognized existing launcher is preserved).
The compiler is a local bounded typed DSL; no eval, no external effects.
`/run return 1+2` compiles and executes an example on immutable G.
For multiline source supply a JSON-quoted source (escaped newline).
`/compile return 1+2`, `/ir`, `/tm`, `/trace` display bounded reports.
`/lang` now describes the DSL; prior `/lang CODE` remains supported.
`/status`, `/testnet` show actual network state; ordinary questions still
use authorized public retrieval only (not an LLM); persisted offline
preference respected. General web search provider is not established.
`/prove SOURCE` compares native output and the independent reference evaluator; interactive formal proving and `/bootstrap` self-hosting are unavailable.
The iPhone/iSH physical device must still report its own result.
All existing databases retained. No external paid services.
