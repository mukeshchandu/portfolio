# Results

Breast Cancer Wisconsin binary classification. Metrics are computed on a stratified held-out test set (20 percent of the data).

## Model comparison

| Model | Accuracy | Precision | Recall | F1 | ROC AUC | CV ROC AUC |
| --- | --- | --- | --- | --- | --- | --- |
| logistic_regression | 0.9737 | 0.9726 | 0.9861 | 0.9793 | 0.9957 | 0.9935 |
| svm | 0.9825 | 0.9861 | 0.9861 | 0.9861 | 0.9950 | 0.9940 |
| random_forest | 0.9474 | 0.9583 | 0.9583 | 0.9583 | 0.9937 | 0.9866 |
| gradient_boosting | 0.9561 | 0.9467 | 0.9861 | 0.9660 | 0.9907 | 0.9875 |

Best model by ROC AUC: **logistic_regression**.

## Tuned hyperparameters (logistic regression)

`{'model__C': 0.1, 'model__penalty': 'l2'}`

## Plots

![ROC curves](roc_curves.png)

![Precision-recall curve](precision_recall.png)

![Confusion matrix](confusion_matrix.png)

![Feature importance](feature_importance.png)
