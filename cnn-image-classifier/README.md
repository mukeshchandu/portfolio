# CNN Image Classifier

A convolutional neural network that classifies clothing images from the
FashionMNIST dataset, built with PyTorch. The project trains a compact CNN on
CPU in under a minute and reaches a real test accuracy of **88.09%** on the
10,000 image test set.

## Overview

FashionMNIST is a drop-in replacement for the classic MNIST digits, with ten
categories of clothing (t-shirts, trousers, coats, sneakers and so on) as
28x28 grayscale images. This repository contains a small but complete training
pipeline: data loading with augmentation, a three block convolutional network,
a proper train/validation split, and a full evaluation stage that produces
per-class metrics, a confusion matrix and a grid of sample predictions.

The goal was to keep the whole thing lightweight and reproducible. It runs end
to end on a laptop CPU, sets seeds for repeatable results, and saves every
artifact needed to understand how the model performed.

## Features

- Compact three block CNN with batch normalization and dropout
- Data augmentation with random horizontal flips and normalization
- Train/validation split with per-epoch loss and accuracy tracking
- Full test evaluation: overall accuracy, per-class precision and recall,
  and a confusion matrix
- Saved training curves, confusion matrix and sample prediction figures
- Trained model checkpoint plus a standalone inference script
- Graceful dataset fallback chain (FashionMNIST, then MNIST, then digits)
- Unit test for the model forward pass

## Tech stack

- Python 3.9
- PyTorch 2.8 and torchvision 0.23 (CPU)
- scikit-learn for the classification report and confusion matrix
- matplotlib for figures
- pytest for testing

## How to run

Install the dependencies (a virtual environment is recommended):

```bash
pip install -r requirements.txt
```

Train the model. This downloads FashionMNIST into `data/` on the first run:

```bash
python3 train.py
```

Evaluate the trained model on the test set and generate all figures:

```bash
python3 evaluate.py
```

Classify a few random test samples with the saved model:

```bash
python3 predict.py --num 8
```

Run the tests:

```bash
python3 -m pytest tests/ -v
```

## Results

The model was trained for 6 epochs on 20,000 FashionMNIST training images
(18,000 train, 2,000 validation) and evaluated on the full 10,000 image test
set. The dataset actually used for the committed results was **FashionMNIST**.

**Final test accuracy: 88.09%**

Training and validation curves:

![Training curves](results/training_curves.png)

Confusion matrix on the test set:

![Confusion matrix](results/confusion_matrix.png)

Sample predictions (green titles are correct, red are wrong):

![Sample predictions](results/sample_predictions.png)

The model handles distinct classes such as trousers, bags and ankle boots very
well (f1 scores above 0.94), while the hardest class is "shirt", which is
easily confused with t-shirts, pullovers and coats. Full per-class numbers are
in [results/results.md](results/results.md) and
[results/metrics.json](results/metrics.json).

## Architecture

The network is defined in `model.py` as `SmallCNN`:

- Block 1: Conv(1 -> 32) + BatchNorm + ReLU + MaxPool
- Block 2: Conv(32 -> 64) + BatchNorm + ReLU + MaxPool
- Block 3: Conv(64 -> 128) + BatchNorm + ReLU
- Adaptive average pool to a 4x4 grid
- Classifier: Dropout + Linear(2048 -> 256) + ReLU + Dropout + Linear(256 -> 10)

The adaptive average pool makes the model independent of the input image size,
so the same architecture works for both the 28x28 FashionMNIST images and the
8x8 images from the scikit-learn digits fallback. Training uses the Adam
optimizer with cross entropy loss.

## Project structure

```
cnn-image-classifier/
├── model.py            # SmallCNN architecture
├── data.py             # dataset loading with fallback chain
├── train.py            # training loop, saves model and curves
├── evaluate.py         # test evaluation, metrics and figures
├── predict.py          # inference on a few samples
├── tests/
│   └── test_model.py   # forward pass shape tests
├── results/            # metrics and generated figures
├── model.pt            # trained model checkpoint
├── requirements.txt
├── LICENSE
└── README.md
```

## Extensions

A few directions that would build naturally on this project:

- Add a learning rate scheduler and train for more epochs to push accuracy higher
- Try deeper or residual blocks and compare parameter count against accuracy
- Export the model to ONNX or TorchScript for portable inference
- Wrap `predict.py` in a small web interface for uploading and classifying images
- Add test time augmentation and measure the accuracy gain
