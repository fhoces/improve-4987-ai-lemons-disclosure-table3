"""Build the authors' missing merged trial file (aggregated_result_with_permutation.csv)
from the raw tables they posted and the table of AI systems in their app code.

One row per trial. Every choice is listed in out/choices.tsv and in log/frozen.txt.
"""
import json
import sys
from pathlib import Path

import pandas as pd

USER_COLS = ["user_id", "state", "disclosure", "lemon_density", "study_id", "session_id"]
PRETASK_COLS = ["user_id", "loan_approval", "deceptive_reviews", "skin_cancer", "risk",
                "technology1", "technology2", "technology3", "technology4",
                "ai_literacy1", "ai_literacy2", "ai_literacy3", "ai_literacy4",
                "attention1", "attention2"]
DENSITY_KEY = {"low": "lowDensity", "medium": "mediumDensity", "high": "highDensity"}


def read(data_dir: Path, name: str) -> pd.DataFrame:
    f = data_dir / name
    if not f.exists():
        sys.exit(f"STOP: input missing: {name}")
    return pd.read_csv(f)


def ai_table(app_json: Path) -> pd.DataFrame:
    if not app_json.exists():
        sys.exit("STOP: input missing: src/data/data.json of the implementation code")
    d = json.loads(app_json.read_text())
    rows = []
    for dens, key in DENSITY_KEY.items():
        for s in d["ais"][key]:
            rows.append({"ai_system_id": s["id"], "ai_density": dens,
                         "is_lemon": bool(s["isLemon"]), "ai_accuracy": s["accuracy"],
                         "ai_data_quality": s["dataQuality"]})
    return pd.DataFrame(rows)


def build(data_dir: Path, app_json: Path, shift_user_key: bool = False,
          keep_all_users: bool = False, lemon_list: str | None = None) -> pd.DataFrame:
    """The three keyword switches exist only to plant errors in the tests; defaults are the frozen build."""
    users = read(data_dir, "users_rows 2.csv")[USER_COLS]
    tasks = read(data_dir, "tasks_rows 2.csv")
    compl = read(data_dir, "completions_rows 2.csv")[["user_id", "coins"]]
    resp = read(data_dir, "completion_responses_rows 2.csv")[["user_id", "response"]]
    pre = read(data_dir, "pretask_questions_rows 2.csv")[PRETASK_COLS]
    ais = ai_table(app_json)

    # Rows: trials of users with a completion row (the app writes one only after 10 trials in each task).
    if not keep_all_users:
        tasks = tasks[tasks["user_id"].isin(set(compl["user_id"]))]
    if shift_user_key:  # planted error: wrong merge key
        users = users.assign(user_id=users["user_id"].shift(1))

    df = tasks.merge(users, on="user_id", how="left", validate="many_to_one")
    df = df.merge(compl, on="user_id", how="left", validate="many_to_one")
    df = df.merge(resp, on="user_id", how="left", validate="many_to_one")
    df = df.merge(pre, on="user_id", how="left", validate="many_to_one")

    # Low-quality flag: isLemon of the chosen AI system, looked up by id.
    if lemon_list is not None:  # planted error: look up in another density's list
        ais = ais[ais["ai_density"] == lemon_list]
    df = df.merge(ais[["ai_system_id", "ai_density", "is_lemon"]], on="ai_system_id", how="left",
                  validate="many_to_one")
    return df


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: build_merged.py <data folder> <app data.json> <output csv>")
    df = build(Path(sys.argv[1]), Path(sys.argv[2]))
    out = df.drop(columns=["ai_density"])
    out.to_csv(sys.argv[3], index=False)
    print(f"merged file: {len(out)} rows, {out['user_id'].nunique()} users")


if __name__ == "__main__":
    main()
