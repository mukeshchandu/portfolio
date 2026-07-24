"""Load the saved pipeline and run a prediction on a sample.

Usage:
    python3 predict.py
"""

from pathlib import Path

import joblib
from sklearn.datasets import load_breast_cancer

MODEL_PATH = Path(__file__).resolve().parent / "results" / "best_model.pkl"


def load_model():
    """Load the fitted pipeline saved by the training run."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"No model found at {MODEL_PATH}. Run `python3 src/train.py` first."
        )
    return joblib.load(MODEL_PATH)


def main():
    model = load_model()
    raw = load_breast_cancer(as_frame=True)
    target_names = raw.target_names

    # Take a few samples to demonstrate prediction.
    sample = raw.data.iloc[:5]
    preds = model.predict(sample)
    probs = model.predict_proba(sample)[:, 1]

    print("Sample predictions:")
    for i, (pred, prob) in enumerate(zip(preds, probs)):
        label = target_names[pred]
        print(f"  row {i}: predicted={label} (p_malignant_class={prob:.4f})")


if __name__ == "__main__":
    main()
