# Backtest plan, written 23 Dec 2026 before any employment change was computed
Outcome: log change in US employment by occupation, May 2013 to May 2024, OEWS national files, 2010 codes joined to 2018 codes with the BLS crosswalk; codes that split or merge are pooled into the smallest groups that are the same in both years.
Weights: 2013 employment. Errors: robust. Every predictor is on its natural 0-1 scale and also reported per standard deviation.
Predictors: FO (2013 score); CAN (share of time machines can do); DESK, ROBOT (its two parts); CUT (hours cut, full adoption); PART (hours cut, partial adoption).
Main tests
 1. FO alone. Expected: negative (published for 2013-18).
 2. CUT alone. The model is right about this period only if negative.
 3. FO + CUT: does cost add to FO? CUT negative and lower out-of-sample error.
 4. CAN alone, and CAN + CUT.
 5. All of these again with log 2013 pay held constant, and with major job group held constant.
Out of sample: 10-fold cross-validated weighted R2, folds repeated 50 times.
Placebo: the same with any earlier period available (2010-13) - a predictor that 'works' equally before may only be a trend.
Robustness: unweighted; employment change trimmed at 1/99%; drop pooled groups.
Verdict rule: the claim 'adding cost beats their score' stands only if CUT is negative at 5% in test 3 both with and without pay, and cross-validated R2 rises.
Known weakness: CUT and CAN use 2026 AI and robots, so they are not what was possible in 2013-24.
## Amendment, before any employment change was computed
The May 2013 file is not reachable. Main window is May 2015 to May 2025, same survey. Secondary windows: May 2015 to May 2024, May 2016 to May 2025 (2016 from the plotly copy). No earlier period is available, so there is no placebo test.
