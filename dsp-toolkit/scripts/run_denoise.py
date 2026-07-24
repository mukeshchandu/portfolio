"""Driver: ECG-like denoising demo with a notch and a low-pass filter.

Removes 50 Hz powerline hum and broadband noise, and quotes the SNR
improvement. Generates results/denoise.png.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from dsp import (
    ecg_like,
    design_notch,
    design_iir_lowpass,
    apply_filter,
    snr_db,
    magnitude_spectrum,
)

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "results")

FS = 500.0
DURATION = 5.0
HUM_FREQ = 50.0
LOWPASS_CUTOFF = 40.0


def run():
    os.makedirs(RESULTS_DIR, exist_ok=True)

    t, clean = ecg_like(duration=DURATION, fs=FS, heart_rate=60.0)

    rng = np.random.default_rng(42)
    white = rng.normal(0.0, 0.08, size=t.shape)
    hum = 0.3 * np.sin(2.0 * np.pi * HUM_FREQ * t)
    noisy = clean + white + hum

    # Remove the powerline hum, then reduce broadband noise.
    notch_b, notch_a = design_notch(HUM_FREQ, FS, quality=30.0)
    stage1 = apply_filter(notch_b, notch_a, noisy)

    lp_b, lp_a = design_iir_lowpass(LOWPASS_CUTOFF, FS, order=4)
    recovered = apply_filter(lp_b, lp_a, stage1)

    snr_before = snr_db(clean, noisy)
    snr_after = snr_db(clean, recovered)
    improvement = snr_after - snr_before

    freqs, mag_noisy = magnitude_spectrum(noisy, FS)
    _, mag_recovered = magnitude_spectrum(recovered, FS)

    fig, axes = plt.subplots(3, 1, figsize=(10, 9))

    axes[0].plot(t, noisy, color="#7f7f7f", linewidth=0.6, label="Noisy")
    axes[0].plot(t, clean, color="#1f77b4", linewidth=1.0, label="Clean reference")
    axes[0].set_title("Noisy ECG-like signal (white noise + 50 Hz hum)")
    axes[0].set_xlabel("Time (s)")
    axes[0].set_ylabel("Amplitude")
    axes[0].set_xlim(0, 2)
    axes[0].legend(loc="upper right")
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(t, clean, color="#1f77b4", linewidth=1.0, label="Clean reference")
    axes[1].plot(t, recovered, color="#d62728", linewidth=1.0, label="Recovered")
    axes[1].set_title(
        "Recovered signal after notch + low-pass (SNR %.1f -> %.1f dB)"
        % (snr_before, snr_after)
    )
    axes[1].set_xlabel("Time (s)")
    axes[1].set_ylabel("Amplitude")
    axes[1].set_xlim(0, 2)
    axes[1].legend(loc="upper right")
    axes[1].grid(True, alpha=0.3)

    axes[2].plot(freqs, mag_noisy, color="#7f7f7f", label="Noisy")
    axes[2].plot(freqs, mag_recovered, color="#d62728", label="Recovered")
    axes[2].axvline(HUM_FREQ, color="black", linestyle="--", alpha=0.4, label="50 Hz hum")
    axes[2].set_title("Spectrum before and after denoising")
    axes[2].set_xlabel("Frequency (Hz)")
    axes[2].set_ylabel("Amplitude")
    axes[2].set_xlim(0, 120)
    axes[2].legend(loc="upper right")
    axes[2].grid(True, alpha=0.3)

    fig.tight_layout()
    out_path = os.path.join(RESULTS_DIR, "denoise.png")
    fig.savefig(out_path, dpi=120)
    plt.close(fig)

    return {
        "snr_before_db": round(float(snr_before), 2),
        "snr_after_db": round(float(snr_after), 2),
        "snr_improvement_db": round(float(improvement), 2),
        "denoise_png": os.path.relpath(out_path, os.path.join(RESULTS_DIR, "..")),
    }


if __name__ == "__main__":
    result = run()
    print("SNR before: %.2f dB" % result["snr_before_db"])
    print("SNR after:  %.2f dB" % result["snr_after_db"])
    print("Improvement: %.2f dB" % result["snr_improvement_db"])
