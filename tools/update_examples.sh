#!/bin/bash
# Redraws the reference plots in examples/ from the recipes in the guide. Run it after a change that
# is meant to alter plots, and look at every picture that changed before committing it.
set -euo pipefail
cd "$(dirname "$0")/../examples"
bplot=../target/bplot
"$bplot" guide recipes --json | python3 -I -c '
import json, sys
for r in json.load(sys.stdin):
    with open(r["name"] + ".json", "w") as f:
        json.dump(r["spec"], f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(r["name"])
' | while read -r name; do
    "$bplot" draw "$name.json" -o "$name.png" > /dev/null
    "$bplot" draw "$name.json" -o "$name.svg" > /dev/null
done
"$bplot" draw journal.json -o journal.pdf > /dev/null
