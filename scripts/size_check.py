"""
size_check.py

Is the risk score mostly a proxy for file size?

Prints Spearman rank correlations between size, smell count and risk score,
how many files hit the smell-count cap, and how many HIGH files are tests.

Run from the project root:
    python3 -m scripts.size_check [folder]
"""

from __future__ import annotations

import sys

from scipy.stats import spearmanr

from src import config
from src.pipeline import predict_project


def rho(a, b) -> float:
    return float(spearmanr(a, b).statistic)


def is_test(file_info: dict) -> bool:
    parts = file_info["file"].split("/")
    return any(p in ("tests", "test") for p in parts[:-1]) or parts[-1].startswith("test_")


def main(path: str) -> None:
    result = predict_project(path)
    files = result["files"]
    if len(files) < 3:
        print("Need at least 3 analysed files.")
        return

    loc = [f["loc"] for f in files]
    smells = [f["code_smells"] for f in files]
    score = [f["composite_score"] for f in files]
    capped = sum(1 for s in smells if s >= config.SMELL_COUNT_CAP)

    print(f"Project: {result['project_name']}  ({len(files)} files)")
    print(f"Spearman, size (LOC) vs smell count: {rho(loc, smells):.3f}")
    print(f"Spearman, size (LOC) vs risk score:  {rho(loc, score):.3f}")
    print(f"Spearman, smell count vs risk score: {rho(smells, score):.3f}")
    print(f"Files at the smell-count cap ({config.SMELL_COUNT_CAP}+ smells): {capped} of {len(files)}")

    for name, group in (
        ("test files", [f for f in files if is_test(f)]),
        ("other files", [f for f in files if not is_test(f)]),
    ):
        high = sum(1 for f in group if f["risk_label"] == "HIGH")
        print(f"{name}: {len(group)} files, {high} HIGH")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "sample_projects")
    