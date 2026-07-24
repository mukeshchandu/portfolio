"""Run every driver script and write results/results.md with real numbers."""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "scripts"))

import run_spectral
import run_filters
import run_denoise
import run_spectrogram

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")


def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)

    spec = run_spectral.run()
    filt = run_filters.run()
    den = run_denoise.run()
    spg = run_spectrogram.run()

    lines = []
    lines.append("# Results")
    lines.append("")
    lines.append(
        "All numbers below are produced by `python3 run_all.py` and are "
        "reproducible on a fixed random seed."
    )
    lines.append("")

    lines.append("## FFT spectral analysis")
    lines.append("")
    lines.append("Generated tones (Hz): %s" % ", ".join(str(f) for f in spec["tones"]))
    lines.append("")
    lines.append(
        "Detected peaks (Hz): %s"
        % ", ".join("%.2f" % f for f in spec["detected"])
    )
    lines.append("")
    lines.append("![Spectrum](%s)" % os.path.basename(spec["spectrum_png"]))
    lines.append("")

    lines.append("## Filter design and application")
    lines.append("")
    lines.append("Low-pass cutoff: %.0f Hz" % filt["cutoff"])
    lines.append("")
    lines.append(
        "Attenuation of the %.0f Hz stop-band tone:" % filt["stop_tone"]
    )
    lines.append("")
    lines.append("- FIR (window method, 101 taps): %.1f dB" % filt["fir_atten_db"])
    lines.append("- IIR (Butterworth, order 4): %.1f dB" % filt["iir_atten_db"])
    lines.append("")
    lines.append("![Filter](%s)" % os.path.basename(filt["filter_png"]))
    lines.append("")

    lines.append("## Denoising demo (ECG-like signal)")
    lines.append("")
    lines.append("- SNR before denoising: %.2f dB" % den["snr_before_db"])
    lines.append("- SNR after denoising: %.2f dB" % den["snr_after_db"])
    lines.append("- SNR improvement: %.2f dB" % den["snr_improvement_db"])
    lines.append("")
    lines.append("![Denoise](%s)" % os.path.basename(den["denoise_png"]))
    lines.append("")

    lines.append("## Spectrogram (bonus)")
    lines.append("")
    lines.append("Linear chirp swept from %.0f Hz to %.0f Hz." % (spg["f0"], spg["f1"]))
    lines.append("")
    lines.append("![Spectrogram](%s)" % os.path.basename(spg["spectrogram_png"]))
    lines.append("")

    out_path = os.path.join(RESULTS_DIR, "results.md")
    with open(out_path, "w") as fh:
        fh.write("\n".join(lines))

    print("Wrote", out_path)
    print("Peaks:", spec["detected"])
    print("SNR improvement: %.2f dB" % den["snr_improvement_db"])
    return {"spec": spec, "filt": filt, "den": den, "spg": spg}


if __name__ == "__main__":
    main()
