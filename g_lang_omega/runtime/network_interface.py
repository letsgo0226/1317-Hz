"""The language VM has no network capability; canonical UI is a separate layer."""
def request(*args,**kwargs):
    raise PermissionError("Network effect unavailable inside G_LANG")
