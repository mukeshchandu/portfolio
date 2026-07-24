# Simulation Results

Monte Carlo BER over an AWGN channel, 2000000 bits per Eb/N0 point, seed 12345.

## BER curves

![BER curves](ber_curves.png)

## Constellations

![QPSK constellation](constellation_qpsk.png)

![16-QAM constellation](constellation_16qam.png)

## Simulated vs theoretical BER

### BPSK

| Eb/N0 (dB) | Simulated BER | Theoretical BER |
|-----------:|--------------:|----------------:|
| 4 | 1.245e-02 | 1.250e-02 |
| 8 | 1.905e-04 | 1.909e-04 |
| 10 | 6.500e-06 | 3.872e-06 |

### QPSK

| Eb/N0 (dB) | Simulated BER | Theoretical BER |
|-----------:|--------------:|----------------:|
| 4 | 1.262e-02 | 1.250e-02 |
| 8 | 1.840e-04 | 1.909e-04 |
| 10 | 2.000e-06 | 3.872e-06 |

### 16QAM

| Eb/N0 (dB) | Simulated BER | Theoretical BER |
|-----------:|--------------:|----------------:|
| 4 | 5.872e-02 | 5.862e-02 |
| 8 | 9.054e-03 | 9.247e-03 |
| 10 | 1.796e-03 | 1.754e-03 |

The simulated markers track the closed-form theory curves across the whole sweep. BPSK and QPSK are near identical, as expected for Gray-coded QPSK, and 16-QAM needs roughly 4 dB more Eb/N0 to reach the same BER because it packs 4 bits per symbol.
