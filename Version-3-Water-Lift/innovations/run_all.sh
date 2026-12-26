#!/bin/sh
# Runs all innovation studies, about 100 seconds, at most four at the same time. Run ../calculations/run_all.sh afterwards, its overview picture uses combined.json.
cd "$(dirname "$0")" && P=../../Magnetic-Generator/.venv/bin/python && LOG=$(mktemp -d) || exit 1
together() {
  pids=""; for f in "$@"; do $P -B $f.py > "$LOG/$f" 2>&1 & pids="$pids $!"; done
  bad=0; for p in $pids; do wait $p || bad=1; done
  for f in "$@"; do echo "== $f"; cat "$LOG/$f"; done
  [ $bad = 0 ] || { echo "A script failed, see above"; rm -r "$LOG"; exit 1; }
}
together turgo crossflow_nozzle too_weak voltage_limiter
together propeller mosfet_rectifier circuit_board_stator
together combined
together magnet_ram
rm -r "$LOG"
