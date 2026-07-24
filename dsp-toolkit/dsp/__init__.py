"""dsp: a small digital signal processing toolkit.

Reusable building blocks for spectral analysis, filter design, and denoising.
"""

from .signals import (
    multi_tone,
    noisy_signal,
    ecg_like,
    chirp_signal,
)
from .spectral import magnitude_spectrum, find_peaks_hz
from .filters import (
    design_fir_lowpass,
    design_fir_bandpass,
    design_iir_lowpass,
    design_iir_bandpass,
    design_notch,
    apply_filter,
    frequency_response,
    attenuation_db,
)
from .metrics import snr_db

__all__ = [
    "multi_tone",
    "noisy_signal",
    "ecg_like",
    "chirp_signal",
    "magnitude_spectrum",
    "find_peaks_hz",
    "design_fir_lowpass",
    "design_fir_bandpass",
    "design_iir_lowpass",
    "design_iir_bandpass",
    "design_notch",
    "apply_filter",
    "frequency_response",
    "attenuation_db",
    "snr_db",
]
