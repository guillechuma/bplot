"""Run the actual --help examples without writing into the checkout."""

import shlex
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
binary = root / "target/bplot"
help_text = subprocess.check_output([binary, "--help"], text=True)
examples = help_text.split("Examples (from the repository root):\n", 1)[1].split("\n\n", 1)[0]
with tempfile.TemporaryDirectory() as folder:
    Path(folder, "examples").symlink_to(root / "examples", target_is_directory=True)
    for line in examples.splitlines():
        program, *args = shlex.split(line)
        assert program == "bplot"
        subprocess.run([binary, *args], cwd=folder, check=True, stdout=subprocess.PIPE)
        if "-o" in args:
            output = Path(folder, args[args.index("-o") + 1])
            assert output.stat().st_size > 0
            # Others can read it, unless the user's umask says no.
            output.with_suffix(".txt").touch()
            assert output.stat().st_mode == output.with_suffix(".txt").stat().st_mode
