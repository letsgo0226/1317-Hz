from dataclasses import dataclass
@dataclass(frozen=True)
class Instruction:
    op:str
    args:tuple
@dataclass(frozen=True)
class Program:
    instructions:tuple
    reg_types:tuple
    result_type:str
    source_sha256:str
