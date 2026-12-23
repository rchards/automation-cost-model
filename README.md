# Automation cost model

A task-level model of what AI and robots could change in 923 US jobs, set beside Frey and Osborne's 2013 risk scores. It asks two questions about each task: can a machine do it, and would an employer save money by using one?

**Read this first: the model failed its backtest.** Frey and Osborne's score predicted which US jobs grew or shrank from 2015 to 2025. This model's score did not. Treat it as a costed picture of today's machines, not as a forecast of job losses. [What the backtest found](docs/BACKTEST.md)

## Main results

| | Frey and Osborne | This model |
|:---|---:|---:|
| People in jobs scored above 0.7, on today's employment | 44% | 45% (machines can do over 70% of the work) |
| Hours cut for the same output in 10 to 20 years, partial adoption | not estimated | 11% (range 6–18%) |
| The same, full adoption | not estimated | 20% (range 15–30%) |
| Rank correlation between the two: what machines can do | | +0.41 |
| Rank correlation between the two: hours cut, full adoption | | −0.27 |
| Predicted 2015–25 job changes | yes | no |

Ranges are the middle 80% of 4,000 runs. They show how firm a result is given the assumed input ranges, which are judgements.

## Look at it

The page needs a local web server, because it loads its data from files:

```
python3 -m http.server --directory site
```

Then open http://localhost:8000. It has the comparison, the backtest, sliders for every assumption, and a search for any job and its tasks.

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
| `data/job_scores.csv` | One row per job: both scores, ranges, pay and employment |
| `data/frey_osborne_job_match.csv` | Hand matches from today's job codes to Frey and Osborne's |
| `scripts/` | Build steps, in the order above |
| `backtest/` | The plan, the code, the full output and the data behind it |
| `docs/METHOD.md` | Equations, inputs and where each number comes from |
| `docs/BACKTEST.md` | The backtest in plain words |
| `docs/LIMITS.md` | What the model leaves out |

## Credit and licence

The code is under the [MIT licence](LICENSE). The data tables combine other people's work under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and other terms, listed in [docs/SOURCES.md](docs/SOURCES.md). Built by Richard Stirling with Claude, December 2026.
