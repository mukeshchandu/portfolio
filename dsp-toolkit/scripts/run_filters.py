"""Driver: FIR and IIR filter design, responses, and application.

Generates results/filter.png and returns measured attenuation figures.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from dsp import (
    multi_tone,
    design_fir_lowpass,
    design_iir_lowpass,
    apply_filter,
    frequency_response,
    attenuation_db,
    magnitude_spectrum,
)

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "results")

FS = 1000.0
CUTOFF = 100.0
PASS_TONE = 40.0
STOP_TONE = 250.0


def run():
    os.makedirs(RESULTS_DIR, exist_ok=True)

    fir_b = design_fir_lowpass(CUTOFF, FS, numtaps=101)
    iir_b, iir_a = design_iir_lowpass(CUTOFF, FS, order=4)

    f_fir, mag_fir, ph_fir = frequency_response(fir_b, 1.0, FS)
    f_iir, mag_iir, ph_iir = frequency_response(iir_b, iir_a, FS)

    fir_atten = attenuation_db(fir_b, 1.0, STOP_TONE, FS)
    iir_atten = attenuation_db(iir_b, iir_a, STOP_TONE, FS)

    # Apply to a two-tone signal: a low tone to keep and a high tone to remove.
    t, x = multi_tone([PASS_TONE, STOP_TONE], [1.0, 1.0], duration=1.0, fs=FS)
    y = apply_filter(iir_b, iir_a, x)

    freqs, mag_in = magnitude_spectrum(x, FS)
    _, mag_out = magnitude_spectrum(y, FS)

    fig, axes = plt.subplots(2, 2, figsize=(11, 8))

    axes[0, 0].plot(f_fir, mag_fir, label="FIR (window)", color="#1f77b4")
    axes[0, 0].plot(f_iir, mag_iir, label="IIR (Butterworth)", color="#d62728")
    axes[0, 0].axvline(CUTOFF, color="gray", linestyle="--", alpha=0.5)
    axes[0, 0].set_title("Low-pass magnitude response")
    axes[0, 0].set_xlabel("Frequency (Hz)")
    axes[0, 0].set_ylabel("Magnitude (dB)")
    axes[0, 0].set_ylim(-80, 5)
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)

    axes[0, 1].plot(f_fir, ph_fir, label="FIR", color="#1f77b4")
    axes[0, 1].plot(f_iir, ph_iir, label="IIR", color="#d62728")
    axes[0, 1].set_title("Phase response")
    axes[0, 1].set_xlabel("Frequency (Hz)")
    axes[0, 1].set_ylabel("Phase (degrees)")
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)

    axes[1, 0].plot(t, x, label="Input", color="#1f77b4", alpha=0.6)
    axes[1, 0].plot(t, y, label="Filtered", color="#d62728")
    axes[1, 0].set_title("Time domain: 40 Hz + 250 Hz, IIR low-pass applied")
    axes[1, 0].set_xlabel("Time (s)")
    axes[1, 0].set_ylabel("Amplitude")
    axes[1, 0].set_xlim(0, 0.1)
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3)

    axes[1, 1].plot(freqs, mag_in, label="Input", color="#1f77b4", alpha=0.6)
    axes[1, 1].plot(freqs, mag_out, label="Filtered", color="#d62728")
    axes[1, 1].set_title("Frequency domain: high tone removed")
    axes[1, 1].set_xlabel("Frequency (Hz)")
    axes[1, 1].set_ylabel("Amplitude")
    axes[1, 1].set_xlim(0, 400)
    axes[1, 1].legend()
    axes[1, 1].grid(True, alpha=0.3)

    fig.tight_layout()
    out_path = os.path.join(RESULTS_DIR, "filter.png")
    fig.savefig(out_path, dpi=120)
    plt.close(fig)

    return {
        "cutoff": CUTOFF,
        "stop_tone": STOP_TONE,
        "fir_atten_db": round(float(fir_atten), 1),
        "iir_atten_db": round(float(iir_atten), 1),
        "filter_png": os.path.relpath(out_path, os.path.join(RESULTS_DIR, "..")),
    }


if __name__ == "__main__":
    result = run()
    print("FIR attenuation at %.0f Hz: %.1f dB" % (STOP_TONE, result["fir_atten_db"]))
    print("IIR attenuation at %.0f Hz: %.1f dB" % (STOP_TONE, result["iir_atten_db"]))
