

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from radon.complexity import cc_rank, cc_visit


@dataclass
class FunctionComplexity:
    name: str
    lineno: int
    complexity: int
    rank: str  # 'A' through 'F'


@dataclass
class ComplexityResult:
    functions: List[FunctionComplexity]
    average_complexity: float
    max_complexity: int


def calculate_complexity(source: str) -> ComplexityResult:

    try:
        blocks = cc_visit(source)
    except SyntaxError:
        return ComplexityResult(functions=[], average_complexity=0.0, max_complexity=0)

    functions = [
        FunctionComplexity(
            name=block.name,
            lineno=block.lineno,
            complexity=block.complexity,
            rank=cc_rank(block.complexity),
        )
        for block in blocks
    ]

    if not functions:
        return ComplexityResult(functions=[], average_complexity=0.0, max_complexity=0)

    complexities = [f.complexity for f in functions]
    return ComplexityResult(
        functions=functions,
        average_complexity=sum(complexities) / len(complexities),
        max_complexity=max(complexities),
    )