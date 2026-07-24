"""Monte Carlo bit error rate simulation over an AWGN channel."""

import numpy as np

from . import modulation
from .channel import awgn


def simulate_ber(scheme, ebn0_db, num_bits, rng=None):
    """Estimate BER for one scheme at one Eb/N0 point by Monte Carlo.

    Random bits are modulated, passed through AWGN, demodulated with
    nearest-symbol detection and compared against the transmitted bits.
    """
    if rng is None:
        rng = np.random.default_rng()

    k = modulation.BITS_PER_SYMBOL[scheme]
    # Trim to a whole number of symbols.
    num_bits = (num_bits // k) * k

    tx_bits = rng.integers(0, 2, size=num_bits)
    tx_symbols = modulation.modulate(tx_bits, scheme)
    rx_symbols = awgn(tx_symbols, ebn0_db, k, rng=rng)
    rx_bits = modulation.demodulate(rx_symbols, scheme)

    errors = int(np.count_nonzero(rx_bits != tx_bits))
    ber = errors / num_bits
    return ber, errors, num_bits


def sweep_ber(scheme, ebn0_range, num_bits, seed=0):
    """Run :func:`simulate_ber` across a range of Eb/N0 values."""
    rng = np.random.default_rng(seed)
    bers = []
    for ebn0_db in ebn0_range:
        ber, _, _ = simulate_ber(scheme, ebn0_db, num_bits, rng=rng)
        bers.append(ber)
    return np.array(bers)
