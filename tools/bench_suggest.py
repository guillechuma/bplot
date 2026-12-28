"""Measure elapsed time and peak resident memory for a wide, deterministic suggestion input.
Run on macOS or Linux with one or more bplot binaries. Each sample has its own process.
"""
import argparse
import csv
import json
from pathlib import Path
import resource
import statistics
import subprocess
import sys
import tempfile
import time


def sample(binary, data):
    start = time.monotonic()
    report = json.loads(subprocess.check_output(
        [binary, "suggest", data, "--x", "x", "--y", "y", "--json"]
    ))
    elapsed = time.monotonic() - start
    usage = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    mib = usage / (1024**2 if sys.platform == "darwin" else 1024)
    return report["recommended"]["id"], report["complete"], elapsed, mib


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binaries", nargs="+")
    parser.add_argument("--rows", type=int, default=100_000)
    parser.add_argument("--columns", type=int, default=40)
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--sample", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.sample:
        print(json.dumps(sample(args.binaries[0], args.sample)))
        sys.exit()
    if args.rows < 1 or args.columns < 2 or args.runs < 1:
        parser.error("Use positive row and run counts and at least two columns.")
    with tempfile.TemporaryDirectory() as folder:
        data = Path(folder) / "wide.csv"
        with data.open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["x", "y", *(f"c{i}" for i in range(2, args.columns))])
            for i in range(args.rows):
                writer.writerow([i % 5500, i % 9991] + [i % 100] * (args.columns - 2))
        for binary in args.binaries:
            results = [json.loads(subprocess.check_output(
                [sys.executable, __file__, binary, "--sample", data]
            )) for _ in range(args.runs)]
            assert all(row[1] == args.rows for row in results)
            print(binary, results[0][0], args.rows, "rows",
                  round(statistics.median(r[2] for r in results)*1000), "ms,",
                  round(statistics.median(r[3] for r in results), 1), "MiB peak RSS")
