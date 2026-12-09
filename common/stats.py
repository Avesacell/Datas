import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import optimize, stats
from scipy.special import xlogy

plt.rcParams.update({
    "figure.dpi": 130,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "font.size": 9,
    "savefig.bbox": "tight",
})


def ols_hac(y, X, lags=None):
    y, X = np.asarray(y, float), np.asarray(X, float)
    n, k = X.shape
    if lags is None:
        lags = int(np.floor(4 * (n / 100) ** (2 / 9)))
    bread = np.linalg.pinv(X.T @ X)
    beta = bread @ X.T @ y
    resid = y - X @ beta
    u = X * resid[:, None]
    meat = u.T @ u
    for lag in range(1, lags + 1):
        gamma = u[lag:].T @ u[:-lag]
        meat += (1 - lag / (lags + 1)) * (gamma + gamma.T)
    cov = bread @ meat @ bread * n / (n - k)
    r2 = 1 - resid @ resid / ((y - y.mean()) @ (y - y.mean()))
    return beta, cov, r2


def holm(p_values):
    p = np.asarray(p_values, float)
    order = np.argsort(p)
    adjusted = np.maximum.accumulate((len(p) - np.arange(len(p))) * p[order])
    out = np.empty_like(p)
    out[order] = np.minimum(adjusted, 1)
    return out


def block_bootstrap_indices(n, mean_block, draws, rng):
    for _ in range(draws):
        idx = np.empty(n, int)
        idx[0] = rng.integers(n)
        restart = rng.random(n) < 1 / mean_block
        starts = rng.integers(n, size=n)
        for t in range(1, n):
            idx[t] = starts[t] if restart[t] else (idx[t - 1] + 1) % n
        yield idx


def garch_variance(params, returns, initial):
    mu, omega, alpha, beta = params
    e = returns - mu
    h = np.empty(len(returns) + 1)
    h[0] = initial
    for t in range(len(returns)):
        h[t + 1] = omega + alpha * e[t] ** 2 + beta * h[t]
    return h


def garch_fit(returns):
    r = np.asarray(returns, float)
    var = r.var()

    def nll(p):
        if p[2] + p[3] >= 0.999:
            return 1e10
        h = garch_variance(p, r, var)[:-1]
        return 0.5 * np.sum(np.log(2 * np.pi * h) + (r - p[0]) ** 2 / h)

    bounds = [(-0.1, 0.1), (1e-7, var), (0, 0.5), (0, 0.998)]
    fits = [
        optimize.minimize(nll, [r.mean(), var * (1 - a - b), a, b], bounds=bounds, method="L-BFGS-B")
        for a, b in [(0.1, 0.8), (0.05, 0.9), (0.2, 0.6)]
    ]
    return min(fits, key=lambda f: f.fun).x


def kupiec(hits, p):
    n, x = len(hits), int(np.sum(hits))
    phat = x / n
    lr = -2 * (xlogy(n - x, 1 - p) + xlogy(x, p) - xlogy(n - x, 1 - phat) - xlogy(x, phat))
    return float(stats.chi2.sf(lr, 1))


def christoffersen(hits):
    h = np.asarray(hits, int)
    counts = np.zeros((2, 2))
    for a, b in zip(h[:-1], h[1:]):
        counts[a, b] += 1
    n00, n01, n10, n11 = counts.ravel()
    pi = (n01 + n11) / counts.sum()
    pi0 = n01 / max(n00 + n01, 1)
    pi1 = n11 / max(n10 + n11, 1)
    null = xlogy(n00 + n10, 1 - pi) + xlogy(n01 + n11, pi)
    alt = xlogy(n00, 1 - pi0) + xlogy(n01, pi0) + xlogy(n10, 1 - pi1) + xlogy(n11, pi1)
    return float(stats.chi2.sf(-2 * (null - alt), 1))


def corrected_resampled_ttest(differences, test_fraction_ratio):
    d = np.asarray(differences, float)
    n = len(d)
    se = np.sqrt((1 / n + test_fraction_ratio) * d.var(ddof=1))
    t = d.mean() / se
    return float(t), float(2 * stats.t.sf(abs(t), n - 1))


def run_sql(tables, sql_path):
    con = sqlite3.connect(":memory:")
    for name, frame in tables.items():
        frame.to_sql(name, con, index=False)
    results = {}
    for block in Path(sql_path).read_text().split(";"):
        query = block.strip()
        if query:
            name = query.split()[2]
            con.execute(query)
            results[name] = pd.read_sql(f"SELECT * FROM {name}", con)
    con.close()
    return results


def markdown_table(frame, digits=3):
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            if np.isnan(v):
                return "n/a"
            return f"{v:.{digits}f}"
        return str(v)

    head = "| " + " | ".join(map(str, frame.columns)) + " |"
    rule = "|" + "---|" * len(frame.columns)
    body = ["| " + " | ".join(fmt(v) for v in row) + " |" for row in frame.itertuples(index=False)]
    return "\n".join([head, rule, *body])


def write_results(folder, sections):
    text = "\n\n".join(f"## {title}\n\n{markdown_table(frame)}" for title, frame in sections)
    (Path(folder) / "RESULTS.md").write_text("# Results\n\n" + text + "\n")


def save(fig, folder, name):
    out = Path(folder) / "figures"
    out.mkdir(exist_ok=True)
    fig.savefig(out / name)
    plt.close(fig)
