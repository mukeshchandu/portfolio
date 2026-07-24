"""Tests for the CNN model."""

import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model import SmallCNN  # noqa: E402


def test_forward_output_shape():
    """A forward pass returns logits of shape (batch, num_classes)."""
    batch_size, num_classes = 5, 10
    model = SmallCNN(in_channels=1, num_classes=num_classes)
    model.eval()
    x = torch.randn(batch_size, 1, 28, 28)
    out = model(x)
    assert out.shape == (batch_size, num_classes)


def test_forward_handles_small_images():
    """Adaptive pooling lets the model accept 8x8 inputs (digits fallback)."""
    model = SmallCNN(in_channels=1, num_classes=10)
    model.eval()
    x = torch.randn(3, 1, 8, 8)
    out = model(x)
    assert out.shape == (3, 10)
