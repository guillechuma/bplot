"""Compare the time and memory of two bplot programs, and fail when the new one is clearly worse.

    python3 tools/bench.py OLD NEW

Both have to be built with the same flags. They take turns, old new new old, so that a busy machine slows both. Time is
processor time, which other programs change less than the clock does. Each run has to draw or use every row, because
work that is skipped is fast too.
"""
import argparse
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile

# A smaller change than this isn't told apart from noise.
MOST_TIME = 1.2
MOST_MEMORY = 1.1

ROWS = 200_000
LARGE_ROWS = 800_000


def write_data(folder):
    with (folder / "wide.csv").open("w") as out:
        out.write("x,y," + ",".join(f"c{i}" for i in range(2, 40)) + "\n")
        for i in range(ROWS // 4):
            out.write(f"{i % 5500},{i % 9991}," + ",".join([str(i % 100)] * 38) + "\n")
    with (folder / "long.csv").open("w") as out:
        out.write("x,y,name\n")
        for i in range(ROWS):
            out.write(f"{i * 7919 % 10007 / 10},{i * 104729 % 9973 / 7:.3f},group {i % 7}\n")
    # Large enough to be read in pieces.
    with (folder / "large.csv").open("w") as out:
        out.write("x,y,name\n")
        for i in range(LARGE_ROWS):
            out.write(f"{i * 7919 % 10007 / 10},{i * 104729 % 9973 / 7:.3f},group {i % 7}\n")


def cases(folder):
    """What each case is called, its command, and how many rows it has to use."""
    wide, long, picture = str(folder / "wide.csv"), str(folder / "long.csv"), str(folder / "out.png")
    penguins = str(Path(__file__).resolve().parents[1] / "examples/penguins.csv")
    return [
        ("small scatter", ["draw", penguins, "--x", "flipper_length_mm", "--y", "body_mass_g", "--color", "species", "-o", picture], 342),
        ("tiles", ["draw", long, "--x", "x", "--y", "y", "--geom", "tile", "-o", picture], ROWS),
        ("boxes", ["draw", long, "--x", "name", "--y", "y", "--geom", "box", "-o", picture], ROWS),
        ("query", ["draw", long, "--query", "SELECT name, y FROM data WHERE x >= 0", "--x", "name", "--y", "y", "--geom", "bar", "--stat", "mean", "-o", picture], ROWS),
        ("large histogram", ["draw", str(folder / "large.csv"), "--x", "x", "--geom", "histogram", "-o", picture], LARGE_ROWS),
        ("suggest", ["suggest", wide, "--x", "x", "--y", "y"], ROWS // 4),
    ]


def run(binary, command, rows):
    """Processor seconds and peak MiB of one run."""
    with tempfile.TemporaryFile() as out:
        child = subprocess.Popen([binary, *command, "--json"], stdout=out)
        _, status, usage = os.wait4(child.pid, 0)
        child.returncode = os.waitstatus_to_exitcode(status)
        out.seek(0)
        report = json.load(out)
    used = report["complete"] if command[0] == "suggest" else report["rows"]["drawn"]
    if child.returncode or used != rows:
        sys.exit(f"{binary} {' '.join(command)} used {used} rows instead of {rows}, with exit code {child.returncode}")
    return usage.ru_utime + usage.ru_stime, usage.ru_maxrss / (1024**2 if sys.platform == "darwin" else 1024)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("old", type=Path)
    parser.add_argument("new", type=Path)
    parser.add_argument("--rounds", type=int, default=5, help="each round runs both programs twice")
    args = parser.parse_args()
    if args.rounds < 3:
        parser.error("fewer than 3 rounds say too little about noise")
    worse = []
    with tempfile.TemporaryDirectory(prefix="bplot-bench-") as folder:
        write_data(Path(folder))
        for name, command, rows in cases(Path(folder)):
            old, new = [], []
            for _ in range(args.rounds):
                for binary, runs in [(args.old, old), (args.new, new), (args.new, new), (args.old, old)]:
                    runs.append(run(binary.resolve(), command, rows))
            (old_time, old_memory), (new_time, new_memory) = ([statistics.median(v) for v in zip(*runs)] for runs in (old, new))
            time, memory = new_time / old_time, new_memory / old_memory
            # One slow spell can move a median. A real slowdown also shows in the fastest run.
            slower = time > MOST_TIME and min(new)[0] > min(old)[0] * MOST_TIME
            if slower or memory > MOST_MEMORY:
                worse.append(name)
            print(f"{'WORSE' if name in worse else 'ok':5} {name:15} {old_time * 1000:6.0f} -> {new_time * 1000:6.0f} ms ({time:.2f}x), "
                  f"new runs {min(new)[0] * 1000:.0f} to {max(new)[0] * 1000:.0f} ms, {old_memory:5.0f} -> {new_memory:5.0f} MiB ({memory:.2f}x)", flush=True)
    if worse:
        sys.exit(f"slower or bigger than before: {', '.join(worse)}")


if __name__ == "__main__":
    main()
