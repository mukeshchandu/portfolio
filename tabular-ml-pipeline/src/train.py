"""End-to-end training and evaluation entry point.

Running this module loads the dataset, tunes and trains four models with
cross-validation, evaluates them on a held-out test set, writes a metrics
table and plots into results/, and saves the best fitted pipeline to disk.
"""

import json
import os
import warnings
from pathlib import Path

# Some macOS BLAS backends emit spurious "... encountered in matmul"
# RuntimeWarnings during the linear solver. They are false positives and do not
# affect the fitted coefficients, so we silence that specific message.
warnings.filterwarnings("ignore", message=".*encountered in matmul.*")

import joblib
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, cross_val_score

from data import load_dataset
from models import build_models, logistic_param_grid, make_pipeline
from plots import (
    plot_confusion_matrix,
    plot_feature_importance,
    plot_precision_recall,
    plot_roc_curves,
)

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
MODEL_PATH = RESULTS_DIR / "best_model.pkl"
CV_FOLDS = 5
RANDOM_STATE = 42


def evaluate(pipe, X_test, y_test):
    """Compute the full metric suite for a fitted pipeline on the test set."""
    y_pred = pipe.predict(X_test)
    y_score = pipe.predict_proba(X_test)[:, 1]
    return {
        "accuracy": accuracy_score(y_test, y_pred),
        "precision": precision_score(y_test, y_pred),
        "recall": recall_score(y_test, y_pred),
        "f1": f1_score(y_test, y_pred),
        "roc_auc": roc_auc_score(y_test, y_score),
    }


def train_all(data):
    """Fit every model and return fitted pipelines plus test metrics and CV scores."""
    fitted = {}
    metrics = {}
    cv_scores = {}

    for name, estimator in build_models().items():
        pipe = make_pipeline(estimator, data.feature_names)

        # Cross-validate on the training set for an honest generalization estimate.
        scores = cross_val_score(
            pipe, data.X_train, data.y_train, cv=CV_FOLDS, scoring="roc_auc"
        )
        cv_scores[name] = {"mean_roc_auc": scores.mean(), "std_roc_auc": scores.std()}

        # Hyperparameter tuning for the logistic regression model.
        if name == "logistic_regression":
            search = GridSearchCV(
                pipe,
                logistic_param_grid(),
                cv=CV_FOLDS,
                scoring="roc_auc",
                n_jobs=1,
            )
            search.fit(data.X_train, data.y_train)
            pipe = search.best_estimator_
            cv_scores[name]["best_params"] = search.best_params_
            cv_scores[name]["tuned_cv_roc_auc"] = search.best_score_
        else:
            pipe.fit(data.X_train, data.y_train)

        fitted[name] = pipe
        metrics[name] = evaluate(pipe, data.X_test, data.y_test)

    return fitted, metrics, cv_scores


def pick_best(metrics):
    """Select the best model by test ROC AUC."""
    return max(metrics, key=lambda name: metrics[name]["roc_auc"])


def write_results_md(metrics, cv_scores, best_name, path):
    """Write a human-readable markdown metrics report."""
    header = "| Model | Accuracy | Precision | Recall | F1 | ROC AUC | CV ROC AUC |"
    divider = "| --- | --- | --- | --- | --- | --- | --- |"
    rows = []
    for name, m in sorted(
        metrics.items(), key=lambda kv: kv[1]["roc_auc"], reverse=True
    ):
        cv_mean = cv_scores[name]["mean_roc_auc"]
        rows.append(
            f"| {name} | {m['accuracy']:.4f} | {m['precision']:.4f} | "
            f"{m['recall']:.4f} | {m['f1']:.4f} | {m['roc_auc']:.4f} | "
            f"{cv_mean:.4f} |"
        )

    best_params = cv_scores["logistic_regression"].get("best_params", {})

    lines = [
        "# Results",
        "",
        "Breast Cancer Wisconsin binary classification. Metrics are computed on "
        "a stratified held-out test set (20 percent of the data).",
        "",
        "## Model comparison",
        "",
        header,
        divider,
        *rows,
        "",
        f"Best model by ROC AUC: **{best_name}**.",
        "",
        "## Tuned hyperparameters (logistic regression)",
        "",
        f"`{best_params}`",
        "",
        "## Plots",
        "",
        "![ROC curves](roc_curves.png)",
        "",
        "![Precision-recall curve](precision_recall.png)",
        "",
        "![Confusion matrix](confusion_matrix.png)",
        "",
        "![Feature importance](feature_importance.png)",
        "",
    ]
    path.write_text("\n".join(lines))


def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    data = load_dataset()

    fitted, metrics, cv_scores = train_all(data)
    best_name = pick_best(metrics)
    best_pipe = fitted[best_name]

    # Persist metrics.
    payload = {
        "dataset": "breast_cancer_wisconsin",
        "n_train": int(len(data.X_train)),
        "n_test": int(len(data.X_test)),
        "best_model": best_name,
        "test_metrics": metrics,
        "cross_validation": cv_scores,
    }
    (RESULTS_DIR / "metrics.json").write_text(json.dumps(payload, indent=2))
    write_results_md(metrics, cv_scores, best_name, RESULTS_DIR / "results.md")

    # Plots.
    plot_roc_curves(fitted, data.X_test, data.y_test, RESULTS_DIR / "roc_curves.png")
    plot_precision_recall(
        best_pipe,
        data.X_test,
        data.y_test,
        best_name,
        RESULTS_DIR / "precision_recall.png",
    )
    plot_confusion_matrix(
        best_pipe,
        data.X_test,
        data.y_test,
        data.target_names,
        RESULTS_DIR / "confusion_matrix.png",
    )
    plot_feature_importance(
        fitted["random_forest"],
        data.feature_names,
        RESULTS_DIR / "feature_importance.png",
    )

    # Save the best fitted pipeline.
    joblib.dump(best_pipe, MODEL_PATH)

    print(f"Best model: {best_name}")
    for name, m in metrics.items():
        print(
            f"  {name:20s} acc={m['accuracy']:.4f} f1={m['f1']:.4f} "
            f"roc_auc={m['roc_auc']:.4f}"
        )
    print(f"Artifacts written to {RESULTS_DIR}")


if __name__ == "__main__":
    main()
