# Tabular ML Pipeline

An end to end supervised machine learning pipeline for binary classification on
tabular data. It loads a real clinical dataset, builds a leak free preprocessing
and modeling pipeline, tunes and compares four classifiers with cross validation,
and reports a full metric suite with plots on a held out test set.

## Overview

The project uses the Breast Cancer Wisconsin diagnostic dataset that ships with
scikit-learn, so it runs completely offline. The goal is to predict whether a
tumor is benign or malignant from 30 numeric features computed from digitized
images of fine needle aspirates.

Every model is wrapped in a scikit-learn `Pipeline` so imputation and scaling are
fitted only on training folds. This keeps the evaluation honest and mirrors how
the model would be deployed. The best pipeline is selected by test ROC AUC and
saved to disk for reuse.

## Features

- Stratified train and test split that preserves class balance
- Preprocessing with median imputation and standardization via `ColumnTransformer`
- Four models compared side by side: Logistic Regression, Random Forest,
  Gradient Boosting, and a Support Vector Machine
- Five fold cross validation for a stable generalization estimate
- Hyperparameter tuning with `GridSearchCV` on the logistic regression model
- Full evaluation: accuracy, precision, recall, F1, and ROC AUC
- Diagnostic plots: combined ROC curves, precision recall curve, confusion matrix,
  and tree based feature importance
- Best fitted pipeline persisted with joblib plus a standalone prediction script
- Automated tests covering training, prediction, and model round trip on disk

## Tech stack

- Python 3.9
- scikit-learn for pipelines, models, tuning, and metrics
- pandas and numpy for data handling
- matplotlib for plotting
- joblib for model persistence
- pytest for testing

## How to run

The project depends only on standard scientific Python packages.

```bash
pip install -r requirements.txt

# Train, evaluate, and write all artifacts into results/
python3 src/train.py

# Load the saved pipeline and predict on a few samples
python3 predict.py

# Run the test suite
python3 -m pytest
```

Training runs in a few seconds and writes `metrics.json`, `results.md`, four PNG
plots, and the saved model into `results/`.

## Results

Metrics are computed on a stratified held out test set of 114 samples. The full
comparison table is below with real numbers from the latest run.

| Model | Accuracy | Precision | Recall | F1 | ROC AUC | CV ROC AUC |
| --- | --- | --- | --- | --- | --- | --- |
| logistic_regression | 0.9737 | 0.9726 | 0.9861 | 0.9793 | 0.9957 | 0.9935 |
| svm | 0.9825 | 0.9861 | 0.9861 | 0.9861 | 0.9950 | 0.9940 |
| random_forest | 0.9474 | 0.9583 | 0.9583 | 0.9583 | 0.9937 | 0.9866 |
| gradient_boosting | 0.9561 | 0.9467 | 0.9861 | 0.9660 | 0.9907 | 0.9875 |

The best model by test ROC AUC is logistic regression, with an ROC AUC of 0.9957
and an F1 score of 0.9793. The tuned hyperparameter was `C = 0.1` with an L2
penalty. The support vector machine is a close second and leads on raw accuracy
and F1, which is a useful reminder that model selection depends on the metric you
optimize for.

### ROC curves

![ROC curves](results/roc_curves.png)

### Precision recall curve

![Precision recall curve](results/precision_recall.png)

### Confusion matrix

![Confusion matrix](results/confusion_matrix.png)

### Feature importance

![Feature importance](results/feature_importance.png)

## Project structure

```
tabular-ml-pipeline/
  src/
    data.py       Dataset loading and stratified splitting
    models.py     Preprocessing, model definitions, and tuning grid
    plots.py      Plotting helpers that write figures to disk
    train.py      End to end training, evaluation, and artifact export
  tests/
    test_pipeline.py   Smoke tests for training, prediction, and persistence
  results/        Metrics, plots, and the saved best pipeline
  predict.py      Loads the saved pipeline and predicts on samples
  requirements.txt
  pytest.ini
  LICENSE
  README.md
```

## Extensions

- Add calibration curves and Brier score to assess probability quality
- Introduce SHAP values for per prediction explanations
- Swap in `RandomizedSearchCV` to tune the tree based models over larger spaces
- Wrap the saved pipeline behind a small REST API for online inference
- Extend the loader to accept arbitrary CSV inputs with a configurable target

## License

MIT License. See [LICENSE](LICENSE).
