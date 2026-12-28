#!/bin/sh
# Exercise the packaged CLI and its file references outside the checkout.
set -eu
downloads="$(cd "$1" && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cd "$work"
BPLOT_FROM="file://$downloads" BPLOT_INSTALL_DIR="$PWD/bin" sh "$downloads/install.sh"
printf 'x,y\n1,2\n2,4\n3,5\n' > points.csv
bin/bplot suggest points.csv --x x --y y --spec > plot.json
bin/bplot check plot.json
bin/bplot draw plot.json -o points.png
test -s points.png
