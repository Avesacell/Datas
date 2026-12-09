import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score, roc_curve
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from common.stats import run_sql, save, write_results

SEED = 2026
TARGET_SENSITIVITY = 0.98


def load():
    data = load_breast_cancer(as_frame=True)
    X = data.data
    y = (data.target == 0).astype(int).to_numpy()
    return X, y


def candidates():
    inner = StratifiedKFold(5, shuffle=True, random_state=SEED)
    return {
        "Logistic regression": GridSearchCV(
            make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000)),
            {"logisticregression__C": [0.01, 0.1, 1, 10]}, cv=inner, scoring="neg_log_loss"),
        "RBF support vector machine": CalibratedClassifierCV(
            GridSearchCV(
                make_pipeline(StandardScaler(), SVC()),
                {"svc__C": [0.1, 1, 10], "svc__gamma": ["scale", 0.01]}, cv=inner, scoring="roc_auc"),
            cv=inner),
        "Random forest": GridSearchCV(
            RandomForestClassifier(n_estimators=200, random_state=SEED),
            {"max_features": ["sqrt", 0.3]}, cv=inner, scoring="neg_log_loss"),
        "Gradient boosting": GridSearchCV(
            HistGradientBoostingClassifier(random_state=SEED),
            {"learning_rate": [0.03, 0.1], "max_leaf_nodes": [7, 15]}, cv=inner, scoring="neg_log_loss"),
    }


def nested_predictions(model, X, y):
    outer = StratifiedKFold(10, shuffle=True, random_state=SEED + 1)
    inner = StratifiedKFold(5, shuffle=True, random_state=SEED + 2)
    probability = np.empty(len(y))
    flagged = np.empty(len(y), int)
    for train, test in outer.split(X, y):
        training_scores = cross_val_predict(
            model, X.iloc[train], y[train], cv=inner, method="predict_proba")[:, 1]
        threshold = np.quantile(training_scores[y[train] == 1], 1 - TARGET_SENSITIVITY, method="lower")
        model.fit(X.iloc[train], y[train])
        probability[test] = model.predict_proba(X.iloc[test])[:, 1]
        flagged[test] = probability[test] >= threshold
    return probability, flagged


def calibration_parameters(y, p):
    clipped = np.clip(p, 1e-6, 1 - 1e-6)
    logit = np.log(clipped / (1 - clipped)).reshape(-1, 1)
    fit = LogisticRegression(C=np.inf, max_iter=10000).fit(logit, y)
    return fit.intercept_[0], fit.coef_[0, 0]


def bootstrap_indices(y, draws=2000):
    rng = np.random.default_rng(SEED)
    positive, negative = np.flatnonzero(y == 1), np.flatnonzero(y == 0)
    return [np.concatenate([rng.choice(positive, len(positive)), rng.choice(negative, len(negative))])
            for _ in range(draws)]


def evaluate(y, predictions):
    samples = bootstrap_indices(y)
    reference = "Logistic regression"
    auc_samples = {n: np.array([roc_auc_score(y[i], p[i]) for i in samples]) for n, (p, _) in predictions.items()}
    performance, clinical = [], []
    for name, (p, flag) in predictions.items():
        low, high = np.quantile(auc_samples[name], [0.025, 0.975])
        diff = np.quantile(auc_samples[name] - auc_samples[reference], [0.025, 0.975])
        intercept, slope = calibration_parameters(y, p)
        performance.append({
            "model": name, "roc_auc": roc_auc_score(y, p), "auc_low": low, "auc_high": high,
            "auc_diff_low": diff[0], "auc_diff_high": diff[1],
            "pr_auc": average_precision_score(y, p), "brier": brier_score_loss(y, p),
            "calibration_intercept": intercept, "calibration_slope": slope,
        })
        tp = int(((flag == 1) & (y == 1)).sum())
        fn = int(((flag == 0) & (y == 1)).sum())
        tn = int(((flag == 0) & (y == 0)).sum())
        fp = int(((flag == 1) & (y == 0)).sum())
        clinical.append({
            "model": name, "sensitivity": tp / (tp + fn), "specificity": tn / (tn + fp),
            "ppv": tp / (tp + fp), "npv": tn / (tn + fn),
            "missed_cancers": fn, "false_alarms": fp,
        })
    return pd.DataFrame(performance), pd.DataFrame(clinical)


def figures(y, predictions):
    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4))
    for name, (p, _) in predictions.items():
        fpr, tpr, _ = roc_curve(y, p)
        left.plot(fpr, tpr, label=name, lw=1.2)
        observed, predicted = calibration_curve(y, p, n_bins=8, strategy="quantile")
        right.plot(predicted, observed, marker="o", ms=3, label=name, lw=1)
    right.plot([0, 1], [0, 1], color="black", lw=0.8)
    left.set(title="ROC curves (out of fold)", xlabel="False positive rate", ylabel="True positive rate")
    right.set(title="Calibration", xlabel="Predicted probability", ylabel="Observed frequency")
    left.legend(frameon=False)
    save(fig, HERE, "roc_calibration.png")

    thresholds = np.linspace(0.01, 0.6, 60)
    fig, ax = plt.subplots(figsize=(7, 4))
    for name, (p, _) in predictions.items():
        benefit = [(((p >= t) & (y == 1)).sum() - ((p >= t) & (y == 0)).sum() * t / (1 - t)) / len(y)
                   for t in thresholds]
        ax.plot(thresholds, benefit, label=name, lw=1.2)
    ax.plot(thresholds, y.mean() - (1 - y.mean()) * thresholds / (1 - thresholds), "k--", label="Treat all", lw=0.9)
    ax.axhline(0, color="black", lw=0.8, label="Treat none")
    ax.set(title="Decision curve analysis", xlabel="Threshold probability", ylabel="Net benefit", ylim=(-0.05, 0.4))
    ax.legend(frameon=False)
    save(fig, HERE, "decision_curve.png")


def importance(X, y):
    rows = []
    for train, test in StratifiedKFold(5, shuffle=True, random_state=SEED).split(X, y):
        model = candidates()["Logistic regression"].fit(X.iloc[train], y[train])
        result = permutation_importance(
            model, X.iloc[test], y[test], n_repeats=20, random_state=SEED, scoring="neg_log_loss")
        rows.append(result.importances_mean)
    table = pd.DataFrame({"feature": X.columns, "log_loss_increase": np.mean(rows, axis=0)})
    return table.sort_values("log_loss_increase", ascending=False).head(8)


def main():
    X, y = load()
    frame = X.rename(columns=lambda c: c.replace(" ", "_"))
    frame["diagnosis"] = np.where(y == 1, "Malignant", "Benign")
    sql = run_sql({"tumours": frame}, HERE / "queries.sql")
    predictions = {name: nested_predictions(model, X, y) for name, model in candidates().items()}
    performance, clinical = evaluate(y, predictions)
    figures(y, predictions)
    write_results(HERE, [
        ("Discrimination and calibration", performance),
        ("Operating point targeting 98% sensitivity", clinical),
        ("Permutation importance, logistic regression", importance(X, y)),
        ("SQL: class profile", sql["class_profile"]),
        ("SQL: malignancy by tumour radius quintile", sql["radius_quintiles"]),
    ])


if __name__ == "__main__":
    main()
