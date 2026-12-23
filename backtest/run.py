"""Backtest: did either score predict US job changes from May 2015 to May 2025?

The tests are in PLAN.md, which was written before any employment change was computed.
"""
import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "sources"
sys.path.insert(0, str(ROOT / "scripts"))
from frey_osborne import key, scores
warnings.filterwarnings("ignore")

number = lambda s: pd.to_numeric(s.astype(str).str.replace(",", ""), errors="coerce")
xw = pd.read_excel(SRC / "soc_2010_to_2018.xlsx", header=None).iloc[9:, [0, 2]].dropna()
xw = xw.apply(lambda s: s.astype(str).str.strip())
OLD, NEW = sorted(set(xw.iloc[:, 0])), sorted(set(xw.iloc[:, 1]))


def survey(name, level):
    d = pd.read_csv(SRC / name, low_memory=False)
    d = d[d[level] == "detailed"] if level else d
    d = d.rename(columns={"Occupation Code": "OCC_CODE", "Occupation Title": "OCC_TITLE", "Employment": "TOT_EMP",
                          "Annual Median": "A_MEDIAN", "Annual Mean": "A_MEAN"})
    return pd.DataFrame({"code": d.OCC_CODE.astype(str).str.strip(), "title": d.OCC_TITLE, "people": number(d.TOT_EMP),
                         "pay": number(d.A_MEDIAN).fillna(number(d.A_MEAN))}).drop_duplicates("code")


# Smallest groups of jobs that are the same in both years: join every pair of codes in the BLS crosswalk
_parent = {}
def root(u):
    _parent.setdefault(u, u)
    while _parent[u] != u:
        u = _parent[u]
    return u
def join(u, v):
    _parent[root(u)] = root(v)


# codes that the survey made up by merging official ones
SURVEY_2015 = {"25-3097": ["25-3099"], "25-3098": ["25-3099"]}
SURVEY_2025 = {"21-1018": ["21-1011", "21-1014"], "25-2052": ["25-2055", "25-2056"],
               "25-9045": ["25-9042", "25-9043", "25-9049"], "51-2028": ["51-2022", "51-2023"],
               "53-1047": ["53-1042", "53-1043", "53-1044", "53-1049"]}
# Frey and Osborne's own merged codes
FO_MERGED = {"25-1000": [c for c in OLD if c.startswith("25-1")], "29-1060": [c for c in OLD if c.startswith("29-106")],
             "15-1150": ["15-1151", "15-1152"], "15-1179": ["15-1122", "15-1134", "15-1143"], "39-4831": ["39-4031", "11-9061"],
             "45-2090": ["45-2091", "45-2092", "45-2093", "45-2099"], "13-1078": ["13-1071", "13-1074", "13-1075"],
             "15-1799": ["15-1199"], "29-2799": ["29-2099"], "29-9799": ["29-9099", "29-9092"], "31-9799": ["31-9099", "31-9097"],
             "47-4799": ["47-4099", "47-4090"], "49-9799": ["49-9099"], "51-9399": ["51-9199"],
             "25-3999": ["25-3099", "25-3097", "25-3098", "25-3021"], "29-1111": ["29-1141"], "21-1799": ["21-1099"]}


def groups():
    a, b, b24 = survey("oews_2015.csv", "OCC_GROUP"), survey("oews_2025.csv", "O_GROUP"), survey("oews_2024.csv", None)
    for c in b.code:
        if c not in NEW and c not in SURVEY_2025:
            SURVEY_2025[c] = [k for k in NEW if k[:6] == c[:6]]
    for o, n in xw.itertuples(index=False):
        join(("old", o), ("new", n))
    for side, merged in (("old", SURVEY_2015), ("new", SURVEY_2025)):
        for c, parts in merged.items():
            for k in parts:
                join((side, c), (side, k))
    a["g"] = [root(("old", c)) for c in a.code]
    for d in (b, b24):
        d["g"] = [root(("new", c)) for c in d.code]
    f, by_code = scores(), {}
    for r in f.itertuples():
        for c in FO_MERGED.get(r.code, [r.code]):
            by_code.setdefault(c, r.score)
    by_title = dict(zip(f.title.map(key), f.score))
    a["fo"] = [by_code.get(c, by_title.get(key(t), np.nan)) for c, t in zip(a.code, a.title)]
    f["g"] = [root(("old", c)) for c in f.code]
    ours = pd.read_csv(ROOT / "data" / "job_scores.csv")
    ours["g"] = [root(("new", c[:7])) for c in ours.code]

    def average(d, v):
        d = d[d[v].notna()]
        return (d[v] * d.people).groupby(d.g).sum() / d.people.groupby(d.g).sum()

    big = a.sort_values("people").groupby("g")
    G = pd.DataFrame({"title": big.title.last(), "code": big.code.last(), "e15": a.groupby("g").people.sum(),
                      "e16": f.groupby("g").employed_2016.sum(), "e24": b24.groupby("g").people.sum(),
                      "e25": b.groupby("g").people.sum(), "n15": a.groupby("g").size(), "n25": b.groupby("g").size()})
    G["fo"], G["pay"] = average(a, "fo"), average(a, "pay")
    for new, old in (("can", "machines_can_do"), ("robot", "robots_can_do"), ("cut", "full"), ("part", "partial")):
        G[new] = average(ours, old)
    G.loc[~(G.e16 / G.e15).between(.5, 2), "e16"] = np.nan   # 2016 file covers only part of the group
    G["desk"] = G.can - G.robot
    G["log_pay"], G["major"] = np.log(G.pay), G.code.str[:2]
    return G


def window(G, start, end):
    d = G.dropna(subset=[start, end, "fo", "can", "cut", "log_pay"]).copy()
    d["y"], d["w"] = 100 * np.log(d[end] / d[start]), d[start]
    return d


def regress(d, xs, pay=False, major=False):
    X = d[xs + (["log_pay"] if pay else [])]
    if major:
        X = pd.concat([X, pd.get_dummies(d.major, drop_first=True).astype(float)], axis=1)
    m = sm.WLS(d.y, sm.add_constant(X), weights=d.w).fit(cov_type="HC1")
    return "  ".join(f"{x} {m.params[x]:+.1f} (se {m.bse[x]:.1f}, p {m.pvalues[x]:.3f})" for x in xs)


def held_back_r2(d, xs, pay=False, repeats=50):
    """Weighted R2 on jobs left out of the fit: 10 folds, repeated."""
    X = np.column_stack([np.ones(len(d))] + [d[x] for x in xs + (["log_pay"] if pay else [])])
    y, w = d.y.to_numpy(), d.w.to_numpy()
    s, out = np.sqrt(w), []
    for r in range(repeats):
        fold = np.random.default_rng(r).permutation(len(d)) % 10
        e, e0 = np.zeros(len(d)), np.zeros(len(d))
        for i in range(10):
            fit, test = fold != i, fold == i
            b = np.linalg.lstsq(X[fit] * s[fit, None], y[fit] * s[fit], rcond=None)[0]
            e[test], e0[test] = y[test] - X[test] @ b, y[test] - np.average(y[fit], weights=w[fit])
        out.append(1 - (w * e**2).sum() / (w * e0**2).sum())
    return float(np.mean(out))


if __name__ == "__main__":
    G = groups()
    for name, start, end in (("Main: May 2015 to May 2025", "e15", "e25"), ("May 2015 to May 2024", "e15", "e24"),
                             ("May 2016 to May 2025", "e16", "e25")):
        d = window(G, start, end)
        print(f"\n## {name}: {len(d)} job groups")
        for xs in (["fo"], ["cut"], ["fo", "cut"], ["can"], ["can", "cut"], ["part"], ["desk"], ["robot"]):
            print(f"{'+'.join(xs):8} alone      {regress(d, xs)}")
            print(f"{'':8} with pay   {regress(d, xs, pay=True)}")
            print(f"{'':8} same group {regress(d, xs, major=True)}")
        for xs in (["fo"], ["cut"], ["fo", "cut"], ["can"]):
            print(f"held-back R2 {'+'.join(xs):7} {held_back_r2(d, xs):.3f}   with pay {held_back_r2(d, xs, True):.3f}")
    d = window(G, "e15", "e25")
    print("\n## Robustness, main window")
    one = d.assign(w=1.0)
    trimmed = d[d.y.between(*d.y.quantile([.01, .99]))]
    single = d[(d.n15 == 1) & (d.n25 == 1)]
    for name, q in (("every job counts the same", one), ("extreme 1% dropped each end", trimmed), ("no pooled job codes", single)):
        for xs in (["fo"], ["cut"], ["fo", "cut"]):
            print(f"{name:28} {'+'.join(xs):7} alone    {regress(q, xs)}")
            print(f"{'':28} {'':7} with pay {regress(q, xs, pay=True)}")
    print("\nCoverage of 2015 employment", round(d.e15.sum() / G.e15.sum(), 3), "| all jobs grew", round(d.e25.sum() / d.e15.sum() - 1, 3))
    for x in ("fo", "can", "cut"):
        s = d.sort_values(x)
        fifth = ((s.e15.cumsum() - s.e15 / 2) / s.e15.sum() * 5).astype(int)
        print("growth % by fifth, lowest score first:", x, [round(float(100 * (g.e25.sum() / g.e15.sum() - 1)), 1) for _, g in s.groupby(fifth)])
    d.sort_values("e15", ascending=False).drop(columns=["w", "log_pay"]).round(4).to_csv(ROOT / "backtest" / "groups_2015_2025.csv", index=False)
