# Mobile Game A/B Test Analysis

**Does making players wait until level 40, instead of level 30, for the first gate keep them coming back? In this data, no: day-7 retention was lower.**

## Demo
![Streamlit app demo](demo.gif)

**[Try the live app](https://mobilegame-abtest.streamlit.app/)**

## Architecture
```mermaid
flowchart LR
    A[Dataset<br>90,189 players] --> B[Checks<br>data quality and SRM]
    B --> C[Tests<br>z-test, Mann-Whitney U]
    C --> D[Output<br>Streamlit app and Excel]
```

## Technical Win
The analysis goes beyond a single p-value.

| Retention | Level 30 | Level 40 | p-value |
|---|---|---|---|
| Day 1 | 44.82% | 44.23% | 0.074 |
| Day 7 | 19.02% | 18.20% | 0.0016 |

- **Effect size:** day-7 retention fell 0.82 points (95% CI 0.31 to 1.33).
- **Validity check:** flagged a possible sample ratio mismatch (p = 0.0086, assuming a 50/50 split).
- **Skewed data:** compared game rounds with Mann-Whitney U instead of a t-test.
- **Recommendation:** keep the gate at level 30, after checking assignment and logging.

## How to Run
```bash
pip install -r requirements.txt
streamlit run app.py
python ab_test.py
```

## Limitations
- A re-analysis of a public experiment; metrics and planning values were chosen afterwards.
- The intended traffic split is not documented.
- No pre-experiment data, so CUPED is not possible.

