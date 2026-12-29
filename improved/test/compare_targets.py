"""Compare out/table3.tsv with the printed Table 3 (test/targets.tsv, PDF page 16), by the frozen match rule:
within 4 percent and same direction, AND rounds to the printed digits (three decimals here).

usage: python3 test/compare_targets.py <out folder>
"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent


def match(ours: float, printed: str) -> bool:
    p = float(printed)
    dec = len(printed.split(".")[1])
    band = abs(ours - p) <= 0.04 * abs(p) and (ours > 0) == (p > 0)
    rounds = f"{ours:.{dec}f}" == f"{p:.{dec}f}"
    return band and rounds


def main():
    out = Path(sys.argv[1])
    t = pd.read_csv(HERE / "targets.tsv", sep="\t", dtype=str)
    o = pd.read_csv(out / "table3.tsv", sep="\t")
    lines = []
    for _, r in t.iterrows():
        x = o[(o["model"] == r["model"]) & (o["term"] == r["term"])].iloc[0]
        for what, ours, printed in [("coef", x["coef"], r["coef"]), ("se", x["se"], r["se"])]:
            ok = match(float(ours), printed)
            lines.append(f"{'MATCH' if ok else 'MISS'}\t{r['model']} {r['term']} {what}\tours {float(ours):.4f}\tprinted {printed}\t{r['role']}")
        lines.append(f"{'MATCH' if int(x['n']) == int(r['n']) else 'MISS'}\t{r['model']} N\tours {int(x['n'])}\tprinted {r['n']}\t{r['role']}")
    (out / "targets_compare.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
