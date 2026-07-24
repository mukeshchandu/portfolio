# circuit-simulator

A compact SPICE-style analog circuit simulator built around Modified Nodal Analysis (MNA). Give it a text netlist and it solves the DC operating point, runs a transient simulation of capacitors and inductors with a stable implicit integrator, and sweeps frequency for a small-signal Bode-like response.

## Overview

I built this to work through circuit theory the way a real simulator does it: assemble the network equations directly from the component list and solve them with linear algebra. The core is the MNA formulation, where the unknowns are the node voltages plus the branch currents of every voltage source. Resistors, capacitors, inductors, and independent sources each contribute a small, well-defined stamp into a shared matrix, and a single linear solve returns the whole circuit state.

The project reproduces three textbook results and checks them against closed-form theory: a resistive divider at DC, an RC charging curve, and an underdamped series RLC ring. A frequency sweep of an RC low-pass is included as a bonus.

## Features

- Netlist parser for R, C, L, independent voltage sources (DC and sinusoidal), and independent current sources, with SI value suffixes like `1k`, `4.7u`, `159n`.
- DC operating point solver: conductance matrix plus extra rows and columns for voltage sources and inductor shorts.
- Transient analysis using Backward Euler companion models for capacitors and inductors, with a consistent zero-state initial condition for clean step responses.
- AC frequency sweep using complex admittances for a magnitude Bode plot.
- Example circuits with netlist files and a single driver that regenerates every plot and the results report.
- A test suite that asserts simulated values against theory (divider voltage, RC 63.2 percent point, RLC overshoot, AC -3 dB cutoff).

## Tech stack

- Python 3.9
- NumPy for matrix assembly and the linear solve
- SciPy is available for extension work
- Matplotlib (Agg backend) for headless waveform rendering

## How to run

From the project root:

```bash
python3 examples/run_all.py       # regenerate all plots and results/results.md
python3 -m pytest tests/ -v       # run the test suite
python3 tests/test_circuits.py    # same tests without pytest
```

The driver writes PNG waveforms and a numbers report into `results/`. A full run finishes in well under a second on a laptop.

## Results

All numbers below come straight out of `examples/run_all.py`. The full report with tables lives in [results/results.md](results/results.md).

### Resistive voltage divider (DC)

With Vin = 10 V, R1 = 1k, R2 = 2k, theory gives Vout = 10 * 2k / (1k + 2k) = 6.666667 V. The simulator returns 6.666667 V, an absolute error of 8.88e-16 V, which is floating-point round-off. The source current comes out to 3.3333 mA, exactly 10 V across 3 k.

### RC low-pass step response

![RC step response](results/rc_step.png)

R = 1k and C = 1uF give a time constant of 1.000 ms. At one time constant the simulated capacitor voltage is 3.1560 V, which is 63.12 percent of the 5 V final value. That lands right on the classic 63.2 percent figure. Across the whole run the Backward Euler curve stays within 0.0046 V of the analytic 5(1 - e^(-t/RC)) response.

### Series RLC step response

![RLC step response](results/rlc_step.png)

R = 20, L = 1mH, C = 1uF produce a natural frequency of 31623 rad/s and a damping ratio of 0.316, so the circuit is underdamped. The capacitor voltage rings and peaks at 1.3473 V, a 34.7 percent overshoot above the 1 V final value, with a damped ring frequency near 4.77 kHz.

### RC low-pass AC response (bonus)

![RC Bode magnitude](results/rc_bode.png)

For R = 1k and C = 159nF the theoretical cutoff is about 1001 Hz. The swept magnitude at that frequency is -3.108 dB, sitting on the expected -3 dB half-power point, and the response rolls off at roughly -20 dB per decade past the corner.

## Theory: Modified Nodal Analysis

Plain nodal analysis writes Kirchhoff's current law at every node and solves G v = i, where G is the conductance matrix and v is the vector of node voltages. That works for resistors and current sources, but an ideal voltage source has no finite conductance to stamp.

MNA fixes this by adding the current through each voltage source as an extra unknown. The system grows to

```
| G  B | | v |   | i |
| C  D | | j | = | e |
```

where G is the node conductance block, B and C place the source connections (C is the transpose of B for these elements), D is zero for ideal sources, v holds the node voltages, j holds the source currents, i holds the current-source injections, and e holds the source values. Each component contributes a local stamp:

- Resistor of conductance g between nodes a and b adds g to the (a,a) and (b,b) diagonal and subtracts g from the (a,b) and (b,a) off-diagonal entries.
- Voltage source adds a plus and minus one into B and C for its two nodes and puts its value into e.
- Current source adds its value into the i vector at its two nodes.

For transient analysis, reactive elements are replaced each timestep by a Backward Euler companion model: a conductance in parallel with a current source that carries the element's memory. A capacitor becomes a conductance C/h alongside a current source set by the previous capacitor voltage; an inductor becomes a conductance h/L alongside a current source set by the previous inductor current, where h is the timestep. Backward Euler is chosen because it is implicit and unconditionally stable, so the RLC ring does not blow up at a coarse step. For the AC sweep the reactive elements use their complex admittances, jwC for a capacitor and 1/(jwL) for an inductor, and the same matrix is solved once per frequency.

## Netlist format

One component per line. Node 0 is ground. Node names can be numbers or words. Lines starting with `*` or `#` are comments, and text after `;` on a line is ignored.

```
* Comment line
Rname  n+  n-  value
Cname  n+  n-  value
Lname  n+  n-  value
Vname  n+  n-  DC  value
Vname  n+  n-  SIN offset amplitude frequency [phase_deg]
Iname  n+  n-  DC  value
```

Values accept SI suffixes: `t g meg k m u n p f`. Example, an RC low-pass:

```
V1 in 0 DC 5
R1 in out 1k
C1 out 0 1u
```

## Project structure

```
circuit-simulator/
  src/
    netlist.py        netlist parser and circuit data model
    mna.py            MNA assembly, DC, transient, and AC solvers
  netlists/           example circuit files
    divider.net
    rc_lowpass.net
    series_rlc.net
    rc_ac.net
  examples/
    run_all.py        runs every example, saves plots and results.md
  tests/
    test_circuits.py  asserts simulated values against theory
  results/            output waveform PNGs and results.md
  requirements.txt
  LICENSE
  README.md
```

## Extensions

- Add a simple nonlinear diode model with Newton iteration to simulate a half-wave or full-wave rectifier.
- Support controlled sources (VCVS, VCCS, CCVS, CCCS) for op-amp and transistor small-signal models.
- Add trapezoidal integration as a higher-order alternative to Backward Euler and compare accuracy.
- Extend the AC sweep into full Bode plots with a phase axis, and add group delay.
- Add sparse matrix assembly with SciPy to scale to large netlists.
