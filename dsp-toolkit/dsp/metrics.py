"""Signal quality metrics."""

import numpy as np


def snr_db(clean, noisy):
    """Signal-to-noise ratio in dB, treating (noisy - clean) as the noise.

    Args:
        clean: the reference (ground truth) signal.
        noisy: the measured or recovered signal, aligned with clean.

    Returns:
        10 * log10(signal_power / noise_power) in dB.
    """
    clean = np.asarray(clean, dtype=float)
    noisy = np.asarray(noisy, dtype=float)
    noise = noisy - clean
    signal_power = np.mean(clean ** 2)
    noise_power = np.mean(noise ** 2)
    if noise_power <= 0:
        return float("inf")
    return 10.0 * np.log10(signal_power / noise_power)
