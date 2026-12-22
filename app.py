from pathlib import Path
import pandas as pd, streamlit as st
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest, confint_proportions_2indep, proportion_effectsize
from statsmodels.stats.power import NormalIndPower
import altair as alt

st.set_page_config(page_title="Cookie Cats A/B Test", layout="wide")

@st.cache_data
def load():
    return pd.read_csv(Path(__file__).parent / "cookie_cats.csv")

df = load()
st.title("Cookie Cats A/B Test")
st.caption("Public data. Control: first gate at level 30. Treatment: level 40.")

alpha = st.sidebar.select_slider("Significance level", [0.01, 0.05, 0.10], value=0.05)
metric = st.sidebar.radio("Retention metric", ["retention_7", "retention_1"],
                          format_func={"retention_1": "Day 1", "retention_7": "Day 7"}.get)

g = df.groupby("version")[metric].agg(["sum", "count"])
(xc, nc), (xt, nt) = g.loc["gate_30"], g.loc["gate_40"]
pc, pt = xc / nc, xt / nt
p = proportions_ztest([xt, xc], [nt, nc])[1]
lo, hi = confint_proportions_2indep(xt, nt, xc, nc, method="wald")

a, b, c = st.columns(3)
a.metric("Control", f"{pc:.2%}")
b.metric("Treatment", f"{pt:.2%}", f"{(pt - pc) * 100:+.2f} points")
c.metric("p-value", f"{p:.4f}")
st.write(f"95% CI for the difference: {lo * 100:.2f} to {hi * 100:.2f} points")

if p < alpha:
    st.success(f"Significant: treatment is {'higher' if pt > pc else 'lower'} than control.")
else:
    st.info("Not significant: the data does not show a difference at this level.")

srm = stats.chisquare([nc, nt]).pvalue
if srm < 0.01:
    st.warning(f"Possible sample ratio mismatch (p = {srm:.4f}, assuming a 50/50 split). Check assignment.")

chart = pd.DataFrame({"Group": ["gate_30", "gate_40"],
                      "Retention (%)": [pc * 100, pt * 100]})

st.altair_chart(
    alt.Chart(chart).mark_bar().encode(
        x=alt.X("Group:N", title=None, axis=alt.Axis(labelAngle=0)),
        y="Retention (%):Q",
    ),
    use_container_width=True,
)

st.subheader("Sample size calculator")
x, y = st.columns(2)
mde = x.number_input("Minimum detectable effect (points)", 0.2, 5.0, 1.0, 0.1) / 100
power = y.slider("Power", 0.70, 0.95, 0.80, 0.05)
n = NormalIndPower().solve_power(abs(proportion_effectsize(pc + mde, pc)), alpha=alpha, power=power)
st.metric("Users needed per group", f"{n:,.0f}")

st.subheader("Guardrail: game rounds")
med = df.groupby("version").sum_gamerounds.median()
u = stats.mannwhitneyu(*[s for _, s in df.groupby("version").sum_gamerounds]).pvalue
st.write(f"Median rounds: {med['gate_30']:.0f} vs {med['gate_40']:.0f} (Mann-Whitney p = {u:.3f})")
