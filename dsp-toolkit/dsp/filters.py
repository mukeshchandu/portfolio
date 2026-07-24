"""Filter design and application using scipy.signal."""

import numpy as np
from scipy.signal import firwin, butter, iirnotch, freqz, filtfilt, lfilter


def design_fir_lowpass(cutoff, fs, numtaps=101, window="hann"):
    """Design an FIR low-pass filter via the window method.

    Returns filter taps b (with a implicitly equal to [1]).
    """
    return firwin(numtaps, cutoff, fs=fs, window=window)


def design_fir_bandpass(low, high, fs, numtaps=101, window="hann"):
    """Design an FIR band-pass filter via the window method."""
    return firwin(numtaps, [low, high], fs=fs, window=window, pass_zero=False)


def design_iir_lowpass(cutoff, fs, order=4):
    """Design a Butterworth IIR low-pass filter. Returns (b, a)."""
    return butter(order, cutoff, btype="low", fs=fs)


def design_iir_bandpass(low, high, fs, order=4):
    """Design a Butterworth IIR band-pass filter. Returns (b, a)."""
    return butter(order, [low, high], btype="band", fs=fs)


def design_notch(freq, fs, quality=30.0):
    """Design an IIR notch (band-stop) filter at freq. Returns (b, a)."""
    return iirnotch(freq, quality, fs=fs)


def apply_filter(b, a, x, zero_phase=True):
    """Apply a filter to a signal.

    Args:
        b, a: filter coefficients. For FIR filters pass a=1.
        x: input signal.
        zero_phase: if True use filtfilt (no phase distortion), else lfilter.
    """
    if zero_phase:
        return filtfilt(b, a, x)
    return lfilter(b, a, x)


def frequency_response(b, a, fs, worN=2048):
    """Return (freqs_hz, magnitude_db, phase_deg) of a filter."""
    w, h = freqz(b, a, worN=worN, fs=fs)
    mag_db = 20.0 * np.log10(np.maximum(np.abs(h), 1e-12))
    phase_deg = np.unwrap(np.angle(h)) * 180.0 / np.pi
    return w, mag_db, phase_deg


def attenuation_db(b, a, freq, fs):
    """Return the attenuation (positive dB) of a filter at a given frequency."""
    w, h = freqz(b, a, worN=8192, fs=fs)
    idx = int(np.argmin(np.abs(w - freq)))
    gain = np.abs(h[idx])
    return -20.0 * np.log10(max(gain, 1e-12))
