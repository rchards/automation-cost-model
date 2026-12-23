# Backtest

**Question:** did either score predict which US jobs grew or shrank from May 2015 to May 2025?

**Answer:** Frey and Osborne's did. This model's did not.

Workers split into five equal groups by each score, and the change in the number of employees:

| Group | By Frey and Osborne's score | By hours cut in this model |
|:---|---:|---:|
| Lowest score | +23% | +11% |
| Second | +25% | +6% |
| Middle | +22% | +15% |
| Fourth | +1% | +14% |
| Highest score | −7% | +17% |

## How it was tested

[The plan](../backtest/PLAN.md) was written before any employment change was computed. It said that adding cost to their score counts as an improvement only if it helps both with and without pay held constant, and predicts better on jobs held back from the fit.

| | Alone | With pay held constant |
|:---|---:|---:|
| Frey–Osborne, score of 1 against 0 | −29 (5) | −23 (7) |
| Hours cut | +8 (24) | −67 (18) |
| Both: Frey–Osborne | −30 (5) | −17 (7) |
| Both: hours cut | −7 (20) | −45 (19) |
| Variation predicted in held-back jobs, theirs → both | 12.7% → 11.1% | 11.8% → 12.7% |

Figures are log points, roughly per cent, with standard errors in brackets. Cost helps with pay held constant, slightly, and hurts without it. It fails the rule. Its link also vanishes when jobs are compared within the same major occupation group, while theirs survives.

The verdict is the same for windows ending in 2024 or starting in 2016, with every job counted equally (where cost adds nothing even with pay), with extreme changes dropped, and with only jobs whose codes did not change. [All output](../backtest/results.txt)

## What it does not show

- **Which score is better for the next decade.** This model uses AI and robots from 2026, much of which did not exist for most of the period. A fair historical test needs scores built on what machines could do in 2015.
- **That automation caused the changes.**
- **That the trends began after 2013.** No earlier period was available, so there is no placebo test.
- **That their score adds anything beyond routine work.** [Coelli and Borland (2019)](https://melbourneinstitute.unimelb.edu.au/__data/assets/pdf_file/0005/3197111/wp2019n10.pdf) found it added little for 2013–18 once routine work was accounted for.

Their score was right on direction, not scale. Jobs above 0.7 had the same total employment in 2025 as in 2015, while all jobs grew 13%.

## Data

Employees by occupation from the US Bureau of Labor Statistics' OEWS survey. Codes were matched across the 2010 and 2018 job lists by pooling every code that split or merged, which gives 711 groups covering 96% of 2015 employees. The planned 2013 start moved to 2015 because the 2013 file could not be reached. That change was made before any result was seen, and is noted in the plan.
