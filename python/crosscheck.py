"""
Python cross-check of the Excel A/B test analysis (Cookie Cats).

Recomputes every headline result with pandas, SciPy and statsmodels and compares
it with the value obtained in Excel. Prints PASS/FAIL for each check.

Usage:
    python crosscheck.py path/to/cookie_cats.csv
"""
import sys
import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import norm
from statsmodels.stats.proportion import proportions_ztest, confint_proportions_2indep

ALPHA, POWER = 0.05, 0.80

# Values obtained in Excel (Retention_Test, Retention1_Test, Rounds_Test, Group_sizes, Power_Check sheets)
EXCEL = {
    "SRM chi-square p":            0.008608,
    "7-day: gate_30 rate":         0.190201,
    "7-day: gate_40 rate":         0.182000,
    "7-day: difference":           0.008201,
    "7-day: z":                    3.164359,
    "7-day: p-value":              0.001554,
    "7-day: 95% CI lower":         0.003121,
    "7-day: 95% CI upper":         0.013282,
    "1-day: difference":           0.005905,
    "1-day: z":                    1.784086,
    "1-day: p-value":              0.074410,
    "1-day: 95% CI lower":        -0.000582,
    "1-day: 95% CI upper":         0.012392,
    "Rounds Welch p (all)":        0.375924,
    "Rounds Welch p (no outlier)": 0.949469,
    "7-day: smallest detectable diff": 0.007261,
    "7-day: power at observed diff":   0.885782,
    "1-day: smallest detectable diff": 0.009273,   # after correcting the 1-day standard error cell
    "1-day: power at observed diff":   0.43,
}

def main(path):
    df = pd.read_csv(path)
    g30, g40 = df[df.version == "gate_30"], df[df.version == "gate_40"]
    n30, n40 = len(g30), len(g40)
    print(f"Rows: {len(df):,} | gate_30: {n30:,} | gate_40: {n40:,} | "
          f"nulls: {int(df.isna().sum().sum())} | duplicate userid: {int(df.userid.duplicated().sum())}\n")

    R = {}
    # Sample-ratio check
    R["SRM chi-square p"] = stats.chisquare([n30, n40]).pvalue

    # Retention tests
    for metric, tag in [("retention_7", "7-day"), ("retention_1", "1-day")]:
        x30, x40 = int(g30[metric].sum()), int(g40[metric].sum())
        p30, p40 = x30 / n30, x40 / n40
        z, p = proportions_ztest([x30, x40], [n30, n40])          # pooled z-test, two-sided
        lo, hi = confint_proportions_2indep(x30, n30, x40, n40, method="wald", compare="diff")
        d = p30 - p40
        pp = (x30 + x40) / (n30 + n40)
        se = np.sqrt(pp * (1 - pp) * (1 / n30 + 1 / n40))
        mde = (norm.ppf(1 - ALPHA / 2) + norm.ppf(POWER)) * se
        power = norm.cdf(abs(d) / se - norm.ppf(1 - ALPHA / 2))
        if tag == "7-day":
            R["7-day: gate_30 rate"], R["7-day: gate_40 rate"] = p30, p40
        R[f"{tag}: difference"], R[f"{tag}: z"], R[f"{tag}: p-value"] = d, z, p
        R[f"{tag}: 95% CI lower"], R[f"{tag}: 95% CI upper"] = lo, hi
        R[f"{tag}: smallest detectable diff"], R[f"{tag}: power at observed diff"] = mde, power

    # Game rounds: Welch t-test, with and without the extreme player
    R["Rounds Welch p (all)"] = stats.ttest_ind(g30.sum_gamerounds, g40.sum_gamerounds, equal_var=False).pvalue
    r30x, r40x = g30.sum_gamerounds[g30.sum_gamerounds < 10000], g40.sum_gamerounds[g40.sum_gamerounds < 10000]
    R["Rounds Welch p (no outlier)"] = stats.ttest_ind(r30x, r40x, equal_var=False).pvalue

    # Compare with Excel
    print(f"{'Check':36s}{'Excel':>12s}{'Python':>12s}  Result")
    print("-" * 70)
    ok = True
    for k, excel_val in EXCEL.items():
        py = R[k]
        tol = 0.005 if "power" in k and excel_val == 0.43 else 1e-5   # 0.43 was recorded to 2 decimals
        good = abs(py - excel_val) <= tol
        ok &= good
        print(f"{k:36s}{excel_val:12.6f}{py:12.6f}  {'PASS' if good else 'FAIL'}")
    print("-" * 70)
    print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED: review the rows marked FAIL")
    print(f"\nExtra context: median rounds gate_30 = {g30.sum_gamerounds.median():.0f}, gate_40 = {g40.sum_gamerounds.median():.0f}; "
          f"max rounds = {df.sum_gamerounds.max():,}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python crosscheck.py path/to/cookie_cats.csv")
    main(sys.argv[1])
