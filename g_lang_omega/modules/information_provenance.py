"""Canonical deterministic evidence hashes for source/IR/native-table records."""
import hashlib,json
def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def provenance(compiled):
    return {"source_sha256":compiled["source_sha256"],"ir_sha256":digest(compiled["ir"]),"native_tables_sha256":digest(compiled["native_tables"]),"status":"GENERATED_NOT_YET_EXECUTED"}
