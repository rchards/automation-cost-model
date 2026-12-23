# Automation cost model, UK

A task-level model of what AI and robots could change in 410 UK occupations, set beside Frey and Osborne's 2013 risk scores. It asks two questions about each task: can a machine do it, and would a UK employer save money by using one?

**Read this first: the model failed its backtest.** The occupations where it finds most hours to save grew fastest from 2013 to 2026. Treat it as a costed picture of today's machines, not as a forecast of job losses.

**Frey and Osborne's score did fit UK job changes, but it fitted 2004 to 2013 just as well.** That was before the score existed. It mostly describes a shift that was already under way. [What the backtest found](docs/BACKTEST.md)

## Main results

| | Frey and Osborne | This model |
|:---|---:|---:|
| People in occupations scored above 0.7, on today's employment | 30% | 38% (machines can do over 70% of the work) |
| Hours cut for the same output in 10 to 20 years, partial adoption | not estimated | 11% (range 7–18%) |
| The same, full adoption | not estimated | 21% (range 15–28%) |
| Rank correlation between the two: what machines can do | | +0.51 |
| Rank correlation between the two: hours cut, full adoption | | −0.18 |
| Lined up with UK job changes, 2013–26 | yes | no, the wrong way round |

Ranges are the middle 80% of 4,000 runs. They show how firm a result is given the assumed input ranges, which are judgements.

**What is British here and what is not.** Employment, pay, employer costs and the job history are UK figures from the Office for National Statistics. The tasks, and the tests of AI and robots on them, are American. They are carried over by matching each UK occupation to similar US jobs. Claude chose the matches and no person has reviewed them.

## Look at it

The page needs a local web server, because it loads its data from files:

```
python3 -m http.server --directory site
```

Then open http://localhost:8000. It has the comparison, the backtest, sliders for every assumption, and a search for any occupation and its tasks.

## Rebuild it

```
pip install -r requirements.txt
scripts/fetch_sources.sh        # public inputs at fixed versions, into sources/
python3 scripts/build_data.py   # site/data.json
python3 scripts/simulate.py     # site/risk.json and data/job_scores.csv
python3 backtest/run.py         # the backtest
node tests/test_model.js        # checks on the model
```

One input has to be downloaded by hand: `robot_exposure_tasks.csv` (95 MB), from [Anthropic's Economic Index](https://huggingface.co/datasets/Anthropic/EconomicIndex/tree/main/robot_exposure). Put it in `sources/`. The seeds are fixed, so a rebuild gives the same numbers.

## What is here

| Path | What it holds |
|:---|:---|
| `site/` | The interactive page, the model (`model.js`) and its data |
| `data/job_scores.csv` | One row per UK occupation (SOC 2020): both scores, ranges, pay and employment |
| `data/source/` | UK employment and pay, ONS's table linking its 2010 and 2020 job lists, and the links from UK to US jobs |
| `data/frey_osborne_job_match.csv` | Hand matches from today's US job codes to Frey and Osborne's |
| `scripts/` | Build steps, in the order above |
| `backtest/` | The plan, the code, the full output and the data behind it |
| `docs/` | [Method](docs/METHOD.md), [backtest](docs/BACKTEST.md), [limits](docs/LIMITS.md) and [sources](docs/SOURCES.md) |

An earlier version covered 923 US jobs. It is kept in the history, at [commit e78bae0](https://github.com/rchards/automation-cost-model/tree/e78bae0965d4587d1f483d3950c73bb36a7b2e35). A companion, [onet-tasks-uk](https://github.com/rchards/onet-tasks-uk), carries the AI test results alone over to UK occupations.

## Credit and licence

The code is under the [MIT licence](LICENSE). The data tables combine other people's work under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) and other terms, listed in [docs/SOURCES.md](docs/SOURCES.md). None of those authors has reviewed this. Built by Richard Stirling with Claude, December 2026.
