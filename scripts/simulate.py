"""Ranges for every UK occupation: 4,000 runs of the task model with every uncertain input drawn from a range.

Writes site/risk.json (what the page reads) and data/job_scores.csv (the same, with headings).
Half the variance of each input is shared by all jobs and half is the job's own.
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import norm, spearmanr, triang
from frey_osborne import uk_scores

ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT / "site" / "data.json").read_text())
J = pd.DataFrame(D["jobs"], columns="code name family pay people part part_i robot robot_i cannot cannot_i".split())
N, PEOPLE, PAY = len(J), J.people.to_numpy(float), J.pay.to_numpy(float)
WAGE = PAY * 1.3                                    # National Insurance, pension and paid leave, an assumption
DOLLARS = 1.34                                      # dollars per pound
MIXED, CAN, CANNOT = (J[c].to_numpy(float) for c in ("part", "robot", "cannot"))
RB = D["robot"]
_t = [t for t in D["tasks"] if t[3] is not None or t[6] is not None]
JOB, SHARE = np.array([t[0] for t in _t]), np.array([t[1] for t in _t])
_e = [t[3:6] if t[3] is not None else t[6:9] for t in _t]   # everyday, or demanding where there is no everyday result
HOURS, LEFT, MISTAKES = np.array(_e, float).T
LEFT = LEFT / 60
COMPUTER = np.bincount(JOB, SHARE, N)


def tri(u, low, mode, high):
    return triang.ppf(u, (mode - low) / (high - low), low, high - low)


def uni(u, low, high):
    return low + (high - low) * u


def draw(seed, runs, take_up=(.2, 1), mixed=(0, 1), robots=True, years=(10, 20)):
    """Returns two runs x jobs arrays: hours cut for the same output, and after demand responds."""
    rng = np.random.default_rng(seed)
    same, after = np.empty((runs, N)), np.empty((runs, N))
    add = lambda v: np.bincount(JOB, SHARE * v, N)
    for r in range(runs):
        z = np.sqrt(.5) * rng.standard_normal((15, 1)) + np.sqrt(.5) * rng.standard_normal((15, N))
        U = norm.cdf(z)
        review, strict, gather = tri(U[0], .05, .27, .6), tri(U[1], 1, 2.1, 5), tri(U[2], .14, .19, .26)
        brief, size, miss = tri(U[3], 5, 15, 45) / 60, .2 * 6 ** U[4], tri(U[5], 0, 1, 500) / DOLLARS
        bill, sigma, eta = tri(U[6], 1, 5, 10) / DOLLARS, uni(U[7], .1, .95), uni(U[8], .2, 2)
        take, mix = uni(U[9], *take_up), uni(U[10], *mixed)
        # each tested computer task: human time and full cost with AI, as shares of doing it by hand
        q = lambda x: x[JOB]
        h = HOURS * q(size)
        whole = h * (1 + q(gather))
        human = (h * (q(gather) + q(review)) + q(brief) + LEFT * q(strict) * q(size)) / whole
        cost = human + (q(bill) + MISTAKES * q(size) * q(miss)) / (whole * q(WAGE))
        use = cost < 1
        cost, human = np.where(use, cost, 1), np.where(use, human, 1)
        t = q(take) * use
        used, C, S = add(t), add(t * cost ** (1 - q(sigma))), add(t * human * cost ** -q(sigma))
        # computer part of mixed tasks: a drawn share of it goes like the job's tested tasks
        mean_c, mean_h = (SHARE * cost).sum() / SHARE.sum(), (SHARE * human).sum() / SHARE.sum()
        has = COMPUTER > 0
        c = np.divide(add(cost), COMPUTER, out=np.full(N, mean_c), where=has)
        hh = np.divide(add(human), COMPUTER, out=np.full(N, mean_h), where=has)
        w = MIXED * mix * take
        used, C, S = used + w, C + w * c ** (1 - sigma), S + w * hh * c ** -sigma
        if robots:
            y = years[0] + (years[1] - years[0]) * U[11, 0]
            fall, learn = tri(U[12], 0, .03, .12), tri(U[13], .01, .02, .04)
            mu = (RB["mu"] + .3 * norm.ppf(np.clip(U[14], 1e-6, 1 - 1e-6))
                  - np.log(PAY / RB["wage"]) + y * np.log(1 - fall))
            s = RB["s"]
            cheaper = norm.cdf(-mu / s)
            rc = np.maximum(np.exp(mu + s * s / 2) * norm.cdf(-(mu + s * s) / s) / np.maximum(cheaper, 1e-12), .02)
            w = (CAN + CANNOT * (1 - (1 - learn) ** y)) * cheaper * take
            used, C = used + w, C + w * rc ** (1 - sigma)
        C, S = C + 1 - used, S + 1 - used
        price = C ** (1 / (1 - sigma))
        same[r], after[r] = 1 - S * price ** sigma, 1 - S * price ** (sigma - eta)
    return same, after


if __name__ == "__main__":
    J["frey_osborne"] = uk_scores(J.code)
    J["machines_can_do"] = (COMPUTER + MIXED + CAN).clip(max=1)
    J["robots_can_do"] = CAN
    total = lambda a: np.quantile((a * PEOPLE).sum(1) / PEOPLE.sum(), [.1, .5, .9]).round(3)
    known = J.frey_osborne.notna()
    for name, args in (("partial", dict(seed=1)), ("full", dict(seed=2, take_up=(1, 1), mixed=(1, 1)))):
        same, after = draw(runs=4000, **args)
        J[name] = np.median(same, 0)
        J[name + "_low"], J[name + "_high"] = np.quantile(same, [.1, .9], 0)
        J[name + "_over_25"], J[name + "_over_50"] = (same > .25).mean(0), (same > .5).mean(0)
        print(name, "hours cut", total(same), "after demand", total(after),
              "rank correlation with Frey-Osborne", round(spearmanr(J.frey_osborne[known], J[name][known])[0], 3))
    print("machines can do", round(np.average(J.machines_can_do, weights=PEOPLE), 3),
          "| people in jobs over 0.7", round(PEOPLE[J.machines_can_do > .7].sum() / PEOPLE.sum(), 3),
          "| people in jobs Frey and Osborne put over 0.7", round(PEOPLE[J.frey_osborne > .7].sum() / PEOPLE[known].sum(), 3),
          "| scored", round(PEOPLE[known].sum() / PEOPLE.sum(), 4),
          "| rank correlation", round(spearmanr(J.frey_osborne[known], J.machines_can_do[known])[0], 3))
    order = np.argsort(PAY, kind="stable")
    fifth = np.empty(N, int)
    fifth[order] = np.minimum((np.cumsum(PEOPLE[order]) - PEOPLE[order] / 2) / PEOPLE.sum() * 5, 4).astype(int)
    for k in range(5):
        i = fifth == k
        print("pay group", k + 1, [round(float(np.average(J[c][i & known], weights=PEOPLE[i & known])), 3)
                                   for c in ("frey_osborne", "machines_can_do", "full", "partial")])
    cols = ["frey_osborne", "machines_can_do", "partial", "partial_low", "partial_high", "partial_over_25",
            "partial_over_50", "full", "full_low", "full_high", "robots_can_do"]
    rows = [[None if x != x else round(float(x), 3) for x in r] for r in J[cols].to_numpy()]
    (ROOT / "site" / "risk.json").write_text(json.dumps(rows, separators=(",", ":")))
    J[["code", "name", "family", "pay", "people"] + cols].round(4).to_csv(ROOT / "data" / "job_scores.csv", index=False)
