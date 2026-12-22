"""Cookie Cats A/B test: move the first gate from level 30 (control) to 40 (treatment)."""
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest, confint_proportions_2indep, proportion_effectsize
from statsmodels.stats.power import NormalIndPower

df = pd.read_csv("cookie_cats.csv")
assert df.userid.is_unique and not df.isna().any().any()
n = df.version.value_counts()
c, t = "gate_30", "gate_40"

# 1. Sample ratio mismatch (planned split assumed 50/50)
print("Users:", n.to_dict(), "SRM p =", stats.chisquare([n[c], n[t]]).pvalue)

# 2. Retention: two-proportion z-test and 95% CI for treatment minus control
for m in ["retention_1", "retention_7"]:
    x = df.groupby("version")[m].sum()
    p = proportions_ztest([x[t], x[c]], [n[t], n[c]])[1]
    lo, hi = confint_proportions_2indep(x[t], n[t], x[c], n[c], method="wald")
    base = x[c] / n[c]
    mde = 0.01  # planning choice: 1 percentage point, absolute
    need = NormalIndPower().solve_power(abs(proportion_effectsize(base + mde, base)), alpha=0.05, power=0.8)
    print(f"{m}: control {base:.4f}, treatment {x[t]/n[t]:.4f}, p={p:.4f}, CI [{lo:.4f}, {hi:.4f}], n/group for 1pp MDE={need:,.0f}")

# 3. Engagement guardrail: skewed, so use Mann-Whitney U
g = [df.loc[df.version == v, "sum_gamerounds"] for v in (c, t)]
print("Median rounds:", [s.median() for s in g], "Mann-Whitney p =", stats.mannwhitneyu(*g).pvalue)
print("Max rounds by one user:", df.sum_gamerounds.max())
