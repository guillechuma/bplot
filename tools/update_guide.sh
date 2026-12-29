#!/bin/bash
# Writes the guide that is part of bplot to docs/guide/, for reading in a browser. Run it after a change to
# cli/guide.blood or to the keys of a spec, with a new target/bplot. The tests compare the pages with the program.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p docs/guide
for topic in quick charts stats units style themes figures sql reports keys; do
    { echo "<!-- Written by tools/update_guide.sh from bplot guide $topic. Change cli/guide.blood instead. -->"
      echo
      target/bplot guide "$topic"; } > "docs/guide/$topic.md"
done
