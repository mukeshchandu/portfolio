"""Additive white Gaussian noise (AWGN) channel.

The constellations in :mod:`modulation` are normalized to unit average symbol
energy (Es = 1). For a scheme carrying k bits per symbol the relationship
between energy per bit and energy per symbol is Es = k * Eb, so

    Eb/N0 (linear) = (Es / k) / N0 = 1 / (k * N0)

which rearranges to the two-sided noise power spectral density

    N0 = 1 / (k * Eb/N0_linear).

The complex noise has total variance N0, split evenly as N0/2 per real
dimension (in-phase and quadrature).
"""

import numpy as np


def ebn0_to_noise_std(ebn0_db, bits_per_symbol):
    """Return the per-dimension Gaussian noise standard deviation.

    Assumes unit average symbol energy. The returned value is the standard
    deviation applied independently to the real and imaginary parts.
    """
    ebn0_linear = 10.0 ** (ebn0_db / 10.0)
    n0 = 1.0 / (bits_per_symbol * ebn0_linear)
    return np.sqrt(n0 / 2.0)


def awgn(symbols, ebn0_db, bits_per_symbol, rng=None):
    """Add complex AWGN to a symbol array for a given Eb/N0 in dB."""
    if rng is None:
        rng = np.random.default_rng()
    symbols = np.asarray(symbols)
    sigma = ebn0_to_noise_std(ebn0_db, bits_per_symbol)
    noise = sigma * (rng.standard_normal(symbols.shape)
                     + 1j * rng.standard_normal(symbols.shape))
    return symbols + noise
