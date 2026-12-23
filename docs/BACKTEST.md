# Backtest

**Question:** did either score line up with which UK occupations grew or shrank from 2013 to the year ending June 2026?

**Answer:** Frey and Osborne's did. This model's pointed the wrong way. But their score lined up just as well with changes from 2004 to 2013, before it was written.

People in work, split into five equal groups by each score, and the change in the number of people in work from 2013 to 2026:

| Group | By Frey and Osborne's score | By hours cut in this model |
|:---|---:|---:|
| Lowest score | +38% | +5% |
| Second | +31% | −10% |
| Middle | +9% | +6% |
| Fourth | −5% | +22% |
| Highest score | −12% | +36% |

## The trend came first

| Period | Frey–Osborne, score of 1 against 0 | The same, a year |
|:---|---:|---:|
| 2004 to 2013, before the score | −29.9 (4.1) | −3.3 |
| 2013 to 2019 | −19.7 (3.7) | −3.3 |
| 2013 to 2026 | −44.4 (6.1) | −3.5 |

The yearly rate did not change once the score was published. So the score describes a shift in the UK job market that was already under way. It is not evidence that computers sped that shift up.

## How it was tested

[The plan](../backtest/PLAN.md) and its two amendments were written before any employment change was computed. It said that adding cost to their score counts as an improvement only if more hours cut goes with less growth, both with and without pay held constant, and if the pair predicts better on occupations held back from the fit.

| 2013 to 2026 | Alone | With pay held constant |
|:---|---:|---:|
| Frey–Osborne | −44 (6) | −20 (7) |
| Hours cut | +108 (24) | +43 (21) |
| Both: Frey–Osborne | −41 (6) | −27 (7) |
| Both: hours cut | +93 (20) | +65 (20) |
| Variation predicted in held-back occupations, theirs → both | 17% → 24% | 23% → 25% |

Figures are log points, roughly per cent, with standard errors in brackets. Adding hours cut does predict better, but only because the sign is reversed: occupations with more hours to save grew more. That fails the rule. It may reflect growth in well-paid office work for other reasons. It was found after the fact, so it is not evidence that automation creates jobs.

Their score's link shrinks by more than half with pay held constant, and is not clear within the same major occupation group (−9, standard error 7). From 2021 to 2026 it is −16 (4) alone and −7 (6) with pay.

The verdict holds with every occupation counted equally, with extreme changes dropped, with a different ONS sample for the conversion, and with occupations pooled into 103 broader groups. [All output](../backtest/results.txt)

## What it does not show

- **Which score is better for the next decade.** This model uses AI and robots from 2026, much of which did not exist for most of the period.
- **That automation caused the changes**, before or after 2013.
- **That the score adds anything beyond routine work.** That was not tested here. [Coelli and Borland (2019)](https://melbourneinstitute.unimelb.edu.au/__data/assets/pdf_file/0005/3197111/wp2019n10.pdf) found it added little.

Their score was right on direction, not scale. Occupations above 0.7 shrank 7.5% while all jobs grew 12%, and 3% of those workers were in occupations that halved.

## Data

People in employment by occupation, from ONS's Annual Population Survey through Nomis. 400 occupations cover 97.5% of people in work in 2013. The survey is a sample, so counts for small occupations are noisy, and those under 5,000 people at the start are left out.

ONS's job list changed in 2021. The 2013 counts were moved to the new list with the shares ONS publishes from people coded to both. The 2004–13 and 2013–19 tests use the old list throughout. Nomis gives the counts before 2011 on that list although it came in later, so they have been recoded. Pay is for 2026, the only year used.

The scores were carried from US jobs to UK occupations, which adds error to both.

An [earlier US version](https://github.com/rchards/automation-cost-model/blob/e78bae0965d4587d1f483d3950c73bb36a7b2e35/docs/BACKTEST.md) of this test reached the same verdict for 2015–25: their score predicted and this one did not. It had no earlier period to compare with.
