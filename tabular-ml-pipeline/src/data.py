"""Dataset loading and train/test splitting utilities."""

from dataclasses import dataclass

import pandas as pd
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split

RANDOM_STATE = 42
TEST_SIZE = 0.2


@dataclass
class Dataset:
    """Container for a split tabular dataset."""

    X_train: pd.DataFrame
    X_test: pd.DataFrame
    y_train: pd.Series
    y_test: pd.Series
    feature_names: list
    target_names: list


def load_dataset() -> Dataset:
    """Load the Breast Cancer Wisconsin dataset and split it.

    The split is stratified on the target so the class balance is preserved
    across the training and test partitions.
    """
    raw = load_breast_cancer(as_frame=True)
    X = raw.data
    y = raw.target

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        stratify=y,
        random_state=RANDOM_STATE,
    )

    return Dataset(
        X_train=X_train,
        X_test=X_test,
        y_train=y_train,
        y_test=y_test,
        feature_names=list(X.columns),
        target_names=list(raw.target_names),
    )
