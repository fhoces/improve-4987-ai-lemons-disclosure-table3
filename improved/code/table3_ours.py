"""Our own Table 3 code, written from the paper's description (cross-check of the authors' script).

Task coins = 30 x correct trials of a user in one task. OLS of task coins on disclosure dummies (baseline No) and task dummies,
within one density, standard errors clustered by user (statsmodels default small-sample correction).
"""
import pandas as pd
import statsmodels.formula.api as smf

from checks import to01


def task_coins(df: pd.DataFrame) -> pd.DataFrame:
    d = df.assign(correct=to01(df["succeeded"]))
    g = (d.groupby(["user_id", "domain"], as_index=False)
         .agg(task_coins=("correct", lambda x: 30 * x.sum()),
              disclosure=("disclosure", "first"), density=("lemon_density", "first")))
    return g


def fit(tc: pd.DataFrame, density: str, disclosures: list[str]):
    sub = tc[(tc["density"] == density) & (tc["disclosure"].isin(disclosures))].copy()
    sub["partial"] = (sub["disclosure"] == "partial").astype(int)
    rhs = "partial + C(domain)"
    if "full" in disclosures:
        sub["full"] = (sub["disclosure"] == "full").astype(int)
        rhs = "partial + full + C(domain)"
    res = smf.ols(f"task_coins ~ {rhs}", data=sub).fit(cov_type="cluster",
                                                       cov_kwds={"groups": pd.factorize(sub["user_id"])[0]})
    return res, sub


def table3(df: pd.DataFrame) -> list[dict]:
    tc = task_coins(df)
    rows = []
    for label, dens, discs in [("Low", "low", ["none", "partial"]), ("Medium", "medium", ["none", "partial"]),
                               ("High", "high", ["none", "partial"]),
                               ("High three-way", "high", ["none", "partial", "full"])]:
        res, sub = fit(tc, dens, discs)
        for term in ["partial", "full"]:
            if term in res.params.index:
                rows.append({"model": label, "term": term, "coef": float(res.params[term]),
                             "se": float(res.bse[term]), "n": int(res.nobs), "users": sub["user_id"].nunique()})
    return rows
