"""Modulation and demodulation for BPSK, QPSK and 16-QAM.

All constellations are normalized to unit average symbol energy so that the
Eb/N0 to noise-variance conversion in the channel module stays clean and the
simulated bit error rates line up with the closed-form theory curves.

Bit-to-symbol mappings are Gray coded, which guarantees that adjacent
constellation points differ by a single bit and keeps the bit error rate close
to the symbol error rate divided by the number of bits per symbol.
"""

import numpy as np

# Bits carried by one symbol for each supported scheme.
BITS_PER_SYMBOL = {"BPSK": 1, "QPSK": 2, "16QAM": 4}


def _gray_map_16qam():
    """Return the Gray-coded 16-QAM constellation as a lookup table.

    The 4 bits of a symbol split into 2 bits for the in-phase (I) axis and 2
    bits for the quadrature (Q) axis. Each pair of bits selects an amplitude
    level from {-3, -1, 1, 3} using a Gray code so that neighbouring levels
    differ by one bit. The whole grid is scaled by 1/sqrt(10) so that the
    average symbol energy is exactly 1.
    """
    # Gray code for two bits -> amplitude level.
    gray_levels = {(0, 0): -3, (0, 1): -1, (1, 1): 1, (1, 0): 3}
    norm = np.sqrt(10.0)
    table = {}
    for b0 in (0, 1):
        for b1 in (0, 1):
            for b2 in (0, 1):
                for b3 in (0, 1):
                    i_level = gray_levels[(b0, b1)]
                    q_level = gray_levels[(b2, b3)]
                    symbol = (i_level + 1j * q_level) / norm
                    table[(b0, b1, b2, b3)] = symbol
    return table


_QAM16_TABLE = _gray_map_16qam()
_QAM16_SYMBOLS = np.array(list(_QAM16_TABLE.values()))
_QAM16_BITS = np.array(list(_QAM16_TABLE.keys()))


def modulate(bits, scheme):
    """Map a 1-D array of bits to complex baseband symbols.

    The number of bits must be a multiple of the bits-per-symbol for the
    chosen scheme.
    """
    bits = np.asarray(bits).astype(int).ravel()
    k = BITS_PER_SYMBOL[scheme]
    if bits.size % k != 0:
        raise ValueError("bit count %d is not a multiple of %d" % (bits.size, k))

    if scheme == "BPSK":
        # 0 -> -1, 1 -> +1. Unit energy already.
        return (2 * bits - 1).astype(complex)

    if scheme == "QPSK":
        pairs = bits.reshape(-1, 2)
        i = 2 * pairs[:, 0] - 1
        q = 2 * pairs[:, 1] - 1
        return (i + 1j * q) / np.sqrt(2.0)

    if scheme == "16QAM":
        quads = bits.reshape(-1, 4)
        symbols = np.empty(quads.shape[0], dtype=complex)
        for idx, quad in enumerate(quads):
            symbols[idx] = _QAM16_TABLE[tuple(quad)]
        return symbols

    raise ValueError("unknown scheme %r" % scheme)


def demodulate(symbols, scheme):
    """Recover bits from received symbols by nearest-symbol (ML) detection."""
    symbols = np.asarray(symbols).ravel()

    if scheme == "BPSK":
        bits = (symbols.real > 0).astype(int)
        return bits

    if scheme == "QPSK":
        i_bits = (symbols.real > 0).astype(int)
        q_bits = (symbols.imag > 0).astype(int)
        return np.column_stack((i_bits, q_bits)).ravel()

    if scheme == "16QAM":
        # Minimum-distance detection against the full constellation.
        dist = np.abs(symbols[:, None] - _QAM16_SYMBOLS[None, :])
        nearest = np.argmin(dist, axis=1)
        bits = _QAM16_BITS[nearest]
        return bits.ravel()

    raise ValueError("unknown scheme %r" % scheme)


def constellation_points(scheme):
    """Return the ideal (noise-free) constellation points for a scheme."""
    if scheme == "BPSK":
        return np.array([-1.0, 1.0], dtype=complex)
    if scheme == "QPSK":
        pts = np.array([1 + 1j, 1 - 1j, -1 + 1j, -1 - 1j]) / np.sqrt(2.0)
        return pts
    if scheme == "16QAM":
        return _QAM16_SYMBOLS.copy()
    raise ValueError("unknown scheme %r" % scheme)
