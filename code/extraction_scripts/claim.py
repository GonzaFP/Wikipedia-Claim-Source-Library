from dataclasses import dataclass


@dataclass
class Claim:
    sentence:str
    ref_ids:list
    context:str