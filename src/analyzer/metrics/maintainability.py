

from __future__ import annotations

from dataclasses import dataclass

from radon.metrics import mi_rank, mi_visit


@dataclass
class MaintainabilityResult:
    score: float   
    rank: str     


def calculate_maintainability(source: str) -> MaintainabilityResult:
    
    try:
        score = mi_visit(source, multi=True)
    except SyntaxError:
        return MaintainabilityResult(score=0.0, rank="C")

    return MaintainabilityResult(score=score, rank=mi_rank(score))