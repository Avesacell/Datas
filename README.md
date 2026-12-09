# Topmarkpro Data Analytics Portfolio

Three research-grade analytics projects on real, public data, and one formal verification project in Lean 4. Each one starts with a question and states its limits.

| Project | Question | Methods | Headline finding |
|---|---|---|---|
| [Equity risk](01_equity_risk) | How risky are major technology stocks, and can that risk be forecast? | SQL window functions, Newey-West regression, block bootstrap, GARCH, VaR backtesting, PCA | All three Value at Risk models understated S&P 500 downside risk out of sample |
| [Breast cancer diagnostics](02_breast_cancer_diagnostics) | Does a complex model beat a simple one at identifying malignancy? | Nested cross-validation, calibration, decision curves, bootstrap intervals | Logistic regression matched or beat the tree ensembles (ROC AUC 0.995) |
| [Diabetes progression](03_diabetes_progression) | What predicts disease progression, and how uncertain are predictions? | Robust inference, multicollinearity diagnostics, stability selection, conformal prediction | No complex model improved on linear regression, and individual uncertainty is large |
| [Verified metrics](04_lean_verified_metrics) | Which metric properties hold for every input? | Lean 4 theorem proving | Machine-checkable proofs about drawdown, confusion matrices and thresholds |

## Skills shown

Python (pandas, NumPy, SciPy, scikit-learn, Matplotlib), SQL (CTEs, window functions), statistical inference, time series, machine learning validation, unit testing, continuous integration and Lean 4.

## Run it

```bash
pip install -r requirements.txt
python -m unittest discover -s tests
python run_all.py
```

The datasets ship inside Matplotlib and scikit-learn, so nothing needs downloading separately. A full run takes about six minutes.

## Note

These are independent studies on public datasets. They are not client engagements, and the named companies and institutions have no affiliation with Topmarkpro.
