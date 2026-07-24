"""Smoke tests for the tabular ML pipeline."""

import sys
from pathlib import Path

import joblib
import numpy as np

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from data import load_dataset  # noqa: E402
from models import build_models, make_pipeline  # noqa: E402


def test_dataset_split_is_stratified():
    data = load_dataset()
    assert len(data.X_train) > 0
    assert len(data.X_test) > 0
    assert len(data.feature_names) == data.X_train.shape[1]
    # Class balance preserved within a small tolerance.
    train_rate = data.y_train.mean()
    test_rate = data.y_test.mean()
    assert abs(train_rate - test_rate) < 0.05


def test_pipeline_trains_and_predicts():
    data = load_dataset()
    estimator = build_models()["logistic_regression"]
    pipe = make_pipeline(estimator, data.feature_names)
    pipe.fit(data.X_train, data.y_train)

    preds = pipe.predict(data.X_test)
    assert len(preds) == len(data.X_test)
    assert set(np.unique(preds)).issubset({0, 1})

    # A trained model on this clean dataset should be clearly better than chance.
    accuracy = (preds == data.y_test.to_numpy()).mean()
    assert accuracy > 0.8


def test_saved_model_loads_and_predicts(tmp_path):
    data = load_dataset()
    estimator = build_models()["random_forest"]
    pipe = make_pipeline(estimator, data.feature_names)
    pipe.fit(data.X_train, data.y_train)

    model_file = tmp_path / "model.pkl"
    joblib.dump(pipe, model_file)

    loaded = joblib.load(model_file)
    preds = loaded.predict(data.X_test.iloc[:5])
    probs = loaded.predict_proba(data.X_test.iloc[:5])
    assert len(preds) == 5
    assert probs.shape == (5, 2)
