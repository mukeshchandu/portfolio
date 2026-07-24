"""Tests for the digital communications simulator."""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src import modulation
from src.simulate import simulate_ber
from src.theory import ber_bpsk, ber_qpsk


def test_modulation_roundtrip_noiseless():
    """Every scheme should recover its own bits with no channel noise."""
    rng = np.random.default_rng(1)
    for scheme in ("BPSK", "QPSK", "16QAM"):
        k = modulation.BITS_PER_SYMBOL[scheme]
        bits = rng.integers(0, 2, size=1000 * k)
        symbols = modulation.modulate(bits, scheme)
        recovered = modulation.demodulate(symbols, scheme)
        assert np.array_equal(bits, recovered)


def test_unit_average_symbol_energy():
    """Constellations should be normalized to unit average energy."""
    for scheme in ("BPSK", "QPSK", "16QAM"):
        pts = modulation.constellation_points(scheme)
        assert abs(np.mean(np.abs(pts) ** 2) - 1.0) < 1e-9


def test_bpsk_low_ber_at_high_snr():
    """At 10 dB Eb/N0 BPSK BER must be very low."""
    rng = np.random.default_rng(42)
    ber, _, _ = simulate_ber("BPSK", 10.0, 2_000_000, rng=rng)
    assert ber < 1e-4


def test_bpsk_qpsk_match():
    """BPSK and QPSK BER curves should be near identical (Gray-coded QPSK)."""
    rng = np.random.default_rng(7)
    for ebn0 in (4.0, 8.0):
        ber_b, _, _ = simulate_ber("BPSK", ebn0, 2_000_000, rng=rng)
        ber_q, _, _ = simulate_ber("QPSK", ebn0, 2_000_000, rng=rng)
        # Relative difference should be small.
        assert abs(ber_b - ber_q) < 0.2 * max(ber_b, ber_q)


def test_simulation_tracks_theory():
    """Simulated BER should be close to theory at a mid SNR point."""
    rng = np.random.default_rng(9)
    ebn0 = 6.0
    ber_b, _, _ = simulate_ber("BPSK", ebn0, 2_000_000, rng=rng)
    ber_q, _, _ = simulate_ber("QPSK", ebn0, 2_000_000, rng=rng)
    assert abs(ber_b - ber_bpsk(ebn0)) < 0.2 * ber_bpsk(ebn0)
    assert abs(ber_q - ber_qpsk(ebn0)) < 0.2 * ber_qpsk(ebn0)
