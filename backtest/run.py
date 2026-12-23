"""Backtest: did either score predict UK job changes from 2013 to 2026?

The tests are in PLAN.md, which was written before any employment change was computed.
"""
import warnings
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "source"
warnings.filterwarnings("ignore")


def relationship(sample):
    """Dual-coded people by SOC 2020 and SOC 2010 unit group, from ONS's relationship table."""
    d = pd.read_excel(SRC / "soc2020_soc2010_relationship.xlsx", sheet_name="soc2020-soc2010-map_Unit")
    d["new"] = d["SOC 2020"].ffill().str[:4]
    base = d[d["SOC 2010"].str.strip() == "Total sample"].set_index("new")
    d = d[d["SOC 2010"].str.match(r"^\d{4}", na=False)]
    n = sum(d.new.map(pd.to_numeric(base[f"{s}_{sample}_base"], errors="coerce")).fillna(0)
            * pd.to_numeric(d[f"{s}_{sample}_perc"], errors="coerce").fillna(0) for s in ("men", "women"))
    r = pd.DataFrame({"new": d.new, "old": d["SOC 2010"].str[:4], "n": n})
    r["share"] = r.n / r.groupby("old").n.transform("sum")      # where each old occupation's people went
    return r[r.n > 0]


def mean_by(d, group, value, weight):
    d = d[d[value].notna() & d[weight].notna()]
    return (d[value] * d[weight]).groupby(d[group]).sum() / d[weight].groupby(d[group]).sum()


SCORES = {"fo": "frey_osborne", "can": "machines_can_do", "cut": "full"}


def tables(sample="census"):
    s = pd.read_csv(ROOT / "data" / "job_scores.csv", dtype={"code": str}).set_index("code")
    s = s.rename(columns={v: k for k, v in SCORES.items()})
    new = pd.read_csv(SRC / "aps_soc2020.csv", dtype={"soc": str}).set_index("soc")
    old = pd.read_csv(SRC / "aps_soc2010.csv", dtype={"soc": str}).set_index("soc")
    r = relationship(sample)
    keep = ["name", "pay", *SCORES]
    moved = (r.old.map(old.y2013) * r.share).groupby(r.new).sum()
    main = new.assign(y2013=moved).join(s[keep])
    early = old.copy()
    early["name"] = early.index
    for c in ("pay", *SCORES):
        early[c] = mean_by(r.assign(v=r.new.map(s[c])), "old", "v", "n")
    return main, early


def window(d, start, end, floor=5000):
    d = d.dropna(subset=[start, end, "pay", *SCORES])
    d = d[(d[start] >= floor) & (d[end] > 0)].copy()
    d["y"], d["w"], d["log_pay"], d["major"] = 100 * np.log(d[end].astype(float) / d[start].astype(float)), d[start].astype(float), np.log(d.pay), d.index.str[0]
    return d


def pooled(d, start, end):
    """The same data in ONS's three-digit groups."""
    d = d.dropna(subset=[start, end, "pay", *SCORES]).copy()
    d["g"], d["w0"] = d.index.str[:3], d[start].astype(float)
    out = d.groupby("g")[[start, end]].sum()
    for c in ("pay", *SCORES):
        out[c] = mean_by(d, "g", c, "w0")
    return window(out, start, end)


def regress(d, xs, pay=False, major=False):
    X = d[xs + (["log_pay"] if pay else [])]
    if major:
        X = pd.concat([X, pd.get_dummies(d.major, drop_first=True).astype(float)], axis=1)
    m = sm.WLS(d.y, sm.add_constant(X), weights=d.w).fit(cov_type="HC1")
    return "  ".join(f"{x} {m.params[x]:+.1f} (se {m.bse[x]:.1f}, p {m.pvalues[x]:.3f})" for x in xs)


def held_back_r2(d, xs, pay=False, repeats=50):
    """Weighted R2 on occupations left out of the fit: 10 folds, repeated."""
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


def by_fifth(d, x, start, end):
    s = d.sort_values(x)
    fifth = ((s.w.cumsum() - s.w / 2) / s.w.sum() * 5).astype(int)
    return [round(float(100 * (g[end].sum() / g[start].sum() - 1)), 1) for _, g in s.groupby(fifth)]


if __name__ == "__main__":
    main, early = tables()
    print("2013 total before and after the move to SOC 2020:", early.y2013.sum(), round(main.y2013.sum()))
    sets = (("Main: 2013 to Jul 2025-Jun 2026", main, "y2013", "y2026"), ("2013 to 2019, SOC 2010", early, "y2013", "y2019"),
            ("2021 to Jul 2025-Jun 2026, SOC 2020", main, "y2021", "y2026"), ("Placebo: 2004 to 2013, SOC 2010", early, "y2004", "y2013"))
    for name, t, start, end in sets:
        d = window(t, start, end)
        print(f"\n## {name}: {len(d)} occupations, {d.w.sum() / t[start].sum():.1%} of people at the start, all grew {d[end].sum() / d[start].sum() - 1:.1%}")
        for xs in (["fo"], ["cut"], ["fo", "cut"], ["can"]):
            print(f"{'+'.join(xs):8} alone      {regress(d, xs)}")
            print(f"{'':8} with pay   {regress(d, xs, pay=True)}")
            print(f"{'':8} same group {regress(d, xs, major=True)}")
        for xs in (["fo"], ["cut"], ["fo", "cut"], ["can"]):
            print(f"held-back R2 {'+'.join(xs):7} {held_back_r2(d, xs):.3f}   with pay {held_back_r2(d, xs, True):.3f}")
        for x in SCORES:
            print("growth % by fifth, lowest score first:", x, by_fifth(d, x, start, end))
        h = d[d.fo > .7]
        print(f"jobs they scored over 0.7 grew {h[end].sum() / h[start].sum() - 1:.1%}; share of those people in jobs that halved {h.w[h[end] < h[start] / 2].sum() / h.w.sum():.1%}")
    print("\n## Robustness, main window")
    d = window(main, "y2013", "y2026")
    lfs = window(tables("lfs")[0], "y2013", "y2026")
    minor = pooled(main, "y2013", "y2026")
    checks = (("every occupation counts the same", d.assign(w=1.0)), ("extreme 1% dropped each end", d[d.y.between(*d.y.quantile([.01, .99]))]),
              ("shares from the LFS sample", lfs), (f"{len(minor)} three-digit groups", minor))
    for name, q in checks:
        for xs in (["fo"], ["cut"], ["fo", "cut"]):
            print(f"{name:32} {'+'.join(xs):7} alone    {regress(q, xs)}")
            print(f"{'':32} {'':7} with pay {regress(q, xs, pay=True)}")
        print(f"{'':32} held-back R2: fo {held_back_r2(q, ['fo']):.3f}, both {held_back_r2(q, ['fo', 'cut']):.3f}; with pay {held_back_r2(q, ['fo'], True):.3f}, {held_back_r2(q, ['fo', 'cut'], True):.3f}")
    d.sort_values("y2013", ascending=False).drop(columns=["w", "log_pay"]).round(4).to_csv(ROOT / "backtest" / "occupations_2013_2026.csv")
