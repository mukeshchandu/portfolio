"""Closed-form theoretical BER expressions used as reference curves.

The Q-function is written in terms of the complementary error function:

    Q(x) = 0.5 * erfc(x / sqrt(2)).
"""

import numpy as np
from scipy.special import erfc


def q_function(x):
    """Gaussian tail probability Q(x)."""
    return 0.5 * erfc(np.asarray(x, dtype=float) / np.sqrt(2.0))


def ber_bpsk(ebn0_db):
    """Theoretical BER for BPSK: Q(sqrt(2 Eb/N0))."""
    ebn0 = 10.0 ** (np.asarray(ebn0_db, dtype=float) / 10.0)
    return q_function(np.sqrt(2.0 * ebn0))


def ber_qpsk(ebn0_db):
    """Theoretical BER for Gray-coded QPSK.

    With Gray coding QPSK has the same BER as BPSK, Q(sqrt(2 Eb/N0)).
    """
    return ber_bpsk(ebn0_db)


def ber_16qam(ebn0_db):
    """Approximate theoretical BER for Gray-coded 16-QAM.

    Uses the standard union-bound style approximation

        Pb ~= (4/k) * (1 - 1/sqrt(M)) * Q(sqrt(3 k /(M-1) * Eb/N0))

    with M = 16 and k = 4, which reduces to (3/4) Q(sqrt(0.8 Eb/N0)).
    """
    ebn0 = 10.0 ** (np.asarray(ebn0_db, dtype=float) / 10.0)
    m = 16
    k = 4
    factor = (4.0 / k) * (1.0 - 1.0 / np.sqrt(m))
    arg = np.sqrt(3.0 * k / (m - 1) * ebn0)
    return factor * q_function(arg)


THEORY = {
    "BPSK": ber_bpsk,
    "QPSK": ber_qpsk,
    "16QAM": ber_16qam,
}
