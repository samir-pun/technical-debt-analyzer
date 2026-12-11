

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Smell:
    file: str          
    line: int           
    type: str           
    severity: str        
    explanation: str     