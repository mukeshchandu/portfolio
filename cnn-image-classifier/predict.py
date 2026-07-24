"""Run inference with the trained model on a few random test samples.

Usage:
    python3 predict.py [--num N]

Loads the saved model and prints the predicted class, true class and the
model's confidence for a handful of test images.
"""

import argparse

import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader

from data import load_dataset
from model import SmallCNN

MODEL_PATH = "model.pt"


def load_model():
    checkpoint = torch.load(MODEL_PATH, map_location="cpu")
    model = SmallCNN(
        in_channels=checkpoint["in_channels"],
        num_classes=checkpoint["num_classes"],
    )
    model.load_state_dict(checkpoint["state_dict"])
    model.eval()
    return model, checkpoint


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--num", type=int, default=8, help="number of samples")
    args = parser.parse_args()

    bundle = load_dataset()
    model, checkpoint = load_model()
    class_names = checkpoint["class_names"]

    loader = DataLoader(bundle.test_set, batch_size=args.num, shuffle=True)
    images, labels = next(iter(loader))

    with torch.no_grad():
        probs = F.softmax(model(images), dim=1)
        confidences, preds = probs.max(1)

    print(f"Dataset: {checkpoint['dataset_name']}")
    print(f"{'#':>3}  {'predicted':<14}{'true':<14}{'confidence':>10}  {'ok':>3}")
    print("-" * 48)
    for i in range(len(preds)):
        pred_name = class_names[preds[i]]
        true_name = class_names[labels[i]]
        ok = "yes" if preds[i] == labels[i] else "no"
        print(f"{i:>3}  {pred_name:<14}{true_name:<14}"
              f"{confidences[i].item() * 100:>9.2f}%  {ok:>3}")


if __name__ == "__main__":
    main()
