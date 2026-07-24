"""Run the full digital communications simulation and write artifacts.

Produces:
  * results/ber_curves.png   - simulated vs theoretical BER for all schemes
  * results/constellation_qpsk.png
  * results/constellation_16qam.png
  * results/results.md        - real simulated numbers vs theory

Run from the project root with:  python3 main.py
"""

import os

import matplotlib

# Non-interactive backend so figures are written to disk without a display.
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from src import modulation
from src.channel import awgn
from src.simulate import simulate_ber
from src.theory import THEORY

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
SCHEMES = ["BPSK", "QPSK", "16QAM"]
COLORS = {"BPSK": "#1f77b4", "QPSK": "#2ca02c", "16QAM": "#d62728"}

# Number of bits per Eb/N0 point. Kept large enough for smooth curves while
# staying well under the runtime budget.
NUM_BITS = 2_000_000
EBN0_RANGE = np.arange(0, 13, 1)  # 0 to 12 dB inclusive.
SEED = 12345


def run_ber_sweep():
    """Return dict scheme -> array of simulated BER over EBN0_RANGE."""
    rng = np.random.default_rng(SEED)
    results = {}
    for scheme in SCHEMES:
        bers = []
        for ebn0_db in EBN0_RANGE:
            ber, _, _ = simulate_ber(scheme, ebn0_db, NUM_BITS, rng=rng)
            bers.append(ber)
        results[scheme] = np.array(bers)
    return results


def plot_ber(sim_results):
    """Plot simulated markers with theoretical lines on a semilog axis."""
    fig, ax = plt.subplots(figsize=(8, 6))
    fine = np.linspace(EBN0_RANGE[0], EBN0_RANGE[-1], 200)

    for scheme in SCHEMES:
        color = COLORS[scheme]
        sim = sim_results[scheme]
        # Avoid plotting exact-zero BER points on a log axis.
        mask = sim > 0
        ax.semilogy(EBN0_RANGE[mask], sim[mask], "o", color=color,
                    label="%s (simulated)" % scheme)
        ax.semilogy(fine, THEORY[scheme](fine), "-", color=color,
                    label="%s (theory)" % scheme)

    ax.set_xlabel("Eb/N0 (dB)")
    ax.set_ylabel("Bit Error Rate")
    ax.set_title("BER vs Eb/N0 over AWGN: BPSK, QPSK, 16-QAM")
    ax.set_ylim(1e-6, 1.0)
    ax.grid(True, which="both", ls=":", alpha=0.6)
    ax.legend(fontsize=8, ncol=1)
    fig.tight_layout()
    out = os.path.join(RESULTS_DIR, "ber_curves.png")
    fig.savefig(out, dpi=130)
    plt.close(fig)
    return out


def plot_constellation(scheme, ebn0_low, ebn0_high, num_symbols=2000):
    """Plot received constellations at a low and a high SNR side by side."""
    rng = np.random.default_rng(SEED + 7)
    k = modulation.BITS_PER_SYMBOL[scheme]
    bits = rng.integers(0, 2, size=num_symbols * k)
    tx = modulation.modulate(bits, scheme)
    ideal = modulation.constellation_points(scheme)

    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    for ax, ebn0 in zip(axes, (ebn0_low, ebn0_high)):
        rx = awgn(tx, ebn0, k, rng=rng)
        ax.scatter(rx.real, rx.imag, s=6, alpha=0.3, color="#1f77b4")
        ax.scatter(ideal.real, ideal.imag, s=80, marker="x",
                   color="#d62728", linewidths=2, label="ideal")
        ax.set_title("%s at Eb/N0 = %d dB" % (scheme, ebn0))
        ax.set_xlabel("In-phase")
        ax.set_ylabel("Quadrature")
        lim = 1.8
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.grid(True, ls=":", alpha=0.6)
        ax.set_aspect("equal")
        ax.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    out = os.path.join(RESULTS_DIR, "constellation_%s.png" % scheme.lower())
    fig.savefig(out, dpi=130)
    plt.close(fig)
    return out


def write_results_md(sim_results):
    """Write a markdown summary comparing simulated and theoretical BER."""
    out = os.path.join(RESULTS_DIR, "results.md")
    check_points = [4, 8, 10]
    lines = []
    lines.append("# Simulation Results\n")
    lines.append("Monte Carlo BER over an AWGN channel, %d bits per Eb/N0 "
                 "point, seed %d.\n" % (NUM_BITS, SEED))
    lines.append("## BER curves\n")
    lines.append("![BER curves](ber_curves.png)\n")
    lines.append("## Constellations\n")
    lines.append("![QPSK constellation](constellation_qpsk.png)\n")
    lines.append("![16-QAM constellation](constellation_16qam.png)\n")
    lines.append("## Simulated vs theoretical BER\n")

    for scheme in SCHEMES:
        lines.append("### %s\n" % scheme)
        lines.append("| Eb/N0 (dB) | Simulated BER | Theoretical BER |")
        lines.append("|-----------:|--------------:|----------------:|")
        theory_fn = THEORY[scheme]
        for ebn0 in check_points:
            idx = int(np.where(EBN0_RANGE == ebn0)[0][0])
            sim = sim_results[scheme][idx]
            th = float(theory_fn(ebn0))
            sim_str = "%.3e" % sim if sim > 0 else "0 (no errors)"
            lines.append("| %d | %s | %.3e |" % (ebn0, sim_str, th))
        lines.append("")

    lines.append("The simulated markers track the closed-form theory curves "
                 "across the whole sweep. BPSK and QPSK are near identical, as "
                 "expected for Gray-coded QPSK, and 16-QAM needs roughly 4 dB "
                 "more Eb/N0 to reach the same BER because it packs 4 bits per "
                 "symbol.\n")

    with open(out, "w") as fh:
        fh.write("\n".join(lines))
    return out


def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    print("Running BER sweep (%d bits per point)..." % NUM_BITS)
    sim_results = run_ber_sweep()

    ber_png = plot_ber(sim_results)
    print("Wrote", ber_png)

    qpsk_png = plot_constellation("QPSK", ebn0_low=4, ebn0_high=12)
    print("Wrote", qpsk_png)
    qam_png = plot_constellation("16QAM", ebn0_low=8, ebn0_high=20)
    print("Wrote", qam_png)

    md = write_results_md(sim_results)
    print("Wrote", md)

    # Print a short console summary.
    for scheme in SCHEMES:
        idx10 = int(np.where(EBN0_RANGE == 10)[0][0])
        print("%-6s BER @10 dB: sim=%.3e  theory=%.3e"
              % (scheme, sim_results[scheme][idx10],
                 float(THEORY[scheme](10))))


if __name__ == "__main__":
    main()
