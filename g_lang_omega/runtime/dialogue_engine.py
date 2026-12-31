"""Bounded source-as-data API; no new canonical launcher or network access."""
from ..public_api import compile_source,run_source,prove_source,grammar_text,capability_summary
def dispatch(command,source,core,authorized=True,revoked=False):
    if command=="grammar":return grammar_text()
    if command=="capabilities":return capability_summary()
    if command=="compile":return compile_source(source)
    if command=="run":return run_source(source,core,authorized,revoked)
    if command=="prove":return prove_source(source,core,authorized,revoked)
    raise ValueError("unsupported compiler command")
