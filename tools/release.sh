#!/bin/bash
# Builds the bplot that people download, tries it, and packs it with its licenses:
#   tools/release.sh        writes target/release/bplot-linux-x86_64.tar.gz, or the name of this system
# .github/workflows/release.yml runs it for every system. On Linux, the program needs the glibc of the system it is
# built on, or an older one, so the workflow builds in Debian 12.
set -euo pipefail
cd "$(dirname "$0")/.."
case "$(uname -s)-$(uname -m)" in
    Linux-x86_64) name=bplot-linux-x86_64 ;;
    Linux-aarch64) name=bplot-linux-arm64 ;;
    Darwin-arm64) name=bplot-macos-arm64 ;;
    *) echo "there is no release for $(uname -s) $(uname -m)" >&2; exit 1 ;;
esac
# Packed relocations need glibc 2.36. Without them, 2.34 is enough, as in Ubuntu 22.04 and RHEL 9.
export BLOOD_NO_RELR=1
# Without this, the program stops on processors from before about 2013, or 2018 for ARM.
export BLOOD_CPU=generic

mkdir -p target
blood build --release --lto thin bplot_cli.main -o target/bplot
python3 tools/test_help.py

if [ "$(uname -s)" = Linux ]; then
    newest="$(objdump -T target/bplot | grep -oE 'GLIBC_[A-Z0-9_.]+' | sort -Vu | grep -vE '^GLIBC_2\.([0-9]|[12][0-9]|3[0-4])(\.|$)' || true)"
    if [ -n "$newest" ]; then echo "warning: this build needs more than glibc 2.34: ${newest//$'\n'/ }" >&2; fi
fi

# The program holds parts of Blood's library, and the font.
toolchain="$(dirname "$(python3 -c 'import os, shutil; print(os.path.realpath(shutil.which("blood")))')")"
out="target/release/$name"
rm -rf "$out"
mkdir -p "$out/licenses"
cp target/bplot LICENSE "$out/"
cp assets/openmono/OFL.txt "$out/licenses/OpenMono-OFL.txt"
cp assets/palettes.md "$out/licenses/palettes.md"
cp "$toolchain/LICENSE" "$out/licenses/Blood-LICENSE.txt"
cp "$toolchain/THIRD-PARTY-NOTICES.md" "$out/licenses/Blood-THIRD-PARTY-NOTICES.md"
cp "$toolchain/UNICODE-LICENSE.txt" "$out/licenses/UNICODE-LICENSE.txt"
tar czf "$out.tar.gz" -C target/release "$name"
echo "wrote $out.tar.gz"
