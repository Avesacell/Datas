# Equity Risk: Apple, Microsoft, IBM, Amazon, Google, Adobe, Xerox and Dell

## Question

How much of each stock's risk comes from the market, has that changed over time, and can monthly downside risk be forecast reliably?

## Data

Monthly prices from January 1990 to June 2022, originally from Yahoo Finance and distributed as Matplotlib's `Stocks.csv` sample. Amazon, Google and Dell have shorter histories.

## Method

1. SQL for calendar-year returns, maximum drawdown and annual rankings.
2. Market model against the S&P 500 with Newey-West standard errors and Holm correction across eight alpha tests.
3. Wald test for a change in alpha and beta at January 2008.
4. Stationary block bootstrap for return-to-risk ratios.
5. One-month 95% Value at Risk (historical, normal, GARCH(1,1) fitted by maximum likelihood), tested out of sample over 269 months with Kupiec and Christoffersen tests.
6. Principal component analysis of return co-movement.

## Findings

- After correcting for multiple testing, Microsoft, Amazon and Google show positive alpha at the 5% level. Apple (adjusted p = 0.058) and Adobe (0.091) do not clear it.
- Microsoft's beta fell from 1.49 to 0.98 and IBM's from 1.23 to 0.78 from 2008. The joint test of alpha and beta rejects stability for both.
- Only Xerox has a return-to-risk ratio whose difference from the S&P 500 is distinguishable from zero, and it is worse. Higher point estimates for Microsoft and Apple are within sampling noise.
- For the S&P 500, all three VaR models had 22 to 25 breaches against 13.45 expected. GARCH was the only one whose breaches did not significantly cluster, but it still understated risk.
- Amazon's worst peak-to-trough fall was 93%.

## Limitations

- These companies were picked knowing they survived, so alpha is biased upward and is not a trading signal.
- No risk-free rate is subtracted. The ratios are mean return over volatility, not Sharpe ratios.
- The index series exclude dividends, and the stock price adjustment is not documented in the source file.
- The GARCH model assumes normal shocks. Student-t shocks are the natural next test.

## Figures

![Growth](figures/growth.png)
![Rolling beta](figures/rolling_beta.png)
![Value at Risk](figures/value_at_risk.png)
![PCA](figures/pca.png)

Full tables: [RESULTS.md](RESULTS.md)
