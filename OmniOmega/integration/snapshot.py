"""Bounded data-only revision snapshots, never a permission or deployment backup."""
import hashlib,json
class Snapshots:
    def __init__(self):self._snapshots={}
    def save(self,version,value):
        if type(version) is not int or version<0 or version in self._snapshots:raise ValueError("unique revision")
        if len(self._snapshots)>=16:raise ValueError("snapshot count cap")
        raw=json.dumps(value,sort_keys=True,ensure_ascii=True,allow_nan=False).encode()
        if len(raw)>4096:raise ValueError("snapshot size cap")
        self._snapshots[version]=(raw,hashlib.sha256(raw).hexdigest())
        return self._snapshots[version][1]
    def recover(self,version,digest,*,current_authorization,independent_review):
        if current_authorization is not True or independent_review is not True:raise PermissionError("current review required")
        raw,record=self._snapshots[version]
        if record!=digest or hashlib.sha256(raw).hexdigest()!=digest:raise ValueError("digest mismatch")
        return {"data":json.loads(raw),"authorization":"NOT_RESTORED","deployment":False}
