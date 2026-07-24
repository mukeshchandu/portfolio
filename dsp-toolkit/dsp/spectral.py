"""FFT based spectral analysis helpers."""

import numpy as np
from scipy.signal import find_peaks


def magnitude_spectrum(x, fs, window=None):
    """Compute the single sided magnitude spectrum of a real signal.

    Args:
        x: real valued input signal.
        fs: sampling frequency in Hz.
        window: optional window name. Only "hann" is special cased; any other
            value (or None) uses a rectangular window.

    Returns:
        (freqs, mag) where freqs are the positive frequency bins in Hz and mag
        is the amplitude corrected magnitude at each bin.
    """
    x = np.asarray(x, dtype=float)
    n = x.size
    if window == "hann":
        w = np.hanning(n)
    else:
        w = np.ones(n)
    coherent_gain = w.sum() / n

    xw = x * w
    spectrum = np.fft.rfft(xw)
    freqs = np.fft.rfftfreq(n, d=1.0 / fs)

    # Amplitude scaling: divide by N, correct for window gain, and double the
    # non DC / non Nyquist bins to account for the negative frequencies.
    mag = np.abs(spectrum) / n / coherent_gain
    if mag.size > 1:
        mag[1:-1] *= 2.0
    return freqs, mag


def find_peaks_hz(freqs, mag, height_ratio=0.25, min_distance_hz=5.0):
    """Return the frequencies of spectral peaks, strongest first.

    Args:
        freqs: frequency axis in Hz.
        mag: magnitude spectrum aligned with freqs.
        height_ratio: minimum peak height as a fraction of the max magnitude.
        min_distance_hz: minimum spacing between reported peaks.

    Returns:
        A numpy array of peak frequencies in Hz sorted by descending magnitude.
    """
    if mag.size == 0:
        return np.array([])
    df = freqs[1] - freqs[0]
    distance = max(1, int(round(min_distance_hz / df)))
    height = height_ratio * mag.max()
    idx, _ = find_peaks(mag, height=height, distance=distance)
    order = np.argsort(mag[idx])[::-1]
    return freqs[idx[order]]
