# UK backtest plan, written 23 Dec 2026 before any UK employment change was computed
Outcome: log change in people in employment by occupation, Annual Population Survey, UK (Nomis).
Main window: Jan-Dec 2013 to the latest year on Nomis. 2013 counts are moved from SOC 2010 to SOC 2020 with ONS's published relationship shares (all persons).
Secondary windows, no conversion of counts: 2013 to 2019 on SOC 2010 codes (scores moved to SOC 2010 with the same shares); 2021 to latest on SOC 2020 codes.
Predictors: FO (Frey and Osborne's 2013 score, carried to UK jobs through our UK-US job links); CUT (hours cut, full adoption, UK model); CAN (share of time machines can do).
Weights: start-year employment. Robust errors. Occupations under 5,000 people in the start year are left out because the survey is too noisy there.
Tests: 1. FO alone. 2. CUT alone. 3. FO + CUT. 4. CAN alone. Each alone, with log pay held constant, and within major occupation group. Pay is 2026, the only year at hand on these codes.
Held-back R2: 10 folds, repeated 50 times.
Verdict rule, the same as in the US test: adding cost to their score counts as an improvement only if CUT is negative at 5% in test 3 both with and without pay, and held-back R2 rises both ways.
Known before writing: the US version of this test, in which FO worked and CUT did not.

Amendment, 23 Dec 2026, still before any change was computed: the end year is Jul 2025-Jun 2026, the latest on Nomis. A placebo is added, 2004 to 2013 on SOC 2010 codes. If a score "predicts" that earlier period as well, its later link partly reflects trends that were already under way.

Second amendment, 23 Dec 2026, still before any change was computed: relationship shares come from ONS's census sample (2011, men and women added), the sample closest to 2013. Robustness checks: every occupation counted equally; the extreme 1% dropped at each end; shares from the Labour Force Survey sample; occupations pooled into ONS's three-digit minor groups, because coding between close occupations changed; pooled groups are the check to trust if it disagrees with the unit-level result.
