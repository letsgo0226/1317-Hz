from dataclasses import dataclass
@dataclass(frozen=True)
class Gate:
    authorized:bool
    revoked:bool
    validated:bool
    budget:int
    def allows(self,cost):
        return (type(self.authorized)==bool and type(self.revoked)==bool and type(self.validated)==bool
                and self.authorized and not self.revoked and self.validated
                and type(self.budget)==int and type(cost)==int and 0<=cost<=self.budget<=100000)
