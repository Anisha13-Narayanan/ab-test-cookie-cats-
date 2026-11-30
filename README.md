# Cookie Cats A/B Test Analysis (Excel)

![Dashboard](screenshots/dashboard.png)

## Problem
A mobile game tested moving a progression gate from level 30 to level 40. Half of the players saw each version. The question: should the team move the gate, keep it, or collect more data?

## Data source and license
- Kaggle dataset "Rounds and Retention" (matinmahmoudi/rounds-and-retention), which is a copy of the Cookie Cats A/B data originally released through DataCamp.
- **License: add the license shown on the Kaggle page here before publishing.** Do not commit the full dataset unless the license allows it; link to the Kaggle page instead.
- 90,189 players, columns: `userid`, `version` (gate_30 / gate_40), `sum_gamerounds`, `retention_1`, `retention_7`.
- The source does not state whether the data is real or synthetic. Findings below describe this dataset only.

## Tools
Excel: Power Query (import and cleaning), PivotTables, COUNTIFS, MEDIAN, and statistical functions (NORM.S.DIST, NORM.S.INV, CHISQ.TEST, T.TEST), plus a dashboard with a confidence-interval chart. Python (pandas, SciPy, statsmodels) is used only to cross-check the Excel results.

## Method
1. **Cleaning (Power Query):** set data types, checked nulls (0) and duplicate user IDs (0). Kept all 90,189 rows. Noted one extreme value (49,854 rounds) and handled it by reporting results with and without it.
2. **Primary metric chosen before analysis:** 7-day retention. Secondary: 1-day retention and game rounds.
3. **Sample-ratio check:** chi-square test of group sizes against a 50/50 split.
4. **Retention:** two-proportion z-test (pooled standard error for the test, unpooled for the 95% confidence interval).
5. **Game rounds:** Welch t-test on means (data is heavily skewed), with medians shown, with and without the extreme value.
6. **Power check:** smallest difference the sample could reliably detect (alpha 0.05, power 0.80).

## Key results
| Metric | gate_30 | gate_40 | Difference | 95% CI | p-value | Result |
|---|---|---|---|---|---|---|
| 7-day retention (primary) | 19.02% | 18.20% | +0.82 pts | +0.31 to +1.33 pts | 0.0016 | Significant |
| 1-day retention | 44.82% | 44.23% | +0.59 pts | -0.06 to +1.24 pts | 0.0744 | Not significant |
| Mean rounds, all players | 52.46 | 51.30 | +1.16 | n/a | 0.3759 | Not significant |
| Mean rounds, outlier removed | 51.34 | 51.30 | +0.04 | n/a | 0.9495 | Not significant |

- Median rounds: 17 (gate_30) vs 16 (gate_40). Descriptive only.
- Sample-ratio check: 44,700 vs 45,489 users, p = 0.0086, which flags a slight imbalance.
- Power: the sample can reliably detect about a 0.73-point change in 7-day retention (observed: 0.82). For 1-day retention the smallest detectable change is about 0.93 points, larger than the observed 0.59, so the day-1 result is inconclusive rather than evidence of no effect.

## Python cross-check
`python/crosscheck.py` recomputes the sample-ratio check, both retention z-tests with 95% confidence intervals, the Welch t-tests on game rounds (with and without the outlier) and the power figures using pandas, SciPy and statsmodels, then compares each value with the Excel result. All 19 checks match (see `python/crosscheck_output.txt`).

To run it:
```
pip install -r python/requirements.txt
python python/crosscheck.py path/to/cookie_cats.csv
```

## Recommendation
Keep the gate at level 30 and do not ship the move to level 40. 7-day retention is about 0.8 percentage points higher with gate_30 (roughly 4.5% more returning players in relative terms), while day-1 retention and game rounds show no significant difference. Treat the effect as modest and confirm it in a follow-up test.

## Limitations
- The sample-ratio check flagged a slight group imbalance (p = 0.0086). Randomisation cannot be verified from a public dataset beyond checking group balance.
- "Not significant" does not mean "identical". It means this data could not detect a difference.
- A single player (49,854 rounds, gate_30) accounts for nearly all of the raw difference in mean rounds.
- Retention is the only outcome analysed; revenue and long-term engagement are not in the data.
- Dataset origin (real or synthetic) is not stated by the source.

## How to reproduce
1. Download the CSV from the Kaggle page and load it in Excel with Power Query.
2. Follow the steps above. The dashboard workbook (`dashboard/cookie_cats_ab_dashboard.xlsx`) contains the counts as blue inputs and recalculates every result with formulas.

## Repository structure
```
ab-test-cookie-cats/
  README.md
  insights.md
  data/          (link to Kaggle; check the license before adding files)
  dashboard/     cookie_cats_ab_dashboard.xlsx (and your full analysis workbook)
  python/        crosscheck.py, requirements.txt, crosscheck_output.txt
  screenshots/   dashboard screenshots
```
