"""Plotting helpers. All plots are written to disk, never shown."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.metrics import (  # noqa: E402
    ConfusionMatrixDisplay,
    auc,
    precision_recall_curve,
    roc_curve,
)


def plot_roc_curves(fitted, X_test, y_test, out_path):
    """Overlay ROC curves for every fitted model on a single axes."""
    fig, ax = plt.subplots(figsize=(8, 6))
    for name, pipe in fitted.items():
        scores = pipe.predict_proba(X_test)[:, 1]
        fpr, tpr, _ = roc_curve(y_test, scores)
        ax.plot(fpr, tpr, label=f"{name} (AUC = {auc(fpr, tpr):.3f})")
    ax.plot([0, 1], [0, 1], linestyle="--", color="grey", label="chance")
    ax.set_xlabel("False positive rate")
    ax.set_ylabel("True positive rate")
    ax.set_title("ROC curves on held-out test set")
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)


def plot_precision_recall(pipe, X_test, y_test, model_name, out_path):
    """Plot the precision-recall curve for a single model."""
    scores = pipe.predict_proba(X_test)[:, 1]
    precision, recall, _ = precision_recall_curve(y_test, scores)
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(recall, precision, label=model_name)
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.set_title(f"Precision-recall curve ({model_name})")
    ax.legend(loc="lower left")
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)


def plot_confusion_matrix(pipe, X_test, y_test, target_names, out_path):
    """Plot a confusion matrix for the best model."""
    fig, ax = plt.subplots(figsize=(6, 6))
    ConfusionMatrixDisplay.from_estimator(
        pipe, X_test, y_test, display_labels=target_names, cmap="Blues", ax=ax
    )
    ax.set_title("Confusion matrix (best model)")
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)


def plot_feature_importance(pipe, feature_names, out_path, top_n=15):
    """Plot the top feature importances from a fitted tree-based pipeline."""
    model = pipe.named_steps["model"]
    importances = model.feature_importances_
    order = np.argsort(importances)[::-1][:top_n]
    labels = [feature_names[i] for i in order][::-1]
    values = importances[order][::-1]

    fig, ax = plt.subplots(figsize=(9, 7))
    ax.barh(labels, values, color="#2c7fb8")
    ax.set_xlabel("Importance")
    ax.set_title(f"Top {top_n} feature importances (random forest)")
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
