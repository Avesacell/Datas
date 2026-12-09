import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.datasets import load_diabetes
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import ElasticNetCV, LassoCV, LinearRegression, RidgeCV
from sklearn.model_selection import RepeatedKFold, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from common.stats import corrected_resampled_ttest, run_sql, save, write_results

SEED = 2026


def load():
    data = load_diabetes(as_frame=True, scaled=False)
    X = data.data.rename(columns={
        "s1": "total_cholesterol", "s2": "ldl", "s3": "hdl",
        "s4": "cholesterol_hdl_ratio", "s5": "log_triglycerides", "s6": "glucose"})
    return X, data.target.rename("progression")


def models():
    alphas = np.logspace(-3, 3, 40)
    return {
        "Linear regression": LinearRegression(),
        "Ridge": make_pipeline(StandardScaler(), RidgeCV(alphas=alphas)),
        "Lasso": make_pipeline(StandardScaler(), LassoCV(cv=5)),
        "Elastic net": make_pipeline(StandardScaler(), ElasticNetCV(l1_ratio=[0.2, 0.5, 0.8], cv=5)),
        "Random forest": RandomForestRegressor(
            n_estimators=200, min_samples_leaf=5, max_features=0.5, random_state=SEED),
        "Gradient boosting": HistGradientBoostingRegressor(
            learning_rate=0.03, max_iter=150, max_leaf_nodes=7, random_state=SEED),
    }


def compare(X, y):
    splitter = RepeatedKFold(n_splits=10, n_repeats=5, random_state=SEED)
    splits = list(splitter.split(X))
    errors = {}
    for name, model in models().items():
        errors[name] = np.array([
            np.mean((y.iloc[te] - model.fit(X.iloc[tr], y.iloc[tr]).predict(X.iloc[te])) ** 2)
            for tr, te in splits])
    rows = []
    for name, e in errors.items():
        diff = e - errors["Linear regression"]
        p = np.nan if name == "Linear regression" else corrected_resampled_ttest(diff, 1 / 9)[1]
        rows.append({
            "model": name, "rmse": np.sqrt(e.mean()), "r_squared": 1 - e.mean() / y.var(ddof=0),
            "mse_change_vs_linear": diff.mean(), "corrected_t_p": p})
    return pd.DataFrame(rows).sort_values("rmse")


def inference(X, y):
    Z = (X - X.mean()) / X.std()
    A = np.column_stack([np.ones(len(Z)), Z])
    bread = np.linalg.inv(A.T @ A)
    beta = bread @ A.T @ y
    resid = y - A @ beta
    leverage = np.einsum("ij,jk,ik->i", A, bread, A)
    cov = bread @ (A.T * (resid.to_numpy() / (1 - leverage)) ** 2) @ A @ bread
    se = np.sqrt(np.diag(cov))
    vif = np.diag(np.linalg.inv(np.corrcoef(Z.T)))
    return pd.DataFrame({
        "feature": X.columns, "effect_per_sd": beta[1:], "hc3_se": se[1:],
        "p_value": 2 * stats.t.sf(np.abs(beta[1:] / se[1:]), len(y) - A.shape[1]), "vif": vif})


def stability_selection(X, y, draws=300):
    rng = np.random.default_rng(SEED)
    chosen = np.zeros(X.shape[1])
    for _ in range(draws):
        idx = rng.integers(len(X), size=len(X))
        model = make_pipeline(StandardScaler(), LassoCV(cv=5)).fit(X.iloc[idx], y.iloc[idx])
        chosen += np.abs(model[-1].coef_) > 1e-8
    return pd.DataFrame({"feature": X.columns, "selection_frequency": chosen / draws}).sort_values(
        "selection_frequency", ascending=False)


def conformal(X, y, coverage=0.9, repeats=200):
    covered, widths = [], []
    for seed in range(repeats):
        X_rest, X_test, y_rest, y_test = train_test_split(X, y, test_size=0.2, random_state=seed)
        X_fit, X_cal, y_fit, y_cal = train_test_split(X_rest, y_rest, test_size=0.3, random_state=seed)
        model = LinearRegression().fit(X_fit, y_fit)
        scores = np.sort(np.abs(y_cal - model.predict(X_cal)))
        q = scores[int(np.ceil((len(scores) + 1) * coverage)) - 1]
        covered.append(np.mean(np.abs(y_test - model.predict(X_test)) <= q))
        widths.append(2 * q)
    return pd.DataFrame([{
        "target_coverage": coverage, "mean_empirical_coverage": np.mean(covered),
        "coverage_sd": np.std(covered), "mean_interval_width": np.mean(widths),
        "outcome_range": float(y.max() - y.min())}])


def figures(effects, selection):
    ordered = effects.sort_values("effect_per_sd")
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.errorbar(ordered["effect_per_sd"], ordered["feature"], xerr=1.96 * ordered["hc3_se"], fmt="o", capsize=3)
    ax.axvline(0, color="black", lw=0.8)
    ax.set_title("Linear effects per standard deviation, 95% HC3 intervals")
    save(fig, HERE, "effects.png")

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(selection["feature"][::-1], selection["selection_frequency"][::-1])
    ax.set_title("Lasso selection frequency over 300 bootstrap samples")
    save(fig, HERE, "stability.png")


def main():
    X, y = load()
    sql = run_sql({"patients": X.assign(progression=y)}, HERE / "queries.sql")
    effects = inference(X, y)
    selection = stability_selection(X, y)
    figures(effects, selection)
    write_results(HERE, [
        ("Model comparison, 5x10-fold cross-validation", compare(X, y)),
        ("Linear inference with HC3 errors", effects),
        ("Lasso stability selection", selection),
        ("Split conformal prediction intervals", conformal(X, y)),
        ("SQL: progression by BMI quartile", sql["bmi_quartiles"]),
    ])


if __name__ == "__main__":
    main()
