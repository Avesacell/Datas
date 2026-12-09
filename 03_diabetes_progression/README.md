# Diabetes Progression

## Question

Which baseline measurements predict disease progression one year later, and how much can a prediction be trusted?

## Data

442 diabetes patients with ten baseline variables, from Efron, Hastie, Johnstone and Tibshirani, "Least Angle Regression", Annals of Statistics, 2004. Loaded through scikit-learn.

## Method

1. SQL comparison across BMI quartiles.
2. Six models under repeated 10-fold cross-validation, compared with the Nadeau-Bengio corrected t-test.
3. Linear coefficients with HC3 robust errors and variance inflation factors.
4. Lasso selection frequency over 300 bootstrap samples.
5. Split conformal 90% prediction intervals, checked over 200 random splits.

## Findings

- Linear regression had the lowest cross-validated error (RMSE 54.9, R squared 0.49). No alternative was significantly different.
- BMI, blood pressure, log triglycerides and sex are the stable predictors.
- Cholesterol measures are highly collinear (variance inflation up to 59), so their separate coefficients are unreliable.
- Conformal intervals achieved 90.5% average coverage but are about 187 points wide on an outcome spanning 321 points. The model describes groups far better than it predicts individuals.

## Limitations

- Observational data: associations are not causal effects.
- One cohort, with no external validation.
- Bootstrap duplicates can leak across the Lasso's internal folds, which tends to inflate selection frequencies.

## Figures

![Effects](figures/effects.png)
![Stability](figures/stability.png)

Full tables: [RESULTS.md](RESULTS.md)
