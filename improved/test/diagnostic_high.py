"""DIAGNOSTIC ONLY (log/frozen.txt point 7, run after the result; never decides the level).
High density: which removals of 2 of the 52 Partial-High users give the printed numbers, and the stand-in rule
"remove the two Partial-High users whose first recorded hover is latest".

usage: python3 test/diagnostic_high.py <out folder>
"""
import itertools
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code"))
from build_merged import build  # noqa: E402
from table3_ours import task_coins, fit  # noqa: E402


def main():
    out = Path(sys.argv[1])
    work = out / "work"
    df = build(work / "m4l_data", next((work / "m4l_code").rglob("src/data/data.json")))
    tc = task_coins(df)
    t = pd.read_csv(HERE / "targets.tsv", sep="\t", dtype=str).set_index(["model", "term"])
    ph = sorted(tc[(tc.density == "high") & (tc.disclosure == "partial")].user_id.unique())
    lines = [f"Partial-High users: {len(ph)}; pairs: {len(ph) * (len(ph) - 1) // 2}"]
    coefs, hits_coef, hits_all = [], 0, []
    for a, b in itertools.combinations(ph, 2):
        sub = tc[~tc.user_id.isin([a, b])]
        r2, _ = fit(sub, "high", ["none", "partial"])
        c = r2.params["partial"]
        coefs.append(c)
        if f"{c:.3f}" == t.loc[("High", "partial"), "coef"]:
            hits_coef += 1
            r3, _ = fit(sub, "high", ["none", "partial", "full"])
            got = (f"{r2.bse['partial']:.3f}", f"{r3.bse['partial']:.3f}", f"{r3.params['full']:.3f}", f"{r3.bse['full']:.3f}")
            want = (t.loc[("High", "partial"), "se"], t.loc[("High three-way", "partial"), "se"],
                    t.loc[("High three-way", "full"), "coef"], t.loc[("High three-way", "full"), "se"])
            if got == want:
                hits_all.append((a[:8], b[:8]))
    lines.append(f"High Partial coefficient over all pairs: min {min(coefs):.3f}, max {max(coefs):.3f}")
    lines.append(f"pairs giving the printed High coefficient: {hits_coef}")
    lines.append(f"pairs giving every printed High number (coef, both SEs, Full coef and SE): {len(hits_all)} {hits_all}")
    # stand-in rule: latest first hover
    h = pd.read_csv(work / "m4l_data" / "hovered_ai_systems_rows 2.csv")
    first = h[h.user_id.isin(ph)].groupby("user_id")["time"].min().sort_values()
    late = list(first.index[-2:])
    sub = tc[~tc.user_id.isin(late)]
    r2, _ = fit(sub, "high", ["none", "partial"])
    r3, _ = fit(sub, "high", ["none", "partial", "full"])
    lines.append(f"rule 'two latest first hovers removed' ({late[0][:8]}, {late[1][:8]}): High partial {r2.params['partial']:.3f} "
                 f"({r2.bse['partial']:.3f}); three-way partial {r3.params['partial']:.3f} ({r3.bse['partial']:.3f}), "
                 f"full {r3.params['full']:.3f} ({r3.bse['full']:.3f})")
    (out / "diagnostic_high.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
