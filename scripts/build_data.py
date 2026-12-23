"""Builds site/data.json: one row per UK occupation (SOC 2020) and one per tested computer task in it.

Joins the onet-tasks study to Anthropic's robot exposure ratings, both on US jobs, then builds each UK
occupation as a weighted mix of the US jobs it is linked to, with UK pay and employment. The spread of
robot costs is fitted to the points that the robot study publishes for the US, then moved to UK pay.
"""
import json, re
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import least_squares
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[1]
SRC, OUT = ROOT / "sources", ROOT / "site" / "data.json"
DOLLARS = 1.34      # dollars per pound, Bank of England average for 2026 to 21 December, rounded
ON_COSTS = {"us": 1.4, "uk": 1.3}   # employer cost as a multiple of pay, assumptions
LEGISLATORS = 13500  # the study shows 3.9m, the total for all top executives; less the two other jobs in that group


def number(s):
    return float(re.sub(r"[^\d.]", "", s))


def hourly_pay(s):
    if not isinstance(s, str):
        return np.nan
    if m := re.search(r"\$([\d,.]+)\+? hourly", s):
        return number(m[1])
    m = re.search(r"\$([\d,.]+)\+? annual", s)
    return number(m[1]) / 2080 if m else np.nan


def load():
    jobs = pd.read_csv(SRC / "jobs.csv")
    tasks = pd.read_csv(SRC / "onet_tasks.csv", low_memory=False)
    done = pd.read_csv(SRC / "assignments.csv", low_memory=False)
    ratings = pd.read_csv(SRC / "typical_lines.csv")[["id", "rt", "im"]]
    robots = pd.read_csv(SRC / "robot_exposure_tasks.csv",
                         usecols=["onetsoc_code", "task_id", "time_share", "physical", "exposure_tier"])
    jobs["emp"] = jobs.people_employed.map(lambda s: number(s) if isinstance(s, str) else np.nan)
    jobs["wage"] = jobs.median_pay.map(hourly_pay)
    jobs = jobs[jobs.job_code.isin(tasks.job_code)].copy()
    # one published employment figure shared by several O*NET jobs is split evenly
    jobs["emp"] /= jobs.groupby(["job_family", "people_employed", "median_pay"], dropna=False).job_code.transform("size")
    jobs.loc[jobs.job_code == "11-1031.00", "emp"] = LEGISLATORS

    tasks = tasks.merge(ratings, left_on="onet_task_id", right_on="id", how="left")
    tasks = tasks.merge(robots, left_on=["job_code", "onet_task_id"], right_on=["onetsoc_code", "task_id"], how="left")
    by = tasks.groupby("job_code")
    tasks["wi"] = tasks.rt * tasks.im                       # weight by importance and relevance
    tasks["wi"] = tasks.wi.fillna(by.wi.transform("mean")).fillna(1)
    tasks["wt"] = tasks.time_share.fillna(by.time_share.transform("mean"))  # weight by time (default)
    for c in ("wt", "wi"):
        tasks[c] /= tasks.groupby("job_code")[c].transform("sum")
    wide = done.pivot(index="onet_task_id", columns="level",
                      values=["hours_from_scratch", "minutes_left_for_a_person", "mistakes_that_matter"])
    wide.columns = [f"{v}_{l}" for v, l in wide.columns]
    return jobs.set_index("job_code").sort_index(), tasks.merge(wide, left_on="onet_task_id", right_index=True, how="left")


def job_rows(jobs, tasks):
    at = tasks.at_a_computer
    computer = np.where(at == "yes", 1, np.where(at == "partly", tasks.computer_part_percent_of_time / 100, 0))
    physical = tasks.physical == "Yes"
    robot_can = tasks.exposure_tier.isin(["E1", "E2", "E3"])
    share = {}
    for c in ("wt", "wi"):
        share[c] = pd.DataFrame({
            "part": tasks[c] * computer * (at == "partly"),            # computer part of mixed tasks
            "can": tasks[c] * (1 - computer) * robot_can,              # physical, a robot does it somewhere
            "no": tasks[c] * (1 - computer) * (physical & ~robot_can),  # physical, no robot does it
        }).groupby(tasks.job_code).sum()
    rows = []
    for code, r in jobs.iterrows():
        extra = [round(float(share[c][q][code]), 5) for q in ("part", "can", "no") for c in ("wt", "wi")]
        emp = r.emp if code == "11-1031.00" else round(r.emp)
        rows.append([code, r.job, r.job_family, round(r.wage, 2), int(emp)] + extra)
    return rows


def task_rows(jobs, tasks):
    index = {c: i for i, c in enumerate(jobs.index)}
    cols = [f"{v}_{l}" for l in ("everyday", "demanding")
            for v in ("hours_from_scratch", "minutes_left_for_a_person", "mistakes_that_matter")]
    clean = lambda x: None if pd.isna(x) else round(float(x), 2)
    tested = tasks[tasks.at_a_computer == "yes"]
    rows = [[index[t.job_code], round(t.wt, 5), round(t.wi, 5), *[clean(getattr(t, c)) for c in cols], t.onet_task]
            for t in tested.itertuples()]
    return sorted(rows, key=lambda r: r[0])


def fit_robot_costs(rows):
    """Log-normal spread of (robot cost / person cost), fitted to the robot study's published points."""
    pay, emp, can, no = (np.array([r[k] for r in rows], float) for k in (3, 4, 7, 9))
    ref = (emp * can * pay).sum() / (emp * can).sum()

    def cheaper(mu, s, log_price, learned=0):
        z = (np.log(pay / ref) - log_price - mu) / s
        return (emp * (can + no * learned) * norm.cdf(z)).sum() / emp.sum()

    half = (emp * (can + no)).sum() / emp.sum() / 2
    points = [(0, 0, .003), (np.log(.8), 0, .008), (np.log(.3), 0, .10), (59 * np.log(.97), 1 - .98**59, half)]
    fit = least_squares(lambda x: [np.log(cheaper(*x, a, b) / c) for a, b, c in points], [1.5, .6])
    mu, s = fit.x
    print("robot fit (model, target):", [(round(float(cheaper(mu, s, a, b)), 4), round(float(c), 4)) for a, b, c in points])
    return {"mu": round(mu, 4), "s": round(s, 4), "wage": round(ref, 3)}


def uk_jobs():
    """UK occupations with a link to at least one US job, with people in employment and median hourly pay."""
    key = {"soc2020": str}
    link = pd.read_csv(ROOT / "data" / "source" / "crosswalk_uk_us.csv", dtype=key)
    pay = pd.read_csv(ROOT / "data" / "source" / "ashe_2026_table14.csv", dtype=key).set_index("soc2020")
    people = pd.read_csv(ROOT / "data" / "source" / "aps_soc2020.csv", dtype={"soc": str}).set_index("soc")
    U = pd.DataFrame({"job": pay.title.str.strip(), "pay": pay.median_pay_per_hour, "people": people.y2026})
    U = U[U.index.isin(link.soc2020)].sort_index()
    U["people"] = U.people.fillna(3000)         # two occupations too small for the survey to publish
    U["pay_estimated"] = U.pay.isna()           # ONS holds back pay for a few: use the closest group's average
    for digits in (3, 2, 1):
        group = U.index.str[:digits]
        ok = U.pay.where(~U.pay_estimated)
        mean = (ok * U.people).groupby(group).sum() / U.people.where(ok.notna()).groupby(group).sum()
        U["pay"] = U.pay.fillna(pd.Series(group, U.index).map(mean))
    return U, link


MAJOR = dict(zip("123456789", ("Managers and directors", "Professional", "Associate professional", "Administrative and secretarial",
             "Skilled trades", "Caring, leisure and other service", "Sales and customer service", "Plant and machine operatives", "Elementary")))


def mix(us_rows, us_tasks, U, link):
    """Each UK occupation as the weighted mix of its US jobs."""
    at = {r[0]: i for i, r in enumerate(us_rows)}
    link = link[link.onet_code.isin(at) & link.soc2020.isin(U.index)].copy()
    link["weight"] /= link.groupby("soc2020").weight.transform("sum")
    by_job = {}
    for t in us_tasks:
        by_job.setdefault(t[0], []).append(t)
    jobs, tasks = [], []
    for i, (soc, u) in enumerate(U.iterrows()):
        mine = [(at[c], w) for c, w in link[link.soc2020 == soc][["onet_code", "weight"]].itertuples(index=False)]
        shares = [round(sum(w * us_rows[k][q] for k, w in mine), 5) for q in range(5, 11)]
        jobs.append([soc, u.job, MAJOR[soc[0]], round(u.pay, 2), int(u.people)] + shares)
        for k, w in mine:
            tasks += [[i, round(t[1] * w, 5), round(t[2] * w, 5)] + t[3:] for t in by_job.get(k, [])]
    return jobs, tasks


if __name__ == "__main__":
    us_jobs, us_task_table = load()
    us_rows = job_rows(us_jobs, us_task_table)
    robot = fit_robot_costs(us_rows)
    # same robot, same price everywhere: find the UK pay at which an hour of work costs an employer as much
    robot["wage"] = round(robot["wage"] * ON_COSTS["us"] / ON_COSTS["uk"] / DOLLARS, 3)
    U, link = uk_jobs()
    jobs, tasks = mix(us_rows, task_rows(us_jobs, us_task_table), U, link)
    OUT.write_text(json.dumps({"jobs": jobs, "tasks": tasks, "robot": robot}, separators=(",", ":"), ensure_ascii=False))
    print(len(jobs), "occupations,", len(tasks), "task rows,",
          round(U.people.sum() / 1e6, 2), "m people, pay estimated for", int(U.pay_estimated.sum()), robot)
