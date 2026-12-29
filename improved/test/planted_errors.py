"""Planted errors: each must make at least one structural check fail.

usage: python3 test/planted_errors.py <unpacked work folder>   (out/work after code/run_all.py)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code"))
from build_merged import build  # noqa: E402
from checks import run_checks  # noqa: E402
from run_all import FROZEN_CELLS, FROZEN_USERS  # noqa: E402


def failed(df):
    return [name for name, _, _, ok in run_checks(df, FROZEN_CELLS, FROZEN_USERS) if not ok]


def main():
    work = Path(sys.argv[1])
    data_dir = work / "m4l_data"
    app_json = next((work / "m4l_code").rglob("src/data/data.json"))
    results = []
    base = build(data_dir, app_json)
    results.append(("frozen build (must pass all)", failed(base), False))
    results.append(("wrong merge key (users shifted by one row)", failed(build(data_dir, app_json, shift_user_key=True)), True))
    results.append(("wrong filter (all users with any trial)", failed(build(data_dir, app_json, keep_all_users=True)), True))
    bad = base.copy()
    bad["succeeded"] = bad["used_ai"]
    results.append(("wrong aggregation (coins from used_ai)", failed(bad), True))
    wrong = build(data_dir, app_json, lemon_list="low")
    results.append(("wrong lemon lookup (low-density list for all)", failed(wrong), True))
    inv = base.copy()
    inv["is_lemon"] = inv["is_lemon"].map({True: False, False: True})
    results.append(("inverted lemon flag (added by the second check)", failed(inv), True))
    import pandas as pd
    users = pd.read_csv(data_dir / "users_rows 2.csv")
    done = set(users.loc[users["state"] == "fully_completed", "user_id"])
    results.append(("wrong filter: state fully_completed only (added by the second check)",
                    failed(base[base["user_id"].isin(done)]), True))
    ok_all = True
    for name, fails, must_fail in results:
        ok = bool(fails) if must_fail else not fails
        ok_all &= ok
        print(f"{'PASS' if ok else 'FAIL'}\t{name}\tchecks failed: {fails if fails else 'none'}")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
