# Results

All numbers below are produced by `python3 run_all.py` and are reproducible on a fixed random seed.

## FFT spectral analysis

Generated tones (Hz): 50.0, 120.0, 300.0

Detected peaks (Hz): 50.00, 120.00, 300.00

![Spectrum](spectrum.png)

## Filter design and application

Low-pass cutoff: 100 Hz

Attenuation of the 250 Hz stop-band tone:

- FIR (window method, 101 taps): 97.1 dB
- IIR (Butterworth, order 4): 39.1 dB

![Filter](filter.png)

## Denoising demo (ECG-like signal)

- SNR before denoising: -4.07 dB
- SNR after denoising: 12.79 dB
- SNR improvement: 16.86 dB

![Denoise](denoise.png)

## Spectrogram (bonus)

Linear chirp swept from 20 Hz to 400 Hz.

![Spectrogram](spectrogram.png)
