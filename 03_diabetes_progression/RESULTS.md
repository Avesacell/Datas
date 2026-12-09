# Results

## Model comparison, 5x10-fold cross-validation

| model | rmse | r_squared | mse_change_vs_linear | corrected_t_p |
|---|---|---|---|---|
| Linear regression | 54.926 | 0.491 | 0.000 | n/a |
| Elastic net | 54.961 | 0.491 | 3.882 | 0.870 |
| Lasso | 55.054 | 0.489 | 14.052 | 0.471 |
| Ridge | 55.114 | 0.488 | 20.730 | 0.247 |
| Random forest | 56.575 | 0.460 | 183.897 | 0.186 |
| Gradient boosting | 56.833 | 0.455 | 213.141 | 0.093 |

## Linear inference with HC3 errors

| feature | effect_per_sd | hc3_se | p_value | vif |
|---|---|---|---|---|
| age | -0.477 | 2.773 | 0.864 | 1.217 |
| sex | -11.420 | 2.840 | 0.000 | 1.278 |
| bmi | 24.755 | 3.266 | 0.000 | 1.509 |
| bp | 15.447 | 3.160 | 0.000 | 1.459 |
| total_cholesterol | -37.723 | 19.586 | 0.055 | 59.203 |
| ldl | 22.702 | 15.548 | 0.145 | 39.193 |
| hdl | 4.812 | 9.926 | 0.628 | 15.402 |
| cholesterol_hdl_ratio | 8.432 | 7.737 | 0.276 | 8.891 |
| log_triglycerides | 35.775 | 7.961 | 0.000 | 10.076 |
| glucose | 3.220 | 3.043 | 0.291 | 1.485 |

## Lasso stability selection

| feature | selection_frequency |
|---|---|
| bp | 1.000 |
| bmi | 1.000 |
| log_triglycerides | 1.000 |
| sex | 0.997 |
| glucose | 0.900 |
| hdl | 0.883 |
| total_cholesterol | 0.873 |
| age | 0.820 |
| cholesterol_hdl_ratio | 0.733 |
| ldl | 0.560 |

## Split conformal prediction intervals

| target_coverage | mean_empirical_coverage | coverage_sd | mean_interval_width | outcome_range |
|---|---|---|---|---|
| 0.900 | 0.905 | 0.043 | 187.279 | 321.000 |

## SQL: progression by BMI quartile

| quartile | min_bmi | max_bmi | patients | mean_blood_pressure | mean_progression |
|---|---|---|---|---|---|
| 1 | 18.000 | 23.200 | 111 | 86.880 | 102.937 |
| 2 | 23.200 | 25.700 | 111 | 93.384 | 123.477 |
| 3 | 25.700 | 29.300 | 110 | 97.661 | 173.500 |
| 4 | 29.400 | 42.200 | 110 | 100.745 | 209.327 |
