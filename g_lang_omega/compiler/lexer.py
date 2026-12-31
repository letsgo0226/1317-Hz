"""Bounded lexical front end using Python tokenizer, never execution."""
import io,tokenize
MAX_SOURCE=4096
def lex(source):
    if type(source)!=str or len(source.encode("utf-8"))>MAX_SOURCE or "\x00" in source:
        raise ValueError("source bound")
    try:tokens=tuple(tokenize.generate_tokens(io.StringIO(source).readline))
    except (tokenize.TokenError,IndentationError) as e:raise ValueError("lexical error") from e
    if len(tokens)>1024:raise ValueError("token budget")
    return tokens
