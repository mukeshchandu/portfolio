"""Evaluate the trained model on the held-out test set.

Loads the saved model, computes overall accuracy, a per-class precision/recall
report and a confusion matrix, and saves a grid of sample predictions. Metrics
are written to results/results.md and results/metrics.json.
"""

import json
import os

import matplotlib
matplotlib.use("Agg")  # headless backend, must be set before pyplot import
import matplotlib.pyplot as plt

import numpy as np
import torch
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from torch.utils.data import DataLoader

from data import load_dataset
from model import SmallCNN

RESULTS_DIR = "results"
MODEL_PATH = "model.pt"
BATCH_SIZE = 256


def load_model():
    checkpoint = torch.load(MODEL_PATH, map_location="cpu")
    model = SmallCNN(
        in_channels=checkpoint["in_channels"],
        num_classes=checkpoint["num_classes"],
    )
    model.load_state_dict(checkpoint["state_dict"])
    model.eval()
    return model, checkpoint


def collect_predictions(model, loader):
    all_preds, all_labels = [], []
    with torch.no_grad():
        for images, labels in loader:
            preds = model(images).argmax(1)
            all_preds.append(preds.numpy())
            all_labels.append(labels.numpy())
    return np.concatenate(all_preds), np.concatenate(all_labels)


def plot_confusion(cm, class_names):
    fig, ax = plt.subplots(figsize=(8, 7))
    im = ax.imshow(cm, cmap="Blues")
    fig.colorbar(im, ax=ax)
    ax.set_xticks(range(len(class_names)))
    ax.set_yticks(range(len(class_names)))
    ax.set_xticklabels(class_names, rotation=45, ha="right")
    ax.set_yticklabels(class_names)
    ax.set_xlabel("predicted")
    ax.set_ylabel("true")
    ax.set_title("Confusion matrix")
    thresh = cm.max() / 2.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(j, i, cm[i, j], ha="center", va="center",
                    color="white" if cm[i, j] > thresh else "black", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS_DIR, "confusion_matrix.png"), dpi=120)
    plt.close(fig)


def plot_samples(dataset, model, class_names, n=16):
    loader = DataLoader(dataset, batch_size=n, shuffle=True)
    images, labels = next(iter(loader))
    with torch.no_grad():
        preds = model(images).argmax(1)

    cols = 4
    rows = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(2.4 * cols, 2.6 * rows))
    for idx, ax in enumerate(axes.flat):
        if idx >= n:
            ax.axis("off")
            continue
        img = images[idx].squeeze().numpy()
        ax.imshow(img, cmap="gray")
        ax.axis("off")
        true_name = class_names[labels[idx]]
        pred_name = class_names[preds[idx]]
        color = "green" if preds[idx] == labels[idx] else "red"
        ax.set_title(f"p: {pred_name}\nt: {true_name}", color=color, fontsize=8)
    fig.suptitle("Sample test predictions")
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS_DIR, "sample_predictions.png"), dpi=120)
    plt.close(fig)


def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    bundle = load_dataset()
    model, checkpoint = load_model()
    class_names = checkpoint["class_names"]

    test_loader = DataLoader(bundle.test_set, batch_size=BATCH_SIZE, shuffle=False)
    preds, labels = collect_predictions(model, test_loader)

    accuracy = accuracy_score(labels, preds)
    report_text = classification_report(labels, preds, target_names=class_names, digits=4)
    report_dict = classification_report(
        labels, preds, target_names=class_names, digits=4, output_dict=True
    )
    cm = confusion_matrix(labels, preds)

    plot_confusion(cm, class_names)
    plot_samples(bundle.test_set, model, class_names)

    metrics = {
        "dataset": checkpoint["dataset_name"],
        "test_accuracy": accuracy,
        "num_test_samples": int(len(labels)),
        "per_class": report_dict,
    }
    with open(os.path.join(RESULTS_DIR, "metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)

    with open(os.path.join(RESULTS_DIR, "results.md"), "w") as f:
        f.write("# Results\n\n")
        f.write(f"Dataset: **{checkpoint['dataset_name']}**\n\n")
        f.write(f"Test samples: {len(labels)}\n\n")
        f.write(f"**Overall test accuracy: {accuracy * 100:.2f}%**\n\n")
        f.write("## Per-class report\n\n")
        f.write("```\n")
        f.write(report_text)
        f.write("\n```\n\n")
        f.write("## Figures\n\n")
        f.write("![Training curves](training_curves.png)\n\n")
        f.write("![Confusion matrix](confusion_matrix.png)\n\n")
        f.write("![Sample predictions](sample_predictions.png)\n")

    print(f"Test accuracy: {accuracy * 100:.2f}%")
    print(report_text)
    print(f"Saved metrics and figures to {RESULTS_DIR}/")


if __name__ == "__main__":
    main()
