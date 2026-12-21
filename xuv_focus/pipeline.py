"""Measure the raw camera images or repeat the fits from measurements.csv."""
import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

import numpy as np

from .beam import fit_focus, waist_um
from .io import load_run
from .plots import plot_beam_profile, plot_comparison, plot_fit, plot_overlay, plot_spots
from .signal import clean, corrected_signal, find_spot, report_signal

RUN_IDS = range(635, 676, 2)
# The apertures may have clipped the outer spots. I also excluded run 653
# in the report because I suspected a blemish on the phosphor.
PROFILE_RUNS = range(645, 668, 2)
BOX_WIDTHS = (60, 80, 100)
DEFAULT_WIDTH = 80


def measure_run(run_id, data_dir):
    run = load_run(data_dir, run_id)
    old_signal, box_pixels = report_signal(run.shots[0])  # the report used one shot per run
    image = clean(run.shots.mean(axis=0))
    spot = find_spot(image)
    result = {
        "run": run_id,
        "position_mm": round(run.position_mm, 4),
        "shots": len(run.shots),
        "spot_row": spot[0],
        "spot_col": spot[1],
        "report_signal": old_signal,
        "report_box_pixels": box_pixels,
    }
    for width in BOX_WIDTHS:
        result[f"signal_{width}px"] = round(corrected_signal(image, spot, width // 2), 1)
    return result, image - np.median(image)


def measure(data_dir, out):
    with ProcessPoolExecutor(4) as pool:
        rows, images = zip(*pool.map(partial(measure_run, data_dir=data_dir), RUN_IDS))
    with open(out / "measurements.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    z0 = fit(out)
    plot_overlay(out / "overlay.png", images)
    crops, offsets = [], []
    for row, image in zip(rows, images):
        if row["run"] in PROFILE_RUNS:
            y, x = row["spot_row"], row["spot_col"]
            crops.append(image[y - 30:y + 30, x - 30:x + 30])
            offsets.append((row["position_mm"] - z0) * 1e3)
    plot_spots(out / "spots.png", crops, offsets)


def fit(out):
    table = np.genfromtxt(out / "measurements.csv", delimiter=",", names=True)
    z, runs = table["position_mm"], table["run"].astype(int)
    profiles = np.isin(runs, PROFILE_RUNS)
    used = profiles & (runs != 653)
    selections = {
        "report selection": used,
        "including run 653": profiles,
        "including runs 669-675": used | (runs > 667),
    }

    report = fit_focus(z[used], table["report_signal"][used])
    box_only = fit_focus(z[used], table["report_box_pixels"][used])
    signals = table[f"signal_{DEFAULT_WIDTH}px"]
    variations = {
        (width, name): fit_focus(z[mask], table[f"signal_{width}px"][mask])
        for width in BOX_WIDTHS
        for name, mask in selections.items()
    }
    corrected = variations[DEFAULT_WIDTH, "report selection"]

    def summary(f):
        return {
            "zr_mm": round(f.zr, 3),
            "zr_fit_error_mm": round(f.zr_err, 3),
            "waist_um": round(f.waist, 2),
        }

    zrs = [f.zr for f in variations.values()]
    limits = (min(zrs), max(zrs))
    results = {
        "report_method": summary(report),
        "report_box_size_only": summary(box_only),
        "corrected": summary(corrected),
        "corrected_variations": {
            f"{width} px box, {name}": summary(result)
            for (width, name), result in variations.items()
        },
        "corrected_range": {
            "zr_mm": [round(zr, 2) for zr in limits],
            "waist_um": [round(waist_um(zr), 1) for zr in limits],
        },
    }
    output = json.dumps(results, indent=2)
    (out / "fit_results.json").write_text(output + "\n")
    plot_fit(out / "focus_fit.png", z, signals, used, corrected)
    plot_beam_profile(out / "beam_profile.png", corrected)
    plot_comparison(out / "method_comparison.png", z, used, table["report_signal"], report,
                    table["report_box_pixels"], signals, corrected)
    print(output)
    return corrected.z0


def main():
    parser = argparse.ArgumentParser(prog="xuv_focus", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["measure", "fit"])
    parser.add_argument("--data", type=Path, help="folder containing run_000635, run_000637, ...")
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.command == "fit":
        fit(args.out)
    elif args.data is None:
        parser.error("measure needs --data")
    else:
        measure(args.data, args.out)
