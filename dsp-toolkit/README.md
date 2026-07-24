# DSP Toolkit

A compact digital signal processing toolkit for spectral analysis and filtering. It covers the everyday signals work an electrical engineer reaches for: taking an FFT and reading the tones back out of it, designing FIR and IIR filters and checking their frequency responses, and cleaning up a noisy recording with a notch and a low-pass filter.

## Overview

I built this to keep a clean, reusable set of DSP primitives in one place and to have driver scripts that turn them into publishable plots and numbers. The core lives in a small `dsp` package; each driver script produces one figure in `results/` and reports real measurements. Running `python3 run_all.py` regenerates every plot and rewrites `results/results.md` with the numbers below, so nothing in the results is hand-typed.

## Features

- Multi-tone signal generation and single-sided FFT magnitude spectrum with a correct, amplitude-calibrated frequency axis.
- Automatic peak detection that recovers the generated tone frequencies to within 1 Hz.
- A side-by-side view of rectangular vs Hann windowing so the effect on spectral leakage is visible.
- FIR (window method via `firwin`) and IIR (Butterworth via `scipy.signal.butter`) low-pass and band-pass design, with magnitude and phase responses.
- A denoising demo on an ECG-like waveform: white noise plus a 50 Hz powerline hum removed with an IIR notch and a low-pass, with the SNR improvement quoted in dB.
- A chirp spectrogram using `scipy.signal.spectrogram`.

## Tech stack

- Python 3.9
- NumPy for array math and the FFT
- SciPy for filter design, `freqz`, `filtfilt`, `find_peaks`, and `spectrogram`
- Matplotlib (Agg backend) for the figures

## How to run

From the repository root:

```bash
pip install -r requirements.txt      # numpy, scipy, matplotlib
python3 run_all.py                   # regenerate every figure and results.md
python3 -m pytest -q                 # run the tests
```

You can also run any single driver:

```bash
python3 scripts/run_spectral.py
python3 scripts/run_filters.py
python3 scripts/run_denoise.py
python3 scripts/run_spectrogram.py
```

The full run finishes in a couple of seconds and writes PNGs into `results/`.

## Results

All numbers are produced by `python3 run_all.py`.

### FFT spectral analysis

A test signal was built from three tones at 50, 120, and 300 Hz. The peak detector recovered them exactly:

- Generated tones (Hz): 50.0, 120.0, 300.0
- Detected peaks (Hz): 50.00, 120.00, 300.00

![Spectrum](results/spectrum.png)

### Filter design and application

A 100 Hz low-pass was designed two ways and measured at a 250 Hz stop-band tone:

- FIR (window method, 101 taps): 97.1 dB attenuation
- IIR (Butterworth, order 4): 39.1 dB attenuation

![Filter](results/filter.png)

### Denoising demo

An ECG-like waveform was corrupted with white noise and a 50 Hz hum, then cleaned with a notch followed by a low-pass:

- SNR before denoising: -4.07 dB
- SNR after denoising: 12.79 dB
- SNR improvement: 16.86 dB

![Denoise](results/denoise.png)

### Spectrogram

A linear chirp sweeping from 20 Hz to 400 Hz, shown as a time-frequency spectrogram:

![Spectrogram](results/spectrogram.png)

## Theory

A signal sampled at rate `fs` can be decomposed into frequency components with the discrete Fourier transform. The FFT computes it efficiently, and for a real signal only the positive half of the spectrum carries independent information, so the toolkit uses `rfft` and doubles the interior bins to keep amplitudes physically meaningful. Multiplying by a window such as Hann before the transform trades a wider main lobe for much lower side lobes, which reduces the spectral leakage that a hard rectangular cutoff creates when a tone does not land exactly on a bin.

Filtering reshapes a signal's spectrum. An FIR filter forms each output as a weighted sum of recent inputs; designed with the window method it has exactly linear phase, so every frequency is delayed by the same amount and the waveform shape is preserved. An IIR Butterworth filter feeds back past outputs, reaching a steep roll-off with far fewer coefficients at the cost of nonlinear phase. Applying the filter with zero-phase forward-backward filtering removes that phase distortion at the price of processing offline. A notch filter is a narrow band-stop that pulls out a single interfering frequency, which is exactly what powerline hum needs. Signal-to-noise ratio, reported here as `10 * log10(signal_power / noise_power)`, measures how much of that interference the filters removed.

## Project structure

```
dsp-toolkit/
  dsp/                 reusable toolkit package
    signals.py         multi-tone, noisy, ECG-like, and chirp generators
    spectral.py        FFT magnitude spectrum and peak detection
    filters.py         FIR/IIR/notch design, application, and responses
    metrics.py         SNR in dB
  scripts/             one driver per figure
    run_spectral.py
    run_filters.py
    run_denoise.py
    run_spectrogram.py
  tests/
    test_dsp.py        peak detection and low-pass attenuation checks
  results/             generated PNGs and results.md
  run_all.py           regenerates every figure and results.md
  requirements.txt
```

## Extensions

- Add adaptive filtering (LMS/RLS) to track a drifting interference frequency.
- Support higher-order and Chebyshev/elliptic IIR designs for sharper transitions.
- Estimate power spectral density with Welch's method for noisy real-world data.
- Add a short-time Fourier transform based denoiser for non-stationary signals.
- Wrap the toolkit in a small CLI so signals and filters can be configured without editing scripts.
