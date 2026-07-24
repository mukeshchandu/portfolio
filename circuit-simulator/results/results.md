# Simulation Results

Numbers below are produced directly by `examples/run_all.py`. Plots referenced here live in this same folder.

## (a) Resistive voltage divider (DC operating point)

Netlist: `netlists/divider.net`  (Vin = 10 V, R1 = 1k, R2 = 2k)

| Quantity | Value |
| --- | --- |
| Theoretical Vout = Vin R2/(R1+R2) | 6.666667 V |
| Simulated Vout | 6.666667 V |
| Absolute error | 8.88e-16 V |
| Source current through V1 | -3.3333 mA |

Observation: the MNA solve matches the closed-form divider value to within numerical round-off. The 3.333 mA source current equals 10 V / 3 k as expected.

## (b) RC low-pass step response

Netlist: `netlists/rc_lowpass.net`  (R = 1k, C = 1uF)

![RC step response](rc_step.png)

| Quantity | Value |
| --- | --- |
| Time constant tau = RC | 1.000 ms |
| Vc at t = tau | 3.1560 V |
| Percent of final value at t = tau | 63.12 % |
| Max abs error vs analytic curve | 0.0046 V |

Observation: at one time constant the capacitor voltage reaches 63.12 percent of the 5 V final value, matching the textbook 63.2 percent figure. The Backward Euler curve tracks the analytic 5(1 - e^{-t/RC}) response with a maximum deviation of 0.0046 V.

## (c) Series RLC step response (underdamped)

Netlist: `netlists/series_rlc.net`  (R = 20, L = 1mH, C = 1uF)

![RLC step response](rlc_step.png)

| Quantity | Value |
| --- | --- |
| Undamped natural freq w0 | 31623 rad/s |
| Damping ratio zeta | 0.316 |
| Damped ring frequency fd | 4.77 kHz |
| Peak capacitor voltage | 1.3473 V |
| Overshoot above 1 V final | 34.7 % |

Observation: with zeta = 0.32 the circuit is underdamped, so the capacitor voltage rings before settling at 1 V. The simulated overshoot of 34.7 percent is consistent with a lightly damped second-order step response.

## (bonus) RC low-pass AC frequency response

Netlist: `netlists/rc_ac.net`  (R = 1k, C = 159nF)

![RC Bode magnitude](rc_bode.png)

| Quantity | Value |
| --- | --- |
| Theoretical cutoff fc = 1/(2 pi R C) | 1001.0 Hz |
| Simulated gain at fc | -3.108 dB |

Observation: at the theoretical cutoff frequency the magnitude response is -3.11 dB, right at the expected -3 dB half-power point. The slope rolls off at about -20 dB/decade beyond the corner.
