"""Train the CNN classifier and save the model plus training curves.

Runs on CPU in a few minutes by capping the number of training samples and
training for a small number of epochs. Sets seeds for reproducibility, tracks
train and validation loss and accuracy per epoch, and writes the trained model
and a training-curves figure into results/.
"""

import json
import os
import random

import matplotlib
matplotlib.use("Agg")  # headless backend, must be set before pyplot import
import matplotlib.pyplot as plt

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Subset, random_split

from data import load_dataset
from model import SmallCNN

SEED = 42
MAX_TRAIN_SAMPLES = 20000  # cap keeps CPU runtime under a few minutes
VAL_FRACTION = 0.1
BATCH_SIZE = 128
EPOCHS = 6
LR = 1e-3
RESULTS_DIR = "results"
MODEL_PATH = "model.pt"


def set_seed(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def run_epoch(model, loader, criterion, optimizer, device, train: bool):
    model.train() if train else model.eval()
    total_loss, correct, total = 0.0, 0, 0

    with torch.set_grad_enabled(train):
        for images, labels in loader:
            images, labels = images.to(device), labels.to(device)
            if train:
                optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            if train:
                loss.backward()
                optimizer.step()

            total_loss += loss.item() * images.size(0)
            correct += (outputs.argmax(1) == labels).sum().item()
            total += images.size(0)

    return total_loss / total, correct / total


def main():
    set_seed(SEED)
    os.makedirs(RESULTS_DIR, exist_ok=True)
    device = torch.device("cpu")

    bundle = load_dataset()

    # Cap the training data to keep runtime small, then split into train/val.
    full_train = bundle.train_set
    n_available = len(full_train)
    n_use = min(MAX_TRAIN_SAMPLES, n_available)
    generator = torch.Generator().manual_seed(SEED)
    indices = torch.randperm(n_available, generator=generator)[:n_use].tolist()
    capped = Subset(full_train, indices)

    n_val = int(len(capped) * VAL_FRACTION)
    n_train = len(capped) - n_val
    train_set, val_set = random_split(
        capped, [n_train, n_val], generator=torch.Generator().manual_seed(SEED)
    )

    print(f"Dataset: {bundle.name} | train {n_train} | val {n_val} | "
          f"test {len(bundle.test_set)}")

    train_loader = DataLoader(train_set, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_set, batch_size=BATCH_SIZE, shuffle=False)

    model = SmallCNN(in_channels=bundle.in_channels, num_classes=bundle.num_classes)
    model.to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=LR)

    history = {"train_loss": [], "val_loss": [], "train_acc": [], "val_acc": []}

    for epoch in range(1, EPOCHS + 1):
        tr_loss, tr_acc = run_epoch(model, train_loader, criterion, optimizer, device, True)
        va_loss, va_acc = run_epoch(model, val_loader, criterion, optimizer, device, False)
        history["train_loss"].append(tr_loss)
        history["val_loss"].append(va_loss)
        history["train_acc"].append(tr_acc)
        history["val_acc"].append(va_acc)
        print(f"Epoch {epoch}/{EPOCHS} | "
              f"train loss {tr_loss:.4f} acc {tr_acc:.4f} | "
              f"val loss {va_loss:.4f} acc {va_acc:.4f}")

    # Save the model together with the metadata needed for evaluation.
    torch.save(
        {
            "state_dict": model.state_dict(),
            "in_channels": bundle.in_channels,
            "num_classes": bundle.num_classes,
            "class_names": bundle.class_names,
            "dataset_name": bundle.name,
        },
        MODEL_PATH,
    )
    with open(os.path.join(RESULTS_DIR, "history.json"), "w") as f:
        json.dump(history, f, indent=2)

    plot_curves(history, bundle.name)
    print(f"Saved model to {MODEL_PATH} and curves to {RESULTS_DIR}/training_curves.png")


def plot_curves(history, dataset_name):
    epochs = range(1, len(history["train_loss"]) + 1)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    ax1.plot(epochs, history["train_loss"], "o-", label="train")
    ax1.plot(epochs, history["val_loss"], "o-", label="validation")
    ax1.set_title("Loss")
    ax1.set_xlabel("epoch")
    ax1.set_ylabel("cross entropy")
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    ax2.plot(epochs, history["train_acc"], "o-", label="train")
    ax2.plot(epochs, history["val_acc"], "o-", label="validation")
    ax2.set_title("Accuracy")
    ax2.set_xlabel("epoch")
    ax2.set_ylabel("accuracy")
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    fig.suptitle(f"Training curves ({dataset_name})")
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS_DIR, "training_curves.png"), dpi=120)
    plt.close(fig)


if __name__ == "__main__":
    main()
