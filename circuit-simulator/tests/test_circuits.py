"""Tests for the MNA engine.

Run with:  python3 -m pytest tests/ -v
       or:  python3 tests/test_circuits.py
"""

import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.netlist import parse_netlist  # noqa: E402
from src.mna import dc_operating_point, transient_analysis, ac_sweep  # noqa: E402


def test_divider_dc_matches_theory():
    """Resistive divider DC output equals Vin * R2/(R1+R2)."""
    netlist = """
    V1 in 0 DC 10
    R1 in out 1k
    R2 out 0 2k
    """
    circuit = parse_netlist(netlist)
    dc = dc_operating_point(circuit)
    theory = 10.0 * 2000.0 / (1000.0 + 2000.0)
    assert abs(dc.v("out") - theory) < 1e-9
    # Source current is 10 V across 3 k.
    assert abs(dc.source_currents["V1"] - (-10.0 / 3000.0)) < 1e-9 or \
        abs(abs(dc.source_currents["V1"]) - (10.0 / 3000.0)) < 1e-9


def test_series_resistor_current():
    """Two equal resistors in series split the supply voltage in half."""
    circuit = parse_netlist("V1 a 0 DC 6\nR1 a b 100\nR2 b 0 100\n")
    dc = dc_operating_point(circuit)
    assert abs(dc.v("b") - 3.0) < 1e-9


def test_rc_reaches_63_percent_at_tau():
    """RC step response is about 63.2% of final at one time constant."""
    circuit = parse_netlist("V1 in 0 DC 5\nR1 in out 1k\nC1 out 0 1u\n")
    tau = 1000.0 * 1e-6
    tr = transient_analysis(circuit, t_step=tau / 500.0, t_stop=5.0 * tau)
    idx = int(np.argmin(np.abs(tr.time - tau)))
    pct = tr.v("out")[idx] / 5.0
    assert 0.60 < pct < 0.645, "Vc at tau was %.4f of final" % pct


def test_rc_matches_analytic_curve():
    """Full RC charging curve tracks 5(1-e^{-t/RC}) closely."""
    circuit = parse_netlist("V1 in 0 DC 5\nR1 in out 1k\nC1 out 0 1u\n")
    tau = 1e-3
    tr = transient_analysis(circuit, t_step=tau / 400.0, t_stop=6.0 * tau)
    analytic = 5.0 * (1.0 - np.exp(-tr.time / tau))
    assert np.max(np.abs(tr.v("out") - analytic)) < 0.05


def test_rlc_is_underdamped():
    """A low-R series RLC step response overshoots its final value (rings)."""
    circuit = parse_netlist(
        "V1 in 0 DC 1\nR1 in a 20\nL1 a out 1m\nC1 out 0 1u\n"
    )
    tr = transient_analysis(circuit, t_step=2e-7, t_stop=2e-3)
    assert np.max(tr.v("out")) > 1.1  # clear overshoot above the 1 V final


def test_ac_cutoff_is_minus_3db():
    """RC low-pass shows about -3 dB at its theoretical cutoff frequency."""
    circuit = parse_netlist("V1 in 0 SIN 0 1 1000\nR1 in out 1k\nC1 out 0 159n\n")
    fc = 1.0 / (2 * math.pi * 1000.0 * 159e-9)
    ac = ac_sweep(circuit, f_start=10.0, f_stop=1e6, points=400)
    idx = int(np.argmin(np.abs(ac.frequency - fc)))
    gain_db = 20.0 * math.log10(abs(ac.v("out")[idx]))
    assert abs(gain_db + 3.0) < 0.5


if __name__ == "__main__":
    tests = [
        test_divider_dc_matches_theory,
        test_series_resistor_current,
        test_rc_reaches_63_percent_at_tau,
        test_rc_matches_analytic_curve,
        test_rlc_is_underdamped,
        test_ac_cutoff_is_minus_3db,
    ]
    failures = 0
    for t in tests:
        try:
            t()
            print("PASS", t.__name__)
        except AssertionError as exc:
            failures += 1
            print("FAIL", t.__name__, "-", exc)
    print("\n%d/%d tests passed" % (len(tests) - failures, len(tests)))
    sys.exit(1 if failures else 0)
