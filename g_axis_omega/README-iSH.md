# G–AXIS–Ω 1.0.0 canonical installation

One canonical ~/G runtime in ~/.g-online/current. It extends the
G–ONLINE 2.0.0 release while retaining its exact verified retrieval,
local memory, language, network and migration components. No parallel
conflicting ~/G launcher and no independent generative AI. Fresh
installation or upgrade from an existing verified canonical G-ONLINE
works after checking the candidate manifest; exact known older offline
launchers are supported as before. Unknown launchers are preserved/refused.
Old settings, SQLite, releases and backup bytes retained. AXIS forward
update pins an AXIS release commit and installer SHA; --rollback restores
an already installed verified release. Existing uninstall script removes
only recognized canonical launcher/current after explicit confirmation.

The verified single-line installation command must be populated with a
published, independently verified release commit and installer SHA; before
publication use local test mode only. Actual device iSH not accessible.
See VerifiedOneLiner.txt for release-pin placeholder (root fills after
publishing, not an actionable verified install until then).

Commands: /axis, /axis S|L|M|T|W|N, /checkpoint, /resume, /status,
/version, /testnet, /online, /offline, /lang, /xref, /wiki, /search, /web,
/api, /learn, /memory and other unchanged authorized G-ONLINE commands.
Every startup checks immutable G and actual W connectivity under online
intent; offline preference persists. ONLINE_READY requires real HTTPS.
The prior retrieval-only engine, privacy protections and no-general-web
fallback claim are unchanged.

## Evidence and reproduction
    (cd g_axis_omega && sha256sum -c SHA256SUMS)
    python3 -B -m unittest discover -s g_axis_omega -p 'test_*.py' -v
    python3 -B g_axis_omega/bootstrap.py
    lean -DwarningAsError=true g_axis_omega/g_axis_omega.lean

Actual local 14 Python tests passed. Lean 4.19.0 compiled 23 named theorems
including all 11 requested names, standard axioms propext/Quot.sound or
none; initial and final logs contain no compiler failures. Real native
identity scan 10536 cells in three windows (4096+4096+2344), state/head
rebased and exact output checked. Coordinate tests cover 42144 coordinates
with 168576 cross-shape transfers.

Actual local canonical upgrade succeeded and startup detected W with
ONLINE_UNAVAILABLE/DNS failure; no further live request attempted.
See live.log. G-ONLINE source release aabcba99b63ce89a0e8d065ec7a8090ab1545dab;
its actual independent CI 52901224141 passed canonical startup/restart
HTTPS, SEP, public GitHub JSON, Wiki, English/Traditional Chinese/German/
Japanese automatic ordinary queries and Spanish. General provider failed;
attributed Wikipedia fallback only. Ubuntu job failed on that explicit
general-provider criterion. Alpine i386 compatibility passed. This is
inherited source evidence, not new AXIS network confirmation.
AXIS CI will separately check real canonical upgrade/startup/restart;
physical iSH remains UNVERIFIED.

See axis_specification.md for precise tensor, typed operators and limits.
