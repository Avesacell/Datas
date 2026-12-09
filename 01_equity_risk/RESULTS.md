# Results

## Descriptive statistics

| company | months | ann_mean | ann_vol | skew | excess_kurtosis | jarque_bera_p |
|---|---|---|---|---|---|---|
| IBM | 389 | 0.114 | 0.265 | 0.238 | 1.963 | 0.000 |
| Apple | 389 | 0.290 | 0.424 | -0.246 | 1.715 | 0.000 |
| Microsoft | 389 | 0.246 | 0.304 | 0.421 | 2.183 | 0.000 |
| Xerox | 389 | 0.094 | 0.411 | 0.728 | 6.184 | 0.000 |
| Amazon | 300 | 0.441 | 0.588 | 2.034 | 11.410 | 0.000 |
| Dell | 69 | 0.270 | 0.290 | -0.343 | -0.395 | 0.406 |
| Google | 213 | 0.244 | 0.301 | 0.834 | 3.311 | 0.000 |
| Adobe | 389 | 0.269 | 0.447 | 0.714 | 4.648 | 0.000 |
| S&P 500 | 389 | 0.087 | 0.147 | -0.569 | 1.165 | 0.000 |
| Nasdaq Composite | 389 | 0.126 | 0.216 | -0.416 | 1.383 | 0.000 |

## Market model with Newey-West errors

| company | months | alpha_annual | alpha_p | alpha_p_holm | beta | beta_low | beta_high | r_squared |
|---|---|---|---|---|---|---|---|---|
| IBM | 389 | 0.027 | 0.475 | 0.838 | 0.997 | 0.798 | 1.197 | 0.304 |
| Apple | 389 | 0.179 | 0.012 | 0.058 | 1.280 | 1.006 | 1.554 | 0.195 |
| Microsoft | 389 | 0.140 | 0.000 | 0.002 | 1.222 | 1.038 | 1.405 | 0.347 |
| Xerox | 389 | -0.043 | 0.419 | 0.838 | 1.577 | 1.316 | 1.838 | 0.317 |
| Amazon | 300 | 0.316 | 0.007 | 0.041 | 1.774 | 1.237 | 2.311 | 0.217 |
| Dell | 69 | 0.177 | 0.059 | 0.177 | 0.838 | 0.523 | 1.153 | 0.209 |
| Google | 213 | 0.157 | 0.005 | 0.038 | 1.078 | 0.850 | 1.306 | 0.278 |
| Adobe | 389 | 0.144 | 0.023 | 0.091 | 1.449 | 1.209 | 1.690 | 0.226 |

## Structural stability at January 2008

| company | beta_before_2008 | beta_from_2008 | wald_p |
|---|---|---|---|
| Apple | 1.375 | 1.194 | 0.805 |
| Microsoft | 1.486 | 0.979 | 0.002 |
| IBM | 1.234 | 0.781 | 0.043 |
| Xerox | 1.556 | 1.594 | 0.605 |
| Adobe | 1.586 | 1.322 | 0.322 |

## Return-to-risk ratio, stationary block bootstrap

| company | return_to_risk | ci_low | ci_high | gap_to_sp500 | gap_ci_low | gap_ci_high |
|---|---|---|---|---|---|---|
| Apple | 0.684 | 0.305 | 1.056 | 0.092 | -0.377 | 0.503 |
| Microsoft | 0.808 | 0.482 | 1.156 | 0.216 | -0.099 | 0.520 |
| IBM | 0.430 | 0.099 | 0.738 | -0.162 | -0.580 | 0.213 |
| Xerox | 0.228 | -0.089 | 0.562 | -0.364 | -0.727 | -0.036 |
| Adobe | 0.603 | 0.306 | 0.920 | 0.011 | -0.340 | 0.322 |
| S&P 500 | 0.592 | 0.209 | 1.007 | 0.000 | 0.000 | 0.000 |

## Value at Risk backtest

| series | model | test_months | expected_breaches | observed_breaches | kupiec_p | christoffersen_p |
|---|---|---|---|---|---|---|
| S&P 500 | Historical | 269 | 13.450 | 22 | 0.028 | 0.004 |
| S&P 500 | Normal | 269 | 13.450 | 25 | 0.004 | 0.003 |
| S&P 500 | GARCH(1,1) | 269 | 13.450 | 24 | 0.008 | 0.179 |
| Equal-weight five stocks | Historical | 269 | 13.450 | 20 | 0.086 | 0.047 |
| Equal-weight five stocks | Normal | 269 | 13.450 | 19 | 0.143 | 0.031 |
| Equal-weight five stocks | GARCH(1,1) | 269 | 13.450 | 19 | 0.143 | 0.006 |

## Principal components

| component | variance_share |
|---|---|
| PC1 | 0.480 |
| PC2 | 0.147 |
| PC3 | 0.115 |
| PC4 | 0.105 |
| PC5 | 0.083 |
| PC6 | 0.070 |

## SQL: maximum drawdown

| company | worst_drawdown | trough_date |
|---|---|---|
| Amazon | -0.931 | 2001-09-01 |
| Xerox | -0.921 | 2000-12-01 |
| Apple | -0.796 | 1997-12-01 |
| Adobe | -0.753 | 2002-09-01 |
| Nasdaq Composite | -0.750 | 2002-09-01 |
| Microsoft | -0.669 | 2009-02-01 |
| IBM | -0.628 | 1993-09-01 |
| Google | -0.586 | 2008-11-01 |
| S&P 500 | -0.526 | 2009-02-01 |
| Dell | -0.413 | 2020-03-01 |

## SQL: best performer by calendar year

| company | years_ranked_first | mean_return_in_those_years |
|---|---|---|
| Adobe | 7 | 0.913 |
| Amazon | 7 | 2.399 |
| Apple | 5 | 1.001 |
| IBM | 4 | 0.129 |
| Xerox | 4 | 0.813 |
| Microsoft | 3 | 0.655 |
| Google | 1 | 0.653 |
