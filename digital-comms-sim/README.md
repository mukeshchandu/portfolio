# digital-comms-sim

A physical-layer digital communications simulator. It builds BPSK, QPSK and
16-QAM links end to end, pushes random bits through an additive white Gaussian
noise channel and measures how often bits get flipped. The simulated bit error
rates are compared against the textbook closed-form curves to confirm the model
behaves the way the theory predicts.

## Overview

This project is a compact, readable playground for the core ideas taught in a
digital communications course: mapping bits onto a constellation, corrupting
the symbols with Gaussian noise at a controlled signal-to-noise ratio,
detecting the nearest symbol and counting the errors. Running one command
sweeps Eb/N0 from 0 to 12 dB, plots the measured BER against theory and draws
the received constellations at low and high SNR.

## Features

- BPSK, QPSK and 16-QAM modulation and demodulation with Gray-coded mappings.
- Nearest-symbol (maximum likelihood) detection, including full
  minimum-distance search for 16-QAM.
- AWGN channel with a correct Eb/N0 to noise-variance conversion that accounts
  for bits per symbol and unit average symbol energy.
- Monte Carlo BER sweep over a configurable Eb/N0 range with millions of bits
  per point.
- Overlay of the closed-form theory curves built from `scipy.special.erfc`.
- Received constellation diagrams at a low and a high SNR for QPSK and 16-QAM.
- A test suite that checks noiseless round trips, energy normalization and the
  agreement between simulation and theory.

## Tech stack

- Python 3.9
- NumPy for vectorized bit and symbol processing
- SciPy for the complementary error function used in the theory curves
- Matplotlib (Agg backend) for the BER and constellation figures

## How to run

```bash
python3 -m pytest tests/        # run the test suite
python3 main.py                 # run the simulation and write results/
```

`main.py` writes all figures and a numeric summary into `results/`. The full
run finishes in a few seconds.

## Results

Monte Carlo run with 2,000,000 bits per Eb/N0 point.

### BER vs Eb/N0

![BER curves](results/ber_curves.png)

The simulated markers sit right on top of the theoretical lines. BPSK and QPSK
overlap almost exactly, which is the expected outcome for Gray-coded QPSK, and
16-QAM sits about 4 dB to the right because it carries four bits per symbol.

Simulated versus theoretical BER at three operating points:

| Scheme | Eb/N0 (dB) | Simulated BER | Theoretical BER |
|--------|-----------:|--------------:|----------------:|
| BPSK   | 4  | 1.245e-02 | 1.250e-02 |
| BPSK   | 8  | 1.905e-04 | 1.909e-04 |
| QPSK   | 4  | 1.262e-02 | 1.250e-02 |
| QPSK   | 8  | 1.840e-04 | 1.909e-04 |
| 16-QAM | 4  | 5.872e-02 | 5.862e-02 |
| 16-QAM | 8  | 9.054e-03 | 9.247e-03 |
| 16-QAM | 10 | 1.796e-03 | 1.754e-03 |

At 10 dB Eb/N0 the BPSK BER drops to about 6.5e-06, so errors become rare
enough that the Monte Carlo estimate starts to depend on how many bits are
sent. The mid-SNR points, where thousands of errors are counted, match theory
to within a couple of percent.

### Constellations

QPSK received symbols at low and high SNR:

![QPSK constellation](results/constellation_qpsk.png)

16-QAM received symbols at low and high SNR:

![16-QAM constellation](results/constellation_16qam.png)

The red crosses mark the ideal constellation points. As Eb/N0 rises the noise
clouds tighten around them, which is exactly why the error rate falls.

## Theory

Each scheme maps `k` bits onto one complex symbol: `k = 1` for BPSK, `2` for
QPSK and `4` for 16-QAM. Every constellation is scaled to unit average symbol
energy (Es = 1), so the energy per bit is `Eb = Es / k`. For a target Eb/N0 the
two-sided noise power spectral density is

```
N0 = 1 / (k * Eb/N0_linear)
```

and the complex AWGN gets variance `N0`, split as `N0/2` on the in-phase and
quadrature axes.

The reference curves come from the Gaussian tail function
`Q(x) = 0.5 * erfc(x / sqrt(2))`:

- BPSK and Gray-coded QPSK: `BER = Q(sqrt(2 * Eb/N0))`.
- 16-QAM (Gray-coded approximation):
  `BER = (3/4) * Q(sqrt(0.8 * Eb/N0))`.

Gray coding matters because neighbouring constellation points differ by a
single bit, so the most common symbol error only corrupts one bit and the bit
error rate stays close to the symbol error rate divided by `k`.

## Project structure

```
digital-comms-sim/
├── main.py                 # run the sweep, write figures and results.md
├── src/
│   ├── modulation.py       # bit-to-symbol mapping and ML detection
│   ├── channel.py          # AWGN and Eb/N0 to noise-variance conversion
│   ├── simulate.py         # Monte Carlo BER estimation
│   └── theory.py           # closed-form BER reference curves
├── tests/
│   └── test_ber.py         # round trip, energy and theory-match tests
├── results/                # output PNG figures and results.md
├── requirements.txt
├── LICENSE
└── README.md
```

## Extensions

- Add root-raised-cosine pulse shaping with a matched filter and draw an eye
  diagram.
- Add a frequency-flat Rayleigh fading channel and compare against the AWGN
  baseline.
- Add higher-order constellations such as 64-QAM and 256-QAM.
- Add forward error correction (for example a convolutional code with Viterbi
  decoding) and show the coding gain.
- Add carrier phase or timing offset and a simple synchronization loop.
