"""One command for the whole chain.

usage: python3 code/run_all.py <inputs folder> [<output folder>]

<inputs folder> holds the three zip files of the authors' OSF project (any sub-folders):
m4l_data.zip, m4l_analysis.zip, m4l_code.zip. Output folder: ./out by default.
Steps: unpack, build the merged trial file, structural checks, the authors' three scripts unchanged,
our own Table 3, agreement of the two.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_merged import build  # noqa: E402
from checks import run_checks  # noqa: E402
from table3_ours import table3  # noqa: E402

ZIPS = {  # sha256 listed by OSF for each file
    "m4l_data.zip": "00fb3a0c3e89a9abac75ebd25b9f2e158af608bb0a74ab2cf6bd3b867ab89de4",
    "m4l_analysis.zip": "7989d634a9cad37e92c87949352445184228581cc674626c8e8a502cafd689f5",
    "m4l_code.zip": "51af2fef412ada113bdc5c095df37d23ec26b26f0dfe0287b97a0848eb46c8f2",
}
AUTHOR_SCRIPTS = ["data_cleaning_full.py", "gen_help_vars.py", "analysis_do.py"]
# Frozen sample (log/frozen.txt, point 4): completers by cell, from the app's completion rule.
FROZEN_CELLS = {("none", "low"): 50, ("none", "medium"): 50, ("none", "high"): 50, ("partial", "low"): 50,
                ("partial", "medium"): 50, ("partial", "high"): 52, ("full", "high"): 30}
FROZEN_USERS = 332
THREADS = {k: "2" for k in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                            "NUMEXPR_MAX_THREADS", "POLARS_MAX_THREADS"]}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def find_zip(root: Path, name: str) -> Path:
    hits = sorted(root.rglob(name))
    if not hits:
        sys.exit(f"STOP: {name} not found under the inputs folder")
    if sha(hits[0]) != ZIPS[name]:
        sys.exit(f"STOP: {name} does not have the sha256 listed by OSF")
    return hits[0]


def unpack(z: Path, dest: Path):
    with zipfile.ZipFile(z) as zf:
        for m in zf.infolist():
            if m.filename.startswith("__MACOSX") or m.is_dir():
                continue
            target = dest / m.filename
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(zf.read(m))


def parse_ols_blocks(text: str) -> list[dict]:
    """Read the coefficient rows of the four OLS summaries printed by analysis_do.py."""
    rows = []
    blocks = re.split(r"=== OLS \(clustered by user\) . ", text)[1:]
    labels = {"LOW density: no vs partial": "Low", "MEDIUM density: no vs partial": "Medium",
              "HIGH density: no vs partial vs full": "High three-way", "HIGH density: no vs partial": "High"}
    for b in blocks:
        head = b.splitlines()[0]
        label = next(v for k, v in labels.items() if k in head)
        nobs = int(re.search(r"No\. Observations:\s+(\d+)", b).group(1))
        for term in ["partial", "full"]:
            m = re.search(r"\[T\." + term + r"\]\s+(-?[\d.]+)\s+(-?[\d.]+)", b)
            if m:
                rows.append({"model": label, "term": term, "coef_printed": m.group(1),
                             "se_printed": m.group(2), "n": nobs})
    return rows


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    inputs = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2]).resolve() if len(sys.argv) == 3 else Path.cwd() / "out"
    work = out / "work"
    if work.exists():
        shutil.rmtree(work)
    for name in ZIPS:
        unpack(find_zip(inputs, name), work / name.replace(".zip", ""))
    data_dir = work / "m4l_data"
    app_json = next((work / "m4l_code").rglob("src/data/data.json"))
    code_dir = work / "m4l_analysis"

    # 1. merged file
    df = build(data_dir, app_json)
    run_dir = work / "run"
    run_dir.mkdir()
    df.drop(columns=["ai_density"]).to_csv(run_dir / "aggregated_result_with_permutation.csv", index=False)

    # 2. structural checks
    lines = []
    for name, exp, got, ok in run_checks(df, FROZEN_CELLS, FROZEN_USERS):
        lines.append(f"{'PASS' if ok else 'FAIL'}\t{name}\texpected {exp}\tgot {got}")

    # 3. the authors' scripts, byte for byte
    env = {**os.environ, **THREADS}
    logs = {}
    for s in AUTHOR_SCRIPTS:
        src = code_dir / s
        shutil.copy2(src, run_dir / s)
        same = sha(src) == sha(run_dir / s)
        lines.append(f"{'PASS' if same else 'FAIL'}\tauthors' script copied unchanged: {s}\tsha256 {sha(src)[:16]}")
        r = subprocess.run([sys.executable, s], cwd=run_dir, env=env, capture_output=True, text=True)
        logs[s] = r.stdout + "\n--- stderr ---\n" + r.stderr
        (out / f"authors_{s.replace('.py', '')}.log").write_text(logs[s])
        lines.append(f"{'PASS' if r.returncode == 0 else 'FAIL'}\tauthors' script ran: {s}\texit {r.returncode}")
        if r.returncode != 0:
            break

    authors = pd.DataFrame(parse_ols_blocks(logs.get("analysis_do.py", "")))
    ours = pd.DataFrame(table3(df))
    t3 = ours.merge(authors, on=["model", "term"], how="left", suffixes=("", "_authors"))
    t3.to_csv(out / "table3.tsv", sep="\t", index=False, float_format="%.6f")

    # 4. our code against the authors' script (to the digits the script prints)
    for _, r in t3.iterrows():
        if pd.isna(r.get("coef_printed")):
            lines.append(f"FAIL\tauthors' Table 3 row missing: {r['model']} {r['term']}")
            continue
        for ours_v, printed in [(r["coef"], r["coef_printed"]), (r["se"], r["se_printed"])]:
            dec = len(printed.split(".")[1]) if "." in printed else 0
            ok = abs(ours_v - float(printed)) <= 0.5 * 10 ** (-dec) + 1e-9
            lines.append(f"{'PASS' if ok else 'FAIL'}\tours vs authors' script, {r['model']} {r['term']}\t"
                         f"ours {ours_v:.6f}\tauthors' script {printed}")
        ok = int(r["n"]) == int(r["n_authors"])
        lines.append(f"{'PASS' if ok else 'FAIL'}\tN ours vs authors' script, {r['model']}\t{r['n']}\t{r['n_authors']}")
    (out / "checks.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\nTable 3 written to {out / 'table3.tsv'}")


if __name__ == "__main__":
    main()
