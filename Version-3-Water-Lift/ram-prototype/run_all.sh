#!/bin/bash
# Runs all experiments of the ram module again, except the flow simulations e2 and e2c, which need OpenFOAM. About 6 minutes.
cd "$(dirname "$0")" || exit 1
PY=../../Magnetic-Generator/.venv/bin/python; failed=0
run() { "$PY" -B "$1" > /dev/null 2>&1 && echo "ok   $1" || { echo "FAIL $1"; return 1; }; }
run cad/build_ram.py || failed=1
pids=(); for s in proof/e1_model.py proof/e2b_measured_rams.py proof/e3_magnet.py; do run $s & pids+=($!); done; for p in "${pids[@]}"; do wait "$p" || failed=1; done
for s in proof/e5_module.py proof/e8_restart.py proof/e4_lid.py proof/e4c_block.py proof/e4b_strength.py proof/e4d_valve_hit.py studies/cheaper.py proof/e6_money.py proof/e7_closed_loop.py proof/path_picture.py cad/drawings.py cad/pictures.py; do run $s || failed=1; done
exit $failed
