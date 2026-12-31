# G–ONLINE–Ω 2.0.0

Unified canonical launcher `~/G` and release directory `~/.g-online`.
The original 1317 bytes are verified by SHA-256
94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a,
quine, sentinel codec and omega checks. The prior Akasha and multilingual
source components are copied without changing their bytes from the verified
public branch. No LLM, paid service or independent generative AI is installed.

## Repairing the old OFFLINE launcher

The prior screenshot is consistent with a known exact historical shell
wrapper: cd "$HOME/1317-Hz" then exec python3 G-chat.py. Actual phone files
have not been inspected; installation locally detects exact historical
launcher bytes or known prior Akasha wrappers. It never executes unknown
legacy scripts or reads DB contents during installation. For unrelated,
unrecognized or symlink launcher it refuses and preserves the original.
Directory diagnostics show path types only. A unique byte-preserving backup
of the recognized launcher is created, the pinned candidate is checked,
new release installed, and canonical pointer and launcher atomically
replaced individually with post-activation self-test and rollback on
ordinary activation failure. This is not crash-proof cross-file transaction
atomicity; power loss may require manual repair. Old files, legacy SQLite
and sidecars remain in place. No destructive deletion.

Each invocation of ~/G checks the installed manifest against its recorded
pinned digest, then hashes every listed payload before starting Python.
This detects accidental corruption, not a malicious local actor able to
change both launcher and trust record. The installer itself must be fetched
from a fixed commit and checked against externally supplied SHA-256.

## Real online status and commands

The default mode is online-intended. Actual startup attempts public HTTPS
example.org using the audited pinned transport. ONLINE_READY is emitted only
after a real successful probe; ONLINE_UNAVAILABLE records categorized DNS,
TLS, timeout or HTTP failure. OFFLINE_USER_SELECTED persists and does not
probe. /online persists online intent and retries explicitly; /offline
persists off; /status, /version, /testnet expose actual status, runtime and
launcher identity, immutable core hash, last probe and retrieval metadata,
and local memory readiness. The transport checks 2xx but does not expose
exact success status code. It uses per-socket timeouts; system DNS resolution
may itself hang and is not guaranteed to obey the overall timeout.
Three-second spacing applies within a shared transport instance. HTTP 429
stops further session probes/retrieval, no rate-limit workaround.

Public HTTPS and JSON via /web and /api, Wikipedia /wiki, /search
DuckDuckGo HTML with honest Wikipedia fallback, /lang explicit Wiki edition
(zh-Hant and zh-Hans map zh), /xref interlanguage article links, and local
G commands /self /quine /omega /seed /encode /decode /run. This is retrieval,
not translation or human-like language understanding. Source attribution
labels public data unverified; fallback does not prove general web search.

The startup discloses what query text leaves the device. Exact allowlisted
public topics and questions may auto-retrieve after disclosure, reflecting
the user's explicit ordinary-public-query authorization. /auto off disables
this; arbitrary text, APIs and URLs require individual confirmation.
Private local notes are checked first, are not sent to providers as context,
and are never auto-uploaded. This is not a general sensitive-data classifier.
A user can intentionally send confirmed text; avoid credentials or personal
details. Secret-bearing URL query parameters and nonpublic destinations are
rejected by the pinned transport.

New notes live in ~/.g-online/memory.sqlite3. Prior recognized schema records
may be searched locally via immutable read-only SQLite connections, marked
LOCAL_LEGACY_UNVERIFIED; uncheckpointed WAL updates may not appear. No old
content is migrated into canonical DB automatically. /legacy off revokes
legacy lookup, /learn, /memory, /forget ID, /correct ID text, /export (private
exclusive local notes-export.json), /clear with confirmation apply to new
canonical data only. No original legacy DB is edited, no file content is
printed by installer diagnostics. Exports are local, not uploaded.

## Verification

Run:
    (cd g_online_omega && sha256sum -c SHA256SUMS)
    python3 -B g_online_omega/test_online_unified.py
    python3 -B -m unittest discover -s g_bit_omega -p test_translator.py -v

24 actual local synthetic/local migration/runtime tests passed; 10 prior
BIT tests replayed. Prior BIT Lean 11 theorems (10 required targets plus
scan_output) were verified at CI 52897333316 and are reused, not new proofs
of HTTPS, OS or clinical semantics. Previous multilingual live results
12 Wiki language editions were confirmed across CI 52900112392 and
52900246121; earlier 429 respected, later run after backoff. The current
local actual startup attempt failed DNS, correctly ONLINE_UNAVAILABLE,
and remaining live retrieval checks NOT_RUN. See live.log. The canonical
actual live script performs fresh recognized legacy migration, launches
~/G and restarts after 3s if successful. CI also attempts real HTTPS/SEP,
GitHub JSON, Wiki/general search and public multilingual queries; its
status must be reported separately after execution. Alpine i386 compatibility
is not actual iSH verification; actual phone remains unverified.

The abstract bootstrap.tm.json describes externally supplied validation
flags, not a proof of Internet connectivity. Prior formal model theorems
BitByteRoundTrip, BitLengthCorrectness, LeadingZeroPreservation,
SymbolEncodingInjectivity, TransitionDeterminism,
SegmentedExecutionEquivalence, OutputDecodingCorrectness,
CoreImmutability, TranslationReproducibility, AuthorizationInvariant
apply only to the explicit finite bit reference model.

See verification_report.json for T01–T22 status. Do not claim successful
live retrieval, general search or actual device operation until independently
observed.
