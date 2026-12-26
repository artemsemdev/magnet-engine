#!/bin/sh
# Runs every calculation of this study, about 10 seconds. Scripts that do not need each other run at the same time. Python environment: see Magnetic-Generator/README.md
cd "$(dirname "$0")" && P=../../Magnetic-Generator/.venv/bin/python && LOG=$(mktemp -d) || exit 1
together() {
  pids=""; for f in "$@"; do $P -B $f.py > "$LOG/$f" 2>&1 & pids="$pids $!"; done
  bad=0; for p in $pids; do wait $p || bad=1; done
  for f in "$@"; do echo "== $f"; cat "$LOG/$f"; done
  [ $bad = 0 ] || { echo "A script failed, see above"; rm -r "$LOG"; exit 1; }
}
together heat_lift other_ways loop_sim check_ram low_drop
together economics
together charts sketches
rm -r "$LOG"
