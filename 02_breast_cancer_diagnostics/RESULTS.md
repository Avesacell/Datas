# Results

## Discrimination and calibration

| model | roc_auc | auc_low | auc_high | auc_diff_low | auc_diff_high | pr_auc | brier | calibration_intercept | calibration_slope |
|---|---|---|---|---|---|---|---|---|---|
| Logistic regression | 0.995 | 0.989 | 0.999 | 0.000 | 0.000 | 0.993 | 0.020 | 0.210 | 1.136 |
| RBF support vector machine | 0.996 | 0.989 | 0.999 | -0.000 | 0.003 | 0.995 | 0.022 | 0.687 | 2.041 |
| Random forest | 0.989 | 0.979 | 0.997 | -0.014 | 0.001 | 0.988 | 0.031 | 0.034 | 1.178 |
| Gradient boosting | 0.987 | 0.977 | 0.995 | -0.015 | -0.002 | 0.985 | 0.030 | 0.207 | 0.832 |

## Operating point targeting 98% sensitivity

| model | sensitivity | specificity | ppv | npv | missed_cancers | false_alarms |
|---|---|---|---|---|---|---|
| Logistic regression | 0.981 | 0.899 | 0.852 | 0.988 | 4 | 36 |
| RBF support vector machine | 0.981 | 0.938 | 0.904 | 0.988 | 4 | 22 |
| Random forest | 0.986 | 0.882 | 0.833 | 0.991 | 3 | 42 |
| Gradient boosting | 0.981 | 0.734 | 0.686 | 0.985 | 4 | 95 |

## Permutation importance, logistic regression

| feature | log_loss_increase |
|---|---|
| worst texture | 0.051 |
| radius error | 0.041 |
| area error | 0.032 |
| compactness error | 0.028 |
| worst symmetry | 0.026 |
| worst radius | 0.025 |
| worst area | 0.023 |
| fractal dimension error | 0.021 |

## SQL: class profile

| diagnosis | patients | mean_worst_radius | mean_worst_concave_points | mean_worst_texture |
|---|---|---|---|---|
| Benign | 357 | 13.380 | 0.074 | 23.515 |
| Malignant | 212 | 21.135 | 0.182 | 29.318 |

## SQL: malignancy by tumour radius quintile

| quintile | min_radius | max_radius | patients | malignant_rate |
|---|---|---|---|---|
| 1 | 7.930 | 12.480 | 114 | 0.000 |
| 2 | 12.510 | 14.000 | 114 | 0.035 |
| 3 | 14.040 | 16.010 | 114 | 0.149 |
| 4 | 16.010 | 20.330 | 114 | 0.684 |
| 5 | 20.380 | 36.040 | 113 | 1.000 |
