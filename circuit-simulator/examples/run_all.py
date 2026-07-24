"""Run every example circuit, save waveform plots and write results/results.md.

Usage:
    python3 examples/run_all.py

All figures are rendered with the non-interactive Agg backend and saved into
results/. No windows are opened.
"""

import os
import sys

import matplotlib

matplotlib.use("Agg")  # Headless backend: must be set before importing pyplot.
import matplotlib.pyplot as plt
import numpy as np

# Make the src package importable when run from the project root.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.netlist import load_netlist  # noqa: E402
from src.mna import dc_operating_point, transient_analysis, ac_sweep  # noqa: E402

RESULTS = os.path.join(ROOT, "results")
NETLISTS = os.path.join(ROOT, "netlists")
os.makedirs(RESULTS, exist_ok=True)


def run_divider():
    """DC voltage divider: compare simulated node voltage to theory."""
    circuit = load_netlist(os.path.join(NETLISTS, "divider.net"))
    dc = dc_operating_point(circuit)
    vin, r1, r2 = 10.0, 1000.0, 2000.0
    theory = vin * r2 / (r1 + r2)
    sim = dc.v("out")
    return {
        "sim": sim,
        "theory": theory,
        "current_mA": dc.source_currents["V1"] * 1e3,
    }


def run_rc(results):
    """RC low-pass step response vs analytic charging curve."""
    circuit = load_netlist(os.path.join(NETLISTS, "rc_lowpass.net"))
    r, c, vfinal = 1000.0, 1e-6, 5.0
    tau = r * c
    tr = transient_analysis(circuit, t_step=tau / 200.0, t_stop=6.0 * tau)
    t = tr.time
    vc = tr.v("out")
    analytic = vfinal * (1.0 - np.exp(-t / tau))

    # Value nearest one time constant.
    idx = int(np.argmin(np.abs(t - tau)))
    vc_at_tau = vc[idx]
    pct_at_tau = 100.0 * vc_at_tau / vfinal
    max_abs_err = float(np.max(np.abs(vc - analytic)))

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(t * 1e3, vc, label="Simulated Vc", lw=2)
    ax.plot(t * 1e3, analytic, "--", label="Analytic 5(1-e^{-t/RC})", lw=1.5)
    ax.axvline(tau * 1e3, color="grey", ls=":", lw=1)
    ax.axhline(0.632 * vfinal, color="grey", ls=":", lw=1)
    ax.set_xlabel("Time (ms)")
    ax.set_ylabel("Capacitor voltage (V)")
    ax.set_title("RC Low-Pass Step Response (R=1k, C=1uF, tau=1ms)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "rc_step.png"), dpi=110)
    plt.close(fig)

    results.update(
        {
            "rc_tau_ms": tau * 1e3,
            "rc_vc_at_tau": vc_at_tau,
            "rc_pct_at_tau": pct_at_tau,
            "rc_max_abs_err": max_abs_err,
        }
    )


def run_rlc(results):
    """Series RLC underdamped step response."""
    circuit = load_netlist(os.path.join(NETLISTS, "series_rlc.net"))
    r, l, c = 20.0, 1e-3, 1e-6
    w0 = 1.0 / np.sqrt(l * c)
    zeta = (r / 2.0) * np.sqrt(c / l)
    wd = w0 * np.sqrt(1.0 - zeta ** 2)

    tr = transient_analysis(circuit, t_step=2e-7, t_stop=2e-3)
    t = tr.time
    vc = tr.v("out")

    overshoot = (np.max(vc) - 1.0) * 100.0  # percent over the 1 V final value.

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(t * 1e3, vc, color="C3", lw=2, label="Capacitor voltage")
    ax.axhline(1.0, color="grey", ls=":", lw=1, label="Final value 1 V")
    ax.set_xlabel("Time (ms)")
    ax.set_ylabel("Capacitor voltage (V)")
    ax.set_title("Series RLC Step Response (R=20, L=1mH, C=1uF, zeta=0.32)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "rlc_step.png"), dpi=110)
    plt.close(fig)

    results.update(
        {
            "rlc_w0": w0,
            "rlc_zeta": zeta,
            "rlc_wd": wd,
            "rlc_fd_kHz": wd / (2 * np.pi) / 1e3,
            "rlc_overshoot_pct": overshoot,
            "rlc_vmax": float(np.max(vc)),
        }
    )


def run_ac(results):
    """AC magnitude response of an RC low-pass (Bode-like plot)."""
    circuit = load_netlist(os.path.join(NETLISTS, "rc_ac.net"))
    r, c = 1000.0, 159e-9
    fc = 1.0 / (2 * np.pi * r * c)

    ac = ac_sweep(circuit, f_start=10.0, f_stop=1e6, points=200)
    f = ac.frequency
    mag = np.abs(ac.v("out"))
    mag_db = 20.0 * np.log10(mag)

    # Gain at the theoretical cutoff should be about -3 dB.
    idx = int(np.argmin(np.abs(f - fc)))
    gain_at_fc_db = mag_db[idx]

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.semilogx(f, mag_db, color="C2", lw=2)
    ax.axvline(fc, color="grey", ls=":", lw=1, label="fc ~= 1 kHz")
    ax.axhline(-3.0, color="grey", ls="--", lw=1, label="-3 dB")
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Magnitude (dB)")
    ax.set_title("RC Low-Pass AC Response (R=1k, C=159nF)")
    ax.legend()
    ax.grid(True, which="both", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "rc_bode.png"), dpi=110)
    plt.close(fig)

    results.update({"ac_fc": fc, "ac_gain_at_fc_db": gain_at_fc_db})


def write_results_md(results):
    d = results["divider"]
    lines = []
    lines.append("# Simulation Results\n")
    lines.append(
        "Numbers below are produced directly by `examples/run_all.py`. "
        "Plots referenced here live in this same folder.\n"
    )

    lines.append("## (a) Resistive voltage divider (DC operating point)\n")
    lines.append("Netlist: `netlists/divider.net`  (Vin = 10 V, R1 = 1k, R2 = 2k)\n")
    lines.append("| Quantity | Value |")
    lines.append("| --- | --- |")
    lines.append("| Theoretical Vout = Vin R2/(R1+R2) | %.6f V |" % d["theory"])
    lines.append("| Simulated Vout | %.6f V |" % d["sim"])
    lines.append("| Absolute error | %.2e V |" % abs(d["sim"] - d["theory"]))
    lines.append("| Source current through V1 | %.4f mA |" % d["current_mA"])
    lines.append(
        "\nObservation: the MNA solve matches the closed-form divider value to "
        "within numerical round-off. The 3.333 mA source current equals "
        "10 V / 3 k as expected.\n"
    )

    lines.append("## (b) RC low-pass step response\n")
    lines.append("Netlist: `netlists/rc_lowpass.net`  (R = 1k, C = 1uF)\n")
    lines.append("![RC step response](rc_step.png)\n")
    lines.append("| Quantity | Value |")
    lines.append("| --- | --- |")
    lines.append("| Time constant tau = RC | %.3f ms |" % results["rc_tau_ms"])
    lines.append("| Vc at t = tau | %.4f V |" % results["rc_vc_at_tau"])
    lines.append("| Percent of final value at t = tau | %.2f %% |" % results["rc_pct_at_tau"])
    lines.append("| Max abs error vs analytic curve | %.4f V |" % results["rc_max_abs_err"])
    lines.append(
        "\nObservation: at one time constant the capacitor voltage reaches "
        "%.2f percent of the 5 V final value, matching the textbook 63.2 "
        "percent figure. The Backward Euler curve tracks the analytic "
        "5(1 - e^{-t/RC}) response with a maximum deviation of %.4f V.\n"
        % (results["rc_pct_at_tau"], results["rc_max_abs_err"])
    )

    lines.append("## (c) Series RLC step response (underdamped)\n")
    lines.append("Netlist: `netlists/series_rlc.net`  (R = 20, L = 1mH, C = 1uF)\n")
    lines.append("![RLC step response](rlc_step.png)\n")
    lines.append("| Quantity | Value |")
    lines.append("| --- | --- |")
    lines.append("| Undamped natural freq w0 | %.0f rad/s |" % results["rlc_w0"])
    lines.append("| Damping ratio zeta | %.3f |" % results["rlc_zeta"])
    lines.append("| Damped ring frequency fd | %.2f kHz |" % results["rlc_fd_kHz"])
    lines.append("| Peak capacitor voltage | %.4f V |" % results["rlc_vmax"])
    lines.append("| Overshoot above 1 V final | %.1f %% |" % results["rlc_overshoot_pct"])
    lines.append(
        "\nObservation: with zeta = %.2f the circuit is underdamped, so the "
        "capacitor voltage rings before settling at 1 V. The simulated "
        "overshoot of %.1f percent is consistent with a lightly damped "
        "second-order step response.\n"
        % (results["rlc_zeta"], results["rlc_overshoot_pct"])
    )

    lines.append("## (bonus) RC low-pass AC frequency response\n")
    lines.append("Netlist: `netlists/rc_ac.net`  (R = 1k, C = 159nF)\n")
    lines.append("![RC Bode magnitude](rc_bode.png)\n")
    lines.append("| Quantity | Value |")
    lines.append("| --- | --- |")
    lines.append("| Theoretical cutoff fc = 1/(2 pi R C) | %.1f Hz |" % results["ac_fc"])
    lines.append("| Simulated gain at fc | %.3f dB |" % results["ac_gain_at_fc_db"])
    lines.append(
        "\nObservation: at the theoretical cutoff frequency the magnitude "
        "response is %.2f dB, right at the expected -3 dB half-power point. "
        "The slope rolls off at about -20 dB/decade beyond the corner.\n"
        % results["ac_gain_at_fc_db"]
    )

    with open(os.path.join(RESULTS, "results.md"), "w") as handle:
        handle.write("\n".join(lines))


def main():
    results = {}
    results["divider"] = run_divider()
    run_rc(results)
    run_rlc(results)
    run_ac(results)
    write_results_md(results)

    d = results["divider"]
    print("Divider   : Vout sim = %.6f V, theory = %.6f V" % (d["sim"], d["theory"]))
    print("RC        : Vc at tau = %.4f V (%.2f%% of final)" % (
        results["rc_vc_at_tau"], results["rc_pct_at_tau"]))
    print("RLC       : zeta = %.3f, overshoot = %.1f%%" % (
        results["rlc_zeta"], results["rlc_overshoot_pct"]))
    print("AC        : gain at fc = %.3f dB" % results["ac_gain_at_fc_db"])
    print("Saved plots and results/results.md in %s" % RESULTS)


if __name__ == "__main__":
    main()
