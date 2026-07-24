"""Driver (bonus): spectrogram of a linear chirp.

Generates results/spectrogram.png.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import spectrogram

from dsp import chirp_signal

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "results")

FS = 1000.0
F0 = 20.0
F1 = 400.0
DURATION = 3.0


def run():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    t, x = chirp_signal(f0=F0, f1=F1, duration=DURATION, fs=FS)

    f, tau, Sxx = spectrogram(x, fs=FS, nperseg=256, noverlap=192)
    Sxx_db = 10.0 * np.log10(Sxx + 1e-12)

    fig, ax = plt.subplots(figsize=(9, 5))
    mesh = ax.pcolormesh(tau, f, Sxx_db, shading="gouraud", cmap="magma")
    ax.set_title("Spectrogram of a linear chirp (%.0f to %.0f Hz)" % (F0, F1))
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Frequency (Hz)")
    ax.set_ylim(0, 500)
    fig.colorbar(mesh, ax=ax, label="Power (dB)")

    fig.tight_layout()
    out_path = os.path.join(RESULTS_DIR, "spectrogram.png")
    fig.savefig(out_path, dpi=120)
    plt.close(fig)

    return {
        "f0": F0,
        "f1": F1,
        "spectrogram_png": os.path.relpath(out_path, os.path.join(RESULTS_DIR, "..")),
    }


if __name__ == "__main__":
    result = run()
    print("Chirp swept %.0f -> %.0f Hz" % (result["f0"], result["f1"]))
