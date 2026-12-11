

from __future__ import annotations

from dataclasses import dataclass

from radon.raw import analyze


@dataclass
class LocResult:
    total_loc: int          
    lloc: int                
    sloc: int               
    comments: int             
    single_comments: int       
    multi_comments: int        
    blank_loc: int             


def calculate_loc(source: str) -> LocResult:
    
    try:
        raw = analyze(source)
    except SyntaxError:
        return LocResult(0, 0, 0, 0, 0, 0, 0)

    return LocResult(
        total_loc=raw.loc,
        lloc=raw.lloc,
        sloc=raw.sloc,
        comments=raw.comments,
        single_comments=raw.single_comments,
        multi_comments=raw.multi,
        blank_loc=raw.blank,
    )