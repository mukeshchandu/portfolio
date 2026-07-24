"""Driver: multi-tone FFT spectral analysis and windowing effect.

Generates results/spectrum.png and returns detected peak frequencies.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from dsp import multi_tone, magnitude_spectrum, find_peaks_hz

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "results")

FS = 1000.0
DURATION = 1.0
TONES = [50.0, 120.0, 300.0]
AMPS = [1.0, 0.6, 0.3]


def run():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    t, x = multi_tone(TONES, AMPS, duration=DURATION, fs=FS)

    freqs, mag_rect = magnitude_spectrum(x, FS, window=None)
    _, mag_hann = magnitude_spectrum(x, FS, window="hann")

    detected = find_peaks_hz(freqs, mag_rect)
    detected_sorted = np.sort(detected)

    fig, axes = plt.subplots(2, 1, figsize=(9, 7), sharex=True)

    axes[0].plot(t, x, color="#1f77b4", linewidth=0.8)
    axes[0].set_title("Multi-tone test signal (50, 120, 300 Hz)")
    axes[0].set_xlabel("Time (s)")
    axes[0].set_ylabel("Amplitude")
    axes[0].set_xlim(0, 0.1)
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(freqs, mag_rect, label="Rectangular window", color="#1f77b4")
    axes[1].plot(freqs, mag_hann, label="Hann window", color="#d62728", alpha=0.8)
    for f in TONES:
        axes[1].axvline(f, color="gray", linestyle="--", alpha=0.4)
    axes[1].set_title("Magnitude spectrum and windowing effect on leakage")
    axes[1].set_xlabel("Frequency (Hz)")
    axes[1].set_ylabel("Amplitude")
    axes[1].set_xlim(0, 400)
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    fig.tight_layout()
    out_path = os.path.join(RESULTS_DIR, "spectrum.png")
    fig.savefig(out_path, dpi=120)
    plt.close(fig)

    return {
        "tones": TONES,
        "detected": [round(float(f), 2) for f in detected_sorted],
        "spectrum_png": os.path.relpath(out_path, os.path.join(RESULTS_DIR, "..")),
    }


if __name__ == "__main__":
    result = run()
    print("Generated tones:", result["tones"])
    print("Detected peaks (Hz):", result["detected"])
