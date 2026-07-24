"""Dataset loading with a graceful fallback chain.

Preferred dataset is FashionMNIST. If the download fails we fall back to
MNIST, and if that also fails we fall back to the small scikit-learn digits
dataset. The active dataset is reported so the rest of the pipeline can label
its outputs correctly.
"""

from dataclasses import dataclass
from typing import List

import numpy as np
import torch
from torch.utils.data import TensorDataset

DATA_DIR = "data"

FASHION_CLASSES = [
    "T-shirt/top", "Trouser", "Pullover", "Dress", "Coat",
    "Sandal", "Shirt", "Sneaker", "Bag", "Ankle boot",
]
DIGIT_CLASSES = [str(i) for i in range(10)]


@dataclass
class DatasetBundle:
    name: str
    in_channels: int
    num_classes: int
    class_names: List[str]
    train_transform: object
    eval_transform: object
    train_set: object
    test_set: object


def _torchvision_bundle(name: str):
    """Try to build a FashionMNIST or MNIST bundle."""
    import torchvision.transforms as T
    from torchvision import datasets

    if name == "FashionMNIST":
        dataset_cls = datasets.FashionMNIST
        mean, std = (0.2860,), (0.3530,)
        class_names = FASHION_CLASSES
    else:
        dataset_cls = datasets.MNIST
        mean, std = (0.1307,), (0.3081,)
        class_names = DIGIT_CLASSES

    train_transform = T.Compose([
        T.RandomHorizontalFlip(),
        T.ToTensor(),
        T.Normalize(mean, std),
    ])
    eval_transform = T.Compose([
        T.ToTensor(),
        T.Normalize(mean, std),
    ])

    train_set = dataset_cls(DATA_DIR, train=True, download=True, transform=train_transform)
    test_set = dataset_cls(DATA_DIR, train=False, download=True, transform=eval_transform)

    return DatasetBundle(
        name=name,
        in_channels=1,
        num_classes=10,
        class_names=class_names,
        train_transform=train_transform,
        eval_transform=eval_transform,
        train_set=train_set,
        test_set=test_set,
    )


def _digits_bundle():
    """Build a TensorDataset bundle from sklearn load_digits (8x8 images)."""
    from sklearn.datasets import load_digits
    from sklearn.model_selection import train_test_split

    data = load_digits()
    images = data.images.astype(np.float32) / 16.0  # scale 0..16 -> 0..1
    images = images[:, None, :, :]  # add channel dim -> (N, 1, 8, 8)
    targets = data.target.astype(np.int64)

    x_train, x_test, y_train, y_test = train_test_split(
        images, targets, test_size=0.2, random_state=42, stratify=targets
    )

    train_set = TensorDataset(torch.from_numpy(x_train), torch.from_numpy(y_train))
    test_set = TensorDataset(torch.from_numpy(x_test), torch.from_numpy(y_test))

    return DatasetBundle(
        name="sklearn-digits",
        in_channels=1,
        num_classes=10,
        class_names=DIGIT_CLASSES,
        train_transform=None,
        eval_transform=None,
        train_set=train_set,
        test_set=test_set,
    )


def load_dataset() -> DatasetBundle:
    """Return a dataset bundle using the fallback chain."""
    for name in ("FashionMNIST", "MNIST"):
        try:
            print(f"Attempting to load {name} ...")
            bundle = _torchvision_bundle(name)
            print(f"Loaded {name}.")
            return bundle
        except Exception as exc:  # noqa: BLE001 - report and try next source
            print(f"Could not load {name}: {exc}")

    print("Falling back to sklearn digits dataset ...")
    bundle = _digits_bundle()
    print("Loaded sklearn-digits.")
    return bundle
