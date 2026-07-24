"""Model definitions and preprocessing pipelines."""

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

RANDOM_STATE = 42


def build_preprocessor(feature_names):
    """Build a ColumnTransformer that imputes then scales all numeric columns."""
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    return ColumnTransformer(
        transformers=[("numeric", numeric_pipeline, feature_names)],
        remainder="drop",
    )


def build_models():
    """Return a dict of named estimators to compare.

    Each estimator is wrapped downstream in a full pipeline with the shared
    preprocessor so scaling and imputation are learned on training folds only.
    """
    return {
        "logistic_regression": LogisticRegression(
            max_iter=5000, random_state=RANDOM_STATE
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=300, random_state=RANDOM_STATE, n_jobs=1
        ),
        "gradient_boosting": GradientBoostingClassifier(random_state=RANDOM_STATE),
        "svm": SVC(probability=True, random_state=RANDOM_STATE),
    }


def make_pipeline(estimator, feature_names):
    """Wrap an estimator with the shared preprocessing pipeline."""
    return Pipeline(
        steps=[
            ("preprocess", build_preprocessor(feature_names)),
            ("model", estimator),
        ]
    )


def logistic_param_grid():
    """Hyperparameter grid for tuning the logistic regression model."""
    return {
        "model__C": [0.01, 0.1, 1.0, 10.0],
        "model__penalty": ["l2"],
    }
