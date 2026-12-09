import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import matplotlib.cbook as cbook
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from common.stats import (
    block_bootstrap_indices, christoffersen, garch_fit, garch_variance, holm,
    kupiec, ols_hac, run_sql, save, write_results,
)

NAMES = {
    "AAPL": "Apple", "MSFT": "Microsoft", "IBM": "IBM", "XRX": "Xerox", "ADBE": "Adobe",
    "AMZN": "Amazon", "GOOGL": "Google", "DELL": "Dell",
    "^GSPC": "S&P 500", "^IXIC": "Nasdaq Composite",
}
FULL_HISTORY = ["AAPL", "MSFT", "IBM", "XRX", "ADBE"]
SEED = 2026


def load_prices():
    path = cbook.get_sample_data("Stocks.csv", asfileobj=False)
    raw = pd.read_csv(path, comment="#", parse_dates=["Date"]).set_index("Date")
    return raw[raw.index.day == 1].sort_index()


def descriptive(returns):
    rows = []
    for t in returns:
        r = returns[t].dropna()
        rows.append({
            "company": NAMES[t], "months": len(r),
            "ann_mean": 12 * r.mean(), "ann_vol": np.sqrt(12) * r.std(),
            "skew": stats.skew(r), "excess_kurtosis": stats.kurtosis(r),
            "jarque_bera_p": stats.jarque_bera(r).pvalue,
        })
    return pd.DataFrame(rows)


def market_model(returns):
    rows = []
    for t in [c for c in returns if not c.startswith("^")]:
        d = returns[[t, "^GSPC"]].dropna()
        X = np.column_stack([np.ones(len(d)), d["^GSPC"]])
        beta, cov, r2 = ols_hac(d[t], X)
        se = np.sqrt(np.diag(cov))
        rows.append({
            "company": NAMES[t], "months": len(d),
            "alpha_annual": 12 * beta[0],
            "alpha_p": 2 * stats.t.sf(abs(beta[0] / se[0]), len(d) - 2),
            "beta": beta[1], "beta_low": beta[1] - 1.96 * se[1],
            "beta_high": beta[1] + 1.96 * se[1], "r_squared": r2,
        })
    out = pd.DataFrame(rows)
    out.insert(4, "alpha_p_holm", holm(out["alpha_p"]))
    return out


def stability(returns, split="2008-01-01"):
    rows = []
    for t in FULL_HISTORY:
        d = returns[[t, "^GSPC"]].dropna()
        post = (d.index >= split).astype(float)
        m = d["^GSPC"].to_numpy()
        X = np.column_stack([np.ones(len(d)), m, post, post * m])
        beta, cov, _ = ols_hac(d[t], X)
        restriction = beta[2:]
        wald = restriction @ np.linalg.solve(cov[2:, 2:], restriction)
        rows.append({
            "company": NAMES[t], "beta_before_2008": beta[1],
            "beta_from_2008": beta[1] + beta[3], "wald_p": stats.chi2.sf(wald, 2),
        })
    return pd.DataFrame(rows)


def sharpe_intervals(returns, draws=2000):
    rng = np.random.default_rng(SEED)
    cols = FULL_HISTORY + ["^GSPC"]
    d = returns[cols].dropna().to_numpy()

    def ratio(x):
        return np.sqrt(12) * x.mean(axis=0) / x.std(axis=0, ddof=1)

    boot = np.array([ratio(d[i]) for i in block_bootstrap_indices(len(d), 6, draws, rng)])
    point = ratio(d)
    gap = boot - boot[:, [-1]]
    return pd.DataFrame({
        "company": [NAMES[c] for c in cols],
        "return_to_risk": point,
        "ci_low": np.quantile(boot, 0.025, axis=0),
        "ci_high": np.quantile(boot, 0.975, axis=0),
        "gap_to_sp500": point - point[-1],
        "gap_ci_low": np.quantile(gap, 0.025, axis=0),
        "gap_ci_high": np.quantile(gap, 0.975, axis=0),
    })


def value_at_risk(series, label, window=120, level=0.05):
    r = series.dropna()
    values = r.to_numpy()
    z = stats.norm.ppf(level)
    forecasts = {"Historical": [], "Normal": [], "GARCH(1,1)": []}
    params = None
    for t in range(window, len(values)):
        past = values[t - window:t]
        forecasts["Historical"].append(np.quantile(past, level))
        forecasts["Normal"].append(past.mean() + z * past.std(ddof=1))
        history = values[:t]
        if (t - window) % 12 == 0:
            params = garch_fit(history)
        h = garch_variance(params, history, history[:window].var())[-1]
        forecasts["GARCH(1,1)"].append(params[0] + z * np.sqrt(h))
    realised = values[window:]
    rows = []
    for name, f in forecasts.items():
        hits = realised < np.array(f)
        rows.append({
            "series": label, "model": name, "test_months": len(realised),
            "expected_breaches": level * len(realised), "observed_breaches": int(hits.sum()),
            "kupiec_p": kupiec(hits, level), "christoffersen_p": christoffersen(hits),
        })
    path = pd.DataFrame(forecasts, index=r.index[window:])
    path["Realised"] = realised
    return pd.DataFrame(rows), path


def figures(prices, returns, var_path):
    growth = prices[FULL_HISTORY + ["^GSPC"]].dropna()
    fig, ax = plt.subplots(figsize=(8, 4))
    for c in growth:
        ax.plot(growth.index, growth[c] / growth[c].iloc[0], label=NAMES[c], lw=1.2)
    ax.set_yscale("log")
    ax.set_title("Growth of 1 unit invested in January 1990 (log scale)")
    ax.legend(ncol=3, frameon=False)
    save(fig, HERE, "growth.png")

    fig, ax = plt.subplots(figsize=(8, 4))
    for t in FULL_HISTORY:
        beta = returns[t].rolling(60).cov(returns["^GSPC"]) / returns["^GSPC"].rolling(60).var()
        ax.plot(beta.index, beta, label=NAMES[t], lw=1.1)
    ax.axhline(1, color="black", lw=0.8)
    ax.set_title("Rolling 60-month beta against the S&P 500")
    ax.legend(ncol=5, frameon=False)
    save(fig, HERE, "rolling_beta.png")

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(var_path.index, var_path["Realised"], width=25, color="#bbbbbb", label="Realised return")
    for name in ["Historical", "Normal", "GARCH(1,1)"]:
        ax.plot(var_path.index, var_path[name], label=f"{name} 95% VaR", lw=1.1)
    ax.set_title("Out-of-sample Value at Risk, S&P 500")
    ax.legend(ncol=2, frameon=False)
    save(fig, HERE, "value_at_risk.png")

    corr = returns[FULL_HISTORY + ["AMZN"]].dropna().corr()
    values, vectors = np.linalg.eigh(corr)
    order = values.argsort()[::-1]
    loadings = vectors[:, order[:2]] * np.sign(vectors[:, order[:2]].sum(axis=0))
    fig, ax = plt.subplots(figsize=(6, 3.5))
    x = np.arange(len(corr))
    for i in range(2):
        share = values[order[i]] / values.sum()
        ax.bar(x + (i - 0.5) * 0.38, loadings[:, i], 0.38, label=f"PC{i + 1} ({share:.0%} of variance)")
    ax.set_xticks(x, [NAMES[c] for c in corr.columns])
    ax.set_title("Principal component loadings of monthly returns")
    ax.legend(frameon=False)
    save(fig, HERE, "pca.png")
    return pd.DataFrame({
        "component": [f"PC{i + 1}" for i in range(len(values))],
        "variance_share": values[order] / values.sum(),
    })


def main():
    prices = load_prices()
    returns = prices.pct_change(fill_method=None).iloc[1:]
    long = prices.reset_index().melt("Date", var_name="ticker", value_name="price").dropna()
    long["company"] = long["ticker"].map(NAMES)
    long["date"] = long.pop("Date").dt.strftime("%Y-%m-%d")
    sql = run_sql({"prices": long}, HERE / "queries.sql")

    index_var, path = value_at_risk(returns["^GSPC"], "S&P 500")
    portfolio_var, _ = value_at_risk(returns[FULL_HISTORY].mean(axis=1), "Equal-weight five stocks")
    pca = figures(prices, returns, path)

    write_results(HERE, [
        ("Descriptive statistics", descriptive(returns)),
        ("Market model with Newey-West errors", market_model(returns)),
        ("Structural stability at January 2008", stability(returns)),
        ("Return-to-risk ratio, stationary block bootstrap", sharpe_intervals(returns)),
        ("Value at Risk backtest", pd.concat([index_var, portfolio_var])),
        ("Principal components", pca),
        ("SQL: maximum drawdown", sql["max_drawdown"]),
        ("SQL: best performer by calendar year", sql["leaders"]),
    ])


if __name__ == "__main__":
    main()
