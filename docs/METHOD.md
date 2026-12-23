# Method

## From US jobs to UK occupations

The AI tests and robot ratings are on US jobs. Each of 410 UK occupations (SOC 2020 unit groups) is a weighted mix of the US jobs it is linked to, using the 791 links in `data/source/crosswalk_uk_us.csv`. Those links come from [onet-tasks-uk](https://github.com/rchards/onet-tasks-uk), where the way they were made is described. A UK occupation takes over the tasks, time shares and results of its US jobs in proportion to the weights. Frey and Osborne's scores are averaged the same way.

UK employment is people in work from July 2025 to June 2026. Pay is the median per hour in 2026, provisional, for employees. For eight occupations with no published figure, it is the average of the closest group. Two occupations too small for the survey to publish are set at 3,000 people. The armed forces are left out, because the US data has no military tasks.

## Each task

With AI, a person still gathers the files, writes the brief, reviews what comes back and repairs it. Two ratios follow for each of the tested computer tasks, both relative to doing it by hand:

- `t`: the person's time that is left
- `c`: the full cost, which adds the AI bill and any cost of missed mistakes

The employer uses AI where `c < 1`.

## Each job

A job is a bundle of tasks with shares `s`, which stand in for one another with elasticity `σ`.

- Unit cost: `P = (Σ s·c^(1−σ))^(1/(1−σ))`
- Hours for the same output: `P^σ · Σ s·t·c^(−σ)`
- Hours after demand responds with elasticity `η`: multiply by `P^(−η)`

Tasks that stay by hand have `c = t = 1`. Shares are the robot study's estimates of time spent. A switch on the page uses O\*NET importance times relevance instead.

AI is cheap here, so labour remains nearly the whole cost. When demand has an elasticity of 1, hours therefore hold almost level whatever the task results say. Demand decides whether a job grows or shrinks, and neither study measures it.

## Robots

Anthropic's robot study rates each physical task by where a robot can do it today: nowhere (E0), in a purpose-built cell (E1), in an ordinary workplace (E2) or anywhere (E3). E1 to E3 count as "a robot can do it". Where a task is partly computer work, only the other part counts as physical.

The study does not publish costs by task. The model fits one log-normal spread of robot cost to four published points:

| Point | Target | Fit |
|:---|---:|---:|
| Tasks where a robot is cheaper today | 0.3% | 0.33% |
| Working time, if robot costs fall 20% | 0.8% | 0.72% |
| Working time, if they fall 70% | 10% | 9.0% |
| Physical work cheaper around 2085 (3% a year, 2% of the rest learned a year) | half of it | 60% of it |

The typical robot costs 4.6 times a person in the US, less where pay is high.

The points are for the US. The UK version keeps the fitted spread and assumes a robot costs the same here, at $1.34 to the pound (the Bank of England average for 2026 so far, rounded). UK pay and employer costs are lower, so the typical robot costs about 5.4 times a person. By this measure robots are cheaper for 0.1% of UK work today.

## Spending the savings

`economy()` in `model.js` closes the loop. Cheaper output is bought in larger amounts, the money saved is spent across all jobs, and total spending settles where all of today's hours are worked. It shows extra output and how many people move. It cannot show unemployment, because full employment is assumed.

## Inputs

| Input | Default | Range in the runs | Source |
|:---|---:|---:|:---|
| Hours and repair time by task | 3,585 tasks | as measured | onet-tasks. AI estimates |
| Gathering files | 19% of task time | 14–26% | onet-tasks, 240 assignments. AI estimate |
| Briefing | 15 minutes | 5–45 | onet-tasks |
| Review | 27% of task time | 5–60% | 109 of 404 minutes, GDPval's experts, quoted by onet-tasks |
| Grader strictness | 2.1× repair time | 1–5× | Neutral outside judge on 70 assignments |
| Task size | 1× | 0.2–1.2× | People bring Claude tasks about a fifth of the size |
| Cost of a missed mistake | £0 | £0–370 | Assumption |
| AI bill per task | £7.50 | £0.75–7.50 | Ceiling of $10 stated by onet-tasks |
| Task substitution `σ` | 0.5 | 0.1–0.95 | Acemoglu (2024), from Humlum |
| Demand `η` | 1 | 0.2–2 | Assumption |
| Take-up | 100% | 20–100% (partial), 100% (full) | Assumption |
| Computer part of mixed tasks | left out | 0–100% (partial), 100% (full) | Assumption |
| Fall in robot costs | 3% a year | 0–12% | Robot study, widened |
| Robots learn, share of remaining tasks a year | 2% | 1–4% | Robot study, widened |
| Years ahead | | 10–20 | To match Frey and Osborne's horizon |
| Employer on-costs | 1.3× pay | fixed | Assumption: 15% National Insurance above £5,000, pension, paid leave |

Half the variance of each input is shared by all jobs in a run, and half is the job's own.

## Matching the scores

Frey and Osborne used the 2010 US job list. 867 of the 923 US jobs match, most by code or title. The rest use the hand matches in `data/frey_osborne_job_match.csv`, some of them to a broader or similar older job. Through the links, 403 of 410 UK occupations get a score, covering 97% of people.

This puts 30% of UK workers above 0.7. The [published UK figure](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/articles/theprobabilityofautomationinengland/2011and2017) from the same method is 35%, on an older job mix and with other matching.

## One correction to the source data

The study's table gives Legislators 3,904,100 people, which is the total for all top executives. The robot fit, which uses US employment, takes 13,500 instead.
