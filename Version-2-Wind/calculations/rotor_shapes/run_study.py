"""Runs the cases of the rotor shape study with flow_sim.py and collects the results in flow_sim.json.   [SIM]
python run_study.py            runs every case that has no result yet (about 1 to 5 minutes for each case on the graphics unit of an Apple M1 Max)
python run_study.py name ...   runs only these cases again"""
import json, math, os, sys
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); OUT = H + "/flow_sim.json"
import numpy as np

def wing(angle, chord=.25, span=1., k=200):
    """flat plate wing, span = 4 chords"""
    from flow_sim import sheet
    s, z = np.meshgrid(np.linspace(-chord / 2, chord / 2, k), np.linspace(-span / 2, span / 2, 3 * k), indexing="ij"); a = math.radians(angle); return [sheet(np.stack([s * math.cos(a), -s * math.sin(a), z], 2))]

FAST = dict(D=48, W=4., down=2.5, settle=5., first=7., average=2.5); GOOD = dict(D=72, W=4., down=2.5, settle=4.5, first=7., average=2.2); T4 = (1., 1.5, 2., 2.5); SAV = dict(axis=2, area_factor=1.05, settle=5., average=3.9, W=4., down=2.5)
S = lambda **k: ("spiral", k)
# name: (shape, options of the shape, options of the run)
CASES = {
 "check ideal disc 32": ("disc", {}, dict(D=32, disc_ct=8 / 9, thick=2., settle=14., average=5.)),
 **{f"check solid disc {d}": ("disc", dict(tilt=1.), dict(D=d, W=4., down=2.5, settle=12., average=12.)) for d in (32, 48)},
 **{f"check solid disc {d} waves": ("disc", dict(tilt=1.), dict(D=d, W=4., down=2.5, settle=12., average=12., waves=.03)) for d in (32, 48)},
 # why is the drag of the disc too high? one change at a time
 "check solid disc 32 wide tunnel": ("disc", dict(tilt=1.), dict(D=32, W=7., up=3.5, down=4.5, settle=12., average=12.)),
 "check solid disc 32 no slip": ("disc", dict(tilt=1.), dict(D=32, W=4., down=2.5, settle=12., average=12., slip=0.)),
 "check solid disc 32 more turbulent viscosity": ("disc", dict(tilt=1.), dict(D=32, W=4., down=2.5, settle=12., average=12., cs=.17)),
 "check savonius 64 long": ("savonius", dict(gap=.1, height=1.05), dict(D=64, tsr=(.8,), **{**SAV, "settle": 12.8, "average": 7.86})),
 "check savonius 48 waves": ("savonius", dict(gap=.1, height=1.05), dict(D=48, tsr=(.8,), waves=.03, **SAV)),
 "check wing 8 deg 48": ("wing", dict(angle=8.), dict(D=48, axis=2, area_factor=.25, settle=6., average=3., W=4., up=1.8, down=2.2)),
 "check wing 8 deg 80": ("wing", dict(angle=8.), dict(D=80, axis=2, area_factor=.25, settle=6., average=3., W=4., up=1.8, down=2.2)),
 "check wing 20 deg 80": ("wing", dict(angle=20.), dict(D=80, axis=2, area_factor=.25, settle=6., average=3., W=4., up=1.8, down=2.2)),
 # the same tunnel for all grids, only the cells change
 **{f"check savonius {d}": ("savonius", dict(gap=.1, height=1.05), dict(D=d, tsr=(.8,), **SAV)) for d in (32, 48, 64, 88)},
 # sheet as thick as on the grid with 32 cells: separates the effect of the sheet thickness from the effect of the grid
 "check savonius 64 thick sheet": ("savonius", dict(gap=.1, height=1.05), dict(D=64, tsr=(.8,), thick=3.2, **SAV)),
}
CASES.update({f"spiral {n}": (*S(**k), dict(tsr=T4, **FAST)) for n, k in {
 "A depth 0.5 wrap 360 lean 0": dict(depth=.5, wrap=360., lean=0.),
 "archimedes depth 0.8 wrap 360 lean 30": dict(depth=.8, wrap=360., lean=30.),
 "B depth 0.5 wrap 180 lean 0": dict(depth=.5, wrap=180., lean=0.),
 "C depth 0.5 wrap 180 lean 15": dict(depth=.5, wrap=180., lean=15.),
 "D depth 0.5 wrap 120 lean 30": dict(depth=.5, wrap=120., lean=30.),
}.items()})

# best shape so far: higher speed, finer grid, own variations, start and storm (standing still)
D0 = dict(depth=.5, wrap=120., lean=30.)
CASES.update({
 "spiral D fast 3.0 3.5": (*S(**D0), dict(tsr=(3., 3.5), **FAST)),
 "spiral D fine": (*S(**D0), dict(tsr=(2.5,), **GOOD)),
 "spiral D five blades": (*S(**D0, blades=5), dict(tsr=(1.5, 2.5), **FAST)),
 "spiral D open center": (*S(**D0, inner=.35), dict(tsr=(1.5, 2.5), **FAST)),
 "spiral D depth 0.35": (*S(**{**D0, "depth": .35}), dict(tsr=(1.5, 2.5), **FAST)),
 "spiral D lean 15": (*S(**{**D0, "lean": 15.}), dict(tsr=(1.5, 2.5), **FAST)),
 "spiral D waves": (*S(**D0), dict(tsr=(2.5,), waves=.03, **FAST)),
 "spiral D standing": (*S(**D0), dict(tsr=(0.,), D=48, W=4., down=2.5, settle=10., average=10., waves=.03)),
 "spiral B standing": (*S(depth=.5, wrap=180., lean=0.), dict(tsr=(0.,), D=48, W=4., down=2.5, settle=10., average=10., waves=.03)),
})

def run(name):
    from flow_sim import case, spiral, disc, savonius
    kind, k, o = CASES[name]; print("==", name, flush=True); res, info = case(dict(spiral=spiral, disc=disc, savonius=savonius, wing=wing)[kind](**k), **o)
    d = json.load(open(OUT)) if os.path.exists(OUT) else dict(evidence="[SIM] lattice Boltzmann simulation, nothing built or measured", cases={})
    for r in res: r.pop("mean", None)
    d["cases"][name] = dict(shape=kind, shape_options=k, run=info, results=res); json.dump(d, open(OUT, "w"), indent=1)
if __name__ == "__main__":
    done = json.load(open(OUT))["cases"] if os.path.exists(OUT) else {}
    for n in sys.argv[1:] or [c for c in CASES if c not in done]: run(n)
