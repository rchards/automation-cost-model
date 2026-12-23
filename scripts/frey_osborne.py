"""Matches Frey and Osborne's 702 scores (2010 job list) to today's O*NET jobs (2018 list)."""
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def key(title):
    return "".join(c for c in title.lower().replace(" and ", "") if "a" <= c <= "z")


def scores():
    f = pd.read_csv(ROOT / "sources" / "frey_osborne.csv")
    out = pd.DataFrame({"code": f["_ - code"].str.strip(), "title": f.occupation})
    for new, old in (("score", "probability"), ("employed_2016", "employed_may2016")):
        out[new] = pd.to_numeric(f[old].astype(str).str.replace(",", ""), errors="coerce")
    return out


def match(jobs):
    """jobs: DataFrame with code (O*NET) and name. Returns one score per job, NaN where there is none."""
    f = scores()
    score, people = dict(zip(f.code, f.score)), dict(zip(f.code, f.employed_2016.fillna(1)))
    by_title = dict(zip(f.title.map(key), f.code))
    hand = pd.read_csv(ROOT / "data" / "frey_osborne_job_match.csv", dtype=str)
    hand = dict(zip(hand.soc_2018, hand.frey_osborne_soc_2010))

    def one(code, name):
        soc = code[:7]
        k = hand.get(soc) or (soc if soc in score else None) or by_title.get(key(name))
        if not k and soc.startswith("25-1"):
            k = "25-1000"                      # all postsecondary teachers share one old score
        if not k and soc.startswith("29-12") and soc not in ("29-1291", "29-1292", "29-1299"):
            k = "29-1060"                      # all physicians and surgeons share one old score
        if not k:
            return np.nan
        ks = k.split()
        return sum(score[c] * people[c] for c in ks) / sum(people[c] for c in ks)

    return pd.Series([one(c, n) for c, n in zip(jobs.code, jobs.name)], index=jobs.index)
