"""Measure JSON and CSV input and shared-query figures on Linux or macOS."""
import argparse
import hashlib
import json
import platform
import resource
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def sample(binary, args):
    start = time.monotonic()
    report = subprocess.check_output([binary, "draw", *args, "-o", "out.svg"])
    elapsed = time.monotonic() - start
    rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    digest = hashlib.sha256(report + Path("out.svg").read_bytes()).hexdigest()
    return digest, elapsed * 1000, rss / (1024**2 if sys.platform == "darwin" else 1024)


def cases(root, rows):
    with (root / "data.csv").open("w") as csv, (root / "data.json").open("w") as js:
        csv.write("g,v\n")
        js.write("[")
        for i in range(rows):
            g, v = chr(65 + i % 5), i % 101
            csv.write(f"{g},{v}\n")
            if i:
                js.write(",")
            js.write(json.dumps({"g": g, "v": v}))
        js.write("]")
    for name in ("data.json", "data.csv"):
        yield name, [name, "--geom", "bar", "--stat", "sum", "--x", "g", "--y", "v"]
    part = {"aes": {"x": "g", "y": "v"}, "layers": [{"geom": "bar", "stat": "sum"}]}
    for panels in (1, 4, 8):
        spec = {"data": "data.csv", "query": "SELECT g, v FROM data", "size": [1200, 900]}
        spec.update(part if panels == 1 else {"plots": [part] * panels})
        (root / "shared.json").write_text(json.dumps(spec))
        yield f"{panels} panel(s)", ["shared.json"]
    # Extra columns expose the cost of copying a query result for each panel.
    extra = ", ".join(f"v AS extra{i}" for i in range(16))
    spec["query"] = f"SELECT g, v, {extra} FROM data"
    (root / "wide.json").write_text(json.dumps(spec))
    yield "8 panels, wide", ["wide.json"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binaries", type=Path, nargs="+")
    parser.add_argument("--rows", type=int, default=100_000)
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()
    if args.rows < 5 or args.runs < 1:
        parser.error("Use at least five rows and one run.")
    cpu = platform.processor()
    if sys.platform == "darwin":
        model = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True)
        cpu = model.stdout.strip() or cpu
    print(cpu, platform.machine(), subprocess.check_output(["blood", "--version"], text=True).strip(),
          args.rows, "rows,", args.runs, "runs")
    with tempfile.TemporaryDirectory() as folder:
        for name, command in cases(Path(folder), args.rows):
            reference = None
            for binary in args.binaries:
                # A fresh parent gives each child its own peak RSS measurement.
                results = [json.loads(subprocess.check_output(
                    [sys.executable, Path(__file__).resolve(), "--sample", binary.resolve(), *command],
                    cwd=folder)) for _ in range(args.runs)]
                reference = reference or results[0][0]
                if any(r[0] != reference for r in results):
                    raise ValueError(f"{name} report or SVG differs for {binary}")
                print(binary, name, round(statistics.median(r[1] for r in results), 1), "ms",
                      round(max(r[2] for r in results), 1), "MiB peak RSS", flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--sample"]:
        print(json.dumps(sample(sys.argv[2], sys.argv[3:])))
    else:
        main()
