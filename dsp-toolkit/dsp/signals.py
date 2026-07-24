"""Signal generators for testing and demos."""

import numpy as np


def time_axis(duration, fs):
    """Return a time vector of the given duration (s) sampled at fs (Hz)."""
    n = int(round(duration * fs))
    return np.arange(n) / fs


def multi_tone(freqs, amps=None, duration=1.0, fs=1000.0):
    """Generate a sum of pure sinusoids.

    Args:
        freqs: iterable of tone frequencies in Hz.
        amps: optional iterable of amplitudes (defaults to all ones).
        duration: signal length in seconds.
        fs: sampling frequency in Hz.

    Returns:
        (t, x) where t is the time axis and x is the signal.
    """
    freqs = np.atleast_1d(np.asarray(freqs, dtype=float))
    if amps is None:
        amps = np.ones_like(freqs)
    amps = np.atleast_1d(np.asarray(amps, dtype=float))
    t = time_axis(duration, fs)
    x = np.zeros_like(t)
    for f, a in zip(freqs, amps):
        x += a * np.sin(2.0 * np.pi * f * t)
    return t, x


def noisy_signal(freq=50.0, duration=1.0, fs=1000.0, noise_std=0.5, seed=0):
    """A single clean tone plus additive white Gaussian noise."""
    rng = np.random.default_rng(seed)
    t = time_axis(duration, fs)
    clean = np.sin(2.0 * np.pi * freq * t)
    noise = rng.normal(0.0, noise_std, size=t.shape)
    return t, clean, clean + noise


def ecg_like(duration=5.0, fs=500.0, heart_rate=60.0):
    """Synthesize a simple ECG-like waveform.

    The waveform is a train of Gaussian bumps approximating the QRS complex,
    with small P and T waves. It is deterministic and noise free.
    """
    t = time_axis(duration, fs)
    beat_period = 60.0 / heart_rate
    x = np.zeros_like(t)

    def gaussian(center, width, amp):
        return amp * np.exp(-0.5 * ((t - center) / width) ** 2)

    n_beats = int(np.floor(duration / beat_period))
    for k in range(n_beats + 1):
        c = k * beat_period + 0.2
        if c > duration:
            continue
        # P wave, QRS complex (Q dip, R spike, S dip), and T wave.
        x += gaussian(c - 0.18, 0.025, 0.12)
        x += gaussian(c - 0.02, 0.010, -0.15)
        x += gaussian(c, 0.010, 1.0)
        x += gaussian(c + 0.02, 0.010, -0.25)
        x += gaussian(c + 0.25, 0.045, 0.25)
    return t, x


def chirp_signal(f0=20.0, f1=200.0, duration=2.0, fs=1000.0):
    """Linear chirp sweeping from f0 to f1 Hz over the duration."""
    t = time_axis(duration, fs)
    k = (f1 - f0) / duration
    phase = 2.0 * np.pi * (f0 * t + 0.5 * k * t ** 2)
    return t, np.sin(phase)
