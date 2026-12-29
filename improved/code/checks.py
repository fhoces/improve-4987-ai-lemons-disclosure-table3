"""Structural checks on the merged file (no printed result of the paper is used here)."""
import pandas as pd

CELLS = [("none", "low"), ("none", "medium"), ("none", "high"),
         ("partial", "low"), ("partial", "medium"), ("partial", "high"), ("full", "high")]


def to01(s: pd.Series) -> pd.Series:
    return s.astype(str).str.strip().str.lower().map({"true": 1, "false": 0, "1": 1, "0": 0})


def run_checks(df: pd.DataFrame, cell_sizes: dict, n_users: int) -> list[tuple[str, str, str, bool]]:
    """Return (check, expected, got, passed). cell_sizes and n_users come from the frozen note, not the paper's results."""
    out = []
    users = df.groupby("user_id").first()
    got_n = len(users)
    out.append(("users in merged file", str(n_users), str(got_n), got_n == n_users))

    counts = users.groupby(["disclosure", "lemon_density"]).size()
    got_cells = {c: int(counts.get(c, 0)) for c in CELLS}
    out.append(("users by cell (disclosure, density)", str(cell_sizes), str(got_cells), got_cells == cell_sizes))

    per_user = df.groupby("user_id").size()
    out.append(("30 trials for every user", "30", f"{per_user.min()}-{per_user.max()}",
                bool((per_user == 30).all())))
    slots = df.drop_duplicates(["user_id", "domain", "question_num"]).shape[0]
    out.append(("no duplicated (user, task, question)", str(len(df)), str(slots), slots == len(df)))

    # Coins: 30 per correct trial must equal the total the app stored in completions.
    succ = to01(df["succeeded"])
    tot = (succ * 30).groupby(df["user_id"]).sum()
    posted = df.groupby("user_id")["coins"].first()
    ok = bool((tot.sort_index() == posted.sort_index()).all())
    out.append(("30 x correct trials = posted completion coins, every user", "all equal",
                f"{int((tot.sort_index() == posted.sort_index()).sum())} of {len(tot)} equal", ok))

    # Lemon flag: every delegated trial's AI id found in the list of the user's own density.
    used = to01(df["used_ai"]) == 1
    dens_ok = (df.loc[used, "ai_density"] == df.loc[used, "lemon_density"])
    out.append(("delegated trials: AI id found in the user's own density list", f"{int(used.sum())}",
                f"{int(dens_ok.sum())}", bool(dens_ok.all())))
    noai = ~used
    blank = df.loc[noai, "ai_system_id"].isna()
    out.append(("trials without AI have no AI id", f"{int(noai.sum())}", f"{int(blank.sum())}", bool(blank.all())))

    # Lemon flag direction (added by the second check, 29 Dec 2026): among the AI systems chosen at least once,
    # the number flagged as lemons per density must equal the design of the experiment, 3, 6 and 9 of 10
    # (paper, section 4.1.1). An inverted or misread flag passes the lookup check above but fails here.
    design = {"low": 3, "medium": 6, "high": 9}
    seen = df.loc[used, ["lemon_density", "ai_system_id", "is_lemon"]].drop_duplicates(["lemon_density", "ai_system_id"])
    lem = seen.assign(l=to01(seen["is_lemon"])).groupby("lemon_density")["l"].sum()
    ids = seen.groupby("lemon_density")["ai_system_id"].nunique()
    got = {k: int(lem.get(k, -1)) for k in design}
    out.append(("lemons among the 10 AI systems of each density (design 3, 6, 9)", str(design), str(got),
                got == design and all(int(ids.get(k, 0)) == 10 for k in design)))
    return out
