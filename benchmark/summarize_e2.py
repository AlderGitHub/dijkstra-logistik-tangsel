#!/usr/bin/env python3
"""Buat statistik mean/median/SD/95% CI dari E2 tanpa dependensi eksternal."""
import csv
import math
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "e2_random_instances.csv"
OUTPUT = ROOT / "e2_statistics.csv"
METRICS = ("nn_gap_pct", "nn_saving_pct")


def summarize(label, rows):
    result = []
    for metric in METRICS:
        values = [float(row[metric]) for row in rows]
        n = len(values)
        mean = statistics.mean(values)
        sd = statistics.stdev(values) if n > 1 else 0.0
        # Approximate two-sided 95% CI using normal critical value 1.96.
        half_width = 1.96 * sd / math.sqrt(n) if n > 1 else 0.0
        result.append([
            label, metric, n, mean, statistics.median(values), sd,
            mean - half_width, mean + half_width,
        ])
    return result


def main():
    with SOURCE.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 990:
        raise ValueError(f"E2 harus memuat 990 instance; ditemukan {len(rows)}")
    groups = defaultdict(list)
    for row in rows:
        groups[int(row["n_destinations"])].append(row)
    output = summarize("ALL", rows)
    for n in sorted(groups):
        output.extend(summarize(str(n), groups[n]))
    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "group", "metric", "n", "mean_pct", "median_pct", "sd_pct",
            "ci95_low_pct", "ci95_high_pct",
        ])
        writer.writerows(output)
    print(f"E2: {len(rows)} instances; statistik ditulis ke {OUTPUT}")


if __name__ == "__main__":
    main()