# Decision Memo: Should the gate move from level 30 to level 40?

**Recommendation: keep the gate at level 30. Do not ship the move to level 40.**

## What we found
- **7-day retention (primary metric):** 19.02% with gate_30 vs 18.20% with gate_40, a gain of 0.82 percentage points (95% CI +0.31 to +1.33, p = 0.0016). That is roughly 4.5% more players returning after a week.
- **1-day retention:** 44.82% vs 44.23%, a difference of 0.59 points (95% CI -0.06 to +1.24, p = 0.074). Not significant. The sample could only reliably detect differences of about 0.93 points or more, so this is inconclusive rather than "no effect".
- **Game rounds:** no significant difference in means (p = 0.376). One player with 49,854 rounds in gate_30 drives almost all of the gap; without that player the means are 51.34 vs 51.30 (p = 0.949). Medians are 17 vs 16.

## Why this matters
Moving the gate later did not improve retention, and the data points to a small loss in 7-day retention. A later gate gives the team no measured benefit here, so there is no reason to take on the change.

## How confident are we?
- The 7-day result is statistically clear and the sample is large enough to detect an effect of this size.
- The effect is modest in absolute terms (under one percentage point). Whether it justifies the decision depends on what a returning player is worth, which this data cannot tell us.
- The group sizes are slightly uneven (44,700 vs 45,489; p = 0.0086). We cannot confirm from a public dataset that assignment was fully random, so the result should be confirmed.

## Suggested next steps
1. Re-run the test with a check that assignment is balanced from the start.
2. Add revenue and longer-term retention to see whether the 7-day gain carries through.
3. Decide in advance what size of retention change is worth acting on.
