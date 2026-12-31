from dataclasses import dataclass
@dataclass(frozen=True)
class Capability:
    authorized:bool=True
    revoked:bool=False
    max_segments:int=128
    def check(self):
        if type(self.authorized)!=bool or type(self.revoked)!=bool or not self.authorized or self.revoked or type(self.max_segments)!=int or not 1<=self.max_segments<=128:raise ValueError("capability/budget refused")
