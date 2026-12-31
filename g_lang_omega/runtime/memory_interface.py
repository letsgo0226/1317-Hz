"""No filesystem, SQLite or external memory effect from source programs."""
def request(*args,**kwargs):
    raise PermissionError("Persistent memory effect unavailable inside G_LANG")
