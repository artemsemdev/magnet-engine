"""Are 18 Pelton buckets enough? Geometric check that no water passes between two buckets at the working points of 05-Simulations/stream_map.json. [CALC]
A water particle that has just missed bucket k+1 must reach bucket k before the tip of bucket k leaves the jet. The faster the wheel runs against the jet, the more buckets are needed.
Run from the project root: .venv/bin/python -B 04-Calculations/bucket_count.py"""
import json, math, os
J = lambda p: json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", p)))
P, S = J("03-Engineering/design_params.json")["hydro"], J("05-Simulations/stream_map.json"); R, RO, Z, D = P["runner_pitch_diameter"] / 2, P["runner_od"] / 2, P["buckets"], P["nozzle_fitted"]
def buckets(head, rpm, d=D):                                              # speed ratio, number of buckets that is just enough
    ratio = rpm * math.pi / 30 * R / 1000 / (.97 * math.sqrt(2 * 9.81 * head)); y = R + d / 2; half = math.sqrt(RO ** 2 - y ** 2)            # y: outer edge of the jet
    arc, turn = 2 * math.degrees(math.acos(y / RO)), math.degrees(ratio * 2 * half / R); return ratio, 360 / (arc - turn) if arc > turn else math.inf
def limit(d=D):                                                           # highest speed ratio at which the built number is enough
    lo, hi = .1, .95
    for _ in range(50): m = (lo + hi) / 2; ok = buckets(10., m * .97 * math.sqrt(196.2) / (math.pi / 30 * R / 1000), d)[1] <= Z; lo, hi = (m, hi) if ok else (lo, m)
    return lo
if __name__ == "__main__":
    for s in S["sites"]:
        net = S["net_head_m"] * s["static_drop_m"] / S["static_drop_m"]; r, n = buckets(net, s["rpm"]); print(f"static drop {s['static_drop_m']:2g} m, {s['rpm']} rpm, nozzle {D} mm: speed ratio {r:.2f}, needs {n:4.1f} buckets, built {Z}: {'ok' if n <= Z else 'some water passes'}")
    print(f"18 buckets are enough up to a speed ratio of {limit():.2f}; above that the wheel is lightly loaded and some water passes, which does no harm")
