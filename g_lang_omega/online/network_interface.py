"""Delegate to existing canonical validated transport (no new network bypass)."""
def status(chat):
    return {"mode":chat.mode,"probe_time":chat.probe_time,"provider":chat.provider,"last_provider":chat.last_provider}
def query(chat,text):
    return chat.web("wiki",text)
