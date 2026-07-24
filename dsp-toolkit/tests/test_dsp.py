"""Tests for the dsp toolkit.

Run with:  python3 -m pytest -q   (or)   python3 tests/test_dsp.py
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsp import (
    multi_tone,
    magnitude_spectrum,
    find_peaks_hz,
    design_fir_lowpass,
    design_iir_lowpass,
    attenuation_db,
)

FS = 1000.0


def test_fft_peak_detection_matches_tones():
    """FFT peak detection recovers the generated tone frequencies."""
    tones = [50.0, 120.0, 300.0]
    t, x = multi_tone(tones, [1.0, 0.6, 0.3], duration=1.0, fs=FS)
    freqs, mag = magnitude_spectrum(x, FS)
    detected = np.sort(find_peaks_hz(freqs, mag))

    assert detected.size == len(tones)
    for expected, got in zip(tones, detected):
        assert abs(expected - got) <= 1.0, "peak %.2f != %.2f" % (got, expected)


def test_lowpass_attenuates_high_tone():
    """A 100 Hz low-pass strongly attenuates a 250 Hz tone."""
    cutoff = 100.0
    stop_tone = 250.0

    fir_b = design_fir_lowpass(cutoff, FS, numtaps=101)
    iir_b, iir_a = design_iir_lowpass(cutoff, FS, order=4)

    fir_atten = attenuation_db(fir_b, 1.0, stop_tone, FS)
    iir_atten = attenuation_db(iir_b, iir_a, stop_tone, FS)

    assert fir_atten > 20.0, "FIR attenuation only %.1f dB" % fir_atten
    assert iir_atten > 20.0, "IIR attenuation only %.1f dB" % iir_atten


def test_lowpass_passes_low_tone():
    """The pass-band tone is preserved (attenuation near 0 dB)."""
    cutoff = 100.0
    pass_tone = 40.0
    iir_b, iir_a = design_iir_lowpass(cutoff, FS, order=4)
    atten = attenuation_db(iir_b, iir_a, pass_tone, FS)
    assert atten < 3.0, "pass-band attenuation too high: %.1f dB" % atten


if __name__ == "__main__":
    test_fft_peak_detection_matches_tones()
    test_lowpass_attenuates_high_tone()
    test_lowpass_passes_low_tone()
    print("All tests passed.")
