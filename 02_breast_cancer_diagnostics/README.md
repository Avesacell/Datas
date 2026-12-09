# Breast Cancer Diagnostics

## Question

Can cell nucleus measurements separate malignant from benign tumours, and does model complexity help?

## Data

Breast Cancer Wisconsin (Diagnostic), University of Wisconsin: 569 patients, 212 malignant, 30 features from digitised fine needle aspirate images. Loaded through scikit-learn.

## Method

1. SQL profiling by diagnosis and tumour radius quintile.
2. Four model families compared with nested cross-validation (10 outer folds, 5 inner).
3. Decision threshold chosen inside each training fold to target 98% sensitivity, so test data never influence it.
4. Stratified bootstrap intervals, paired AUC differences, calibration slope and intercept, decision curve analysis.
5. Permutation importance measured on held-out folds.

## Findings

- Logistic regression reached ROC AUC 0.995 (95% interval 0.989 to 0.999) with the lowest Brier score.
- Gradient boosting was worse than logistic regression, with a paired interval that excludes zero.
- At the screening threshold, the support vector machine and logistic regression each missed 4 of 212 cancers. The support vector machine raised 22 false alarms against 36.
- The support vector machine's calibration slope of 2.04 means its probabilities are too cautious. Recalibrate before showing them to anyone.

## Limitations

- Single-centre historical data with no external validation. This is not a clinical tool.
- Bootstrap intervals resample out-of-fold predictions and do not include model refitting variability.
- Many features are strongly correlated, so individual importance values should not be read as causal or exclusive.

## Figures

![ROC and calibration](figures/roc_calibration.png)
![Decision curve](figures/decision_curve.png)

Full tables: [RESULTS.md](RESULTS.md)
