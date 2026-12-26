"""Turns the readings of the test rig into efficiencies and a decision. Needs only Python; with matplotlib it also draws results.png.
    python3 evaluate.py readings.csv
    python3 evaluate.py --selftest        invented readings with known answers, to check this script
One line per reading in readings.csv:
    wheel        A, B or C
    kind         load, or free when the brake is pulled out completely
    water_kg     water caught in the tub; empty if you did not weigh at this point
    seconds      time for this water
    tube_mm      water level in the clear tube, measured from the height of the shaft
    scale_g      reading of the kitchen scale, zeroed with the wheel at rest
    rpm          speed of the shaft"""
import csv, math, os, random, sys
G, LEVER, BORE, NOZZLE_C, STANDING, SIZE = 9.81, .110, .069, .090, 1.9, 4.0
# m from the shaft to the scale; bore at the tap; nozzle C lies 0.09 m below the shaft; points that wheel C gains with a standing shaft; points that cross-flow wheel B gains at full size (model)
HERE = os.path.dirname(os.path.abspath(__file__))

def num(x): x = (x or "").strip().replace(",", "."); return float(x) if x else None
def read(path):
    rows = []
    with open(path, newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if not (r.get("wheel") or "").strip(): continue
            q = dict(line=i, wheel=r["wheel"].strip().upper(), kind=(r.get("kind") or "load").strip().lower(), **{k: num(r.get(k)) for k in ("water_kg", "seconds", "tube_mm", "scale_g", "rpm")})
            if q["wheel"] not in "ABC" or q["kind"] not in ("load", "free") or q["tube_mm"] is None or not q["rpm"] or (q["kind"] == "load" and q["scale_g"] is None): raise SystemExit(f"line {i}: wheel must be A, B or C, kind load or free, and tube_mm, rpm and scale_g must be filled in")
            rows.append(q)
    return rows
def head_and_flow(tube, k):
    """Total head in front of the nozzle and water. The water follows q = k * sqrt(head), the head contains the speed of this water."""
    h = tube
    for _ in range(30): q = k * math.sqrt(h); h = tube + (q / 1000 / (math.pi / 4 * BORE ** 2)) ** 2 / 2 / G
    return h, q
def line(p):
    """Straight line through points (x, y); the mean if there are fewer than three different x."""
    n = len(p); mx, my = sum(x for x, _ in p) / n, sum(y for _, y in p) / n; s = sum((x - mx) ** 2 for x, _ in p)
    b = sum((x - mx) * (y - my) for x, y in p) / s if len({round(x, -1) for x, _ in p}) > 2 else 0.; return lambda x: my + b * (x - mx)
def parabola(p):
    """Least squares parabola: returns best x and highest y."""
    n = len(p); m = sum(x for x, _ in p) / n; s = [sum((x - m) ** k for x, _ in p) for k in range(5)]; t = [sum(y * (x - m) ** k for x, y in p) for k in range(3)]; a = [[s[i + j] for j in range(3)] + [t[i]] for i in range(3)]
    for i in range(3):
        j = max(range(i, 3), key=lambda r: abs(a[r][i])); a[i], a[j] = a[j], a[i]
        for r in range(3):
            if r != i: f = a[r][i] / a[i][i]; a[r] = [u - f * v for u, v in zip(a[r], a[i])]
    c0, c1, c2 = (a[i][3] / a[i][i] for i in range(3)); return (m - c1 / 2 / c2, c0 - c1 * c1 / 4 / c2) if c2 < 0 else (None, None)

def work(rows):
    out = {}
    for w in "ABC":
        R = [r for r in rows if r["wheel"] == w]
        if not R: continue
        up = NOZZLE_C if w == "C" else 0.; weighed = []
        for r in R:
            if r["water_kg"] and r["seconds"]: q = r["water_kg"] / r["seconds"]; h = r["tube_mm"] / 1000 + up + (q / 1000 / (math.pi / 4 * BORE ** 2)) ** 2 / 2 / G; weighed.append((r["rpm"] / math.sqrt(h), q / math.sqrt(h)))
        if not weighed: raise SystemExit(f"wheel {w}: the water was not weighed at any point")
        K = line(weighed) if w != "C" else line([(0, y) for _, y in weighed]); P = []      # a free jet does not feel the wheel; the cross-flow nozzles do, a little
        for r in R:
            h, q = head_and_flow(r["tube_mm"] / 1000 + up, K(r["rpm"] / math.sqrt(r["tube_mm"] / 1000 + up)))
            for _ in range(3): h, q = head_and_flow(r["tube_mm"] / 1000 + up, K(r["rpm"] / math.sqrt(h)))
            t = (r["scale_g"] or 0.) / 1000 * G * LEVER; p = t * r["rpm"] * math.pi / 30; e = p / (G * h * q)
            err = 100 * math.sqrt((math.hypot(.2 * q / 60, .3 / 60) / math.sqrt(max(1, len(weighed)))) ** 2 + (.005 / h) ** 2 + (3 / max(r["scale_g"] or 0., 3)) ** 2 + (.5 / 110) ** 2 + .0035 ** 2 + .003 ** 2)
            P.append(dict(line=r["line"], kind=r["kind"], head_m=h, water_l_s=q * math.sqrt(2 / h), torque_nm=t * 2 / h, rpm=r["rpm"] * math.sqrt(2 / h), shaft_w=p * (2 / h) ** 1.5, efficiency=100 * e, plus_minus=e * err))
        load = [p for p in P if p["kind"] == "load"]; free = [p["rpm"] for p in P if p["kind"] == "free"]; top = max(load, key=lambda p: p["efficiency"]); best = (top["rpm"], top["efficiency"]); near = [(p["rpm"], p["efficiency"]) for p in load if .7 * top["rpm"] < p["rpm"] < 1.4 * top["rpm"]]
        if len(near) >= 4:
            n, e = parabola(near)
            if n and min(x for x, _ in near) <= n <= max(x for x, _ in near) and abs(e - top["efficiency"]) < 3: best = (n, e)
        out[w] = dict(points=sorted(P, key=lambda p: p["rpm"]), best_rpm=best[0], efficiency=best[1], plus_minus=top["plus_minus"], water_l_s=top["water_l_s"], free_over_best=max(free) / best[0] if free else None)
    return out
def verdict(o):
    """The rules were fixed before the test: ../concept.md and the two studies."""
    L = []; need = {}
    if "A" in o:
        e, q = o["A"]["efficiency"], o["A"]["water_l_s"]; need["the present design, wheel A"] = 123.6 / (e / 100 * G * 1.68)
        L.append(f"A: {e:.1f} %. " + ("The old test is confirmed (39.6 %)." if e >= 37 else "The old test left out the speed of the water; plan with this value." if e <= 34 else "Between the two readings of the old test; plan with this value.") + f" Water {q:.2f} L/s at 2 m; the two readings expect 3.42 or 3.02.")
    if "B" in o:
        e = o["B"]["efficiency"]; need["the new nozzle, wheel B"] = 123.6 / ((e + SIZE) / 100 * G * 1.68)
        L.append(f"B: {e:.1f} %. " + ("Below 45 %: drop the new nozzle." if e < 45 else "55 % or more: the new nozzle goes into the design." if e >= 55 else "Between 45 and 55 %: take the shape, plan with this value."))
    if "C" in o:
        e = o["C"]["efficiency"] + STANDING; need["the Turgo wheel C"] = (123.6 + 1.5) / (e / 100 * G * 1.67)
        L.append(f"C: {o['C']['efficiency']:.1f} %, with a standing shaft about {e:.1f} %. " + ("Below 54 %: drop the Turgo wheel." if e < 54 else "54 % or more: the Turgo wheel stays in the race."))
    for w in o:
        f = o[w]["free_over_best"]
        if f: L.append(f"{w}: without load it turns {f:.2f} times as fast. " + ("More than 2.1: not without a brake or a voltage limiter." if f > 2.1 else "Allowed, the limit is 2.1."))
        else: L.append(f"{w}: speed without load is missing.")
    if need: L.append("Water for 100 W at a drop of 2 m: " + ", ".join(f"{k} {v:.1f} L/s" for k, v in sorted(need.items(), key=lambda x: x[1])) + ".")
    return L
def report(o):
    for w in o:
        print(f"\nWheel {w}, all values carried over to 2.00 m of head\n  line  kind   head m  water L/s  torque Nm   rpm   shaft W  efficiency %")
        for p in o[w]["points"]: print(f"  {p['line']:4d}  {p['kind']:5s} {p['head_m']:6.3f} {p['water_l_s']:9.2f} {p['torque_nm']:10.3f} {p['rpm']:6.0f} {p['shaft_w']:8.1f} {p['efficiency']:8.1f} +/- {p['plus_minus']:.1f}")
        print(f"  best: {o[w]['efficiency']:.1f} % at {o[w]['best_rpm']:.0f} rpm")
    print("\nDecision"); [print(" ", x) for x in verdict(o)]
def picture(o, path):
    try: import matplotlib
    except ImportError: print("\nNo picture: matplotlib is not installed."); return
    matplotlib.use("Agg"); import matplotlib.pyplot as plt
    f, a = plt.subplots(figsize=(9, 5.2), dpi=130); C = dict(A="#7b8490", B="#257de0", C="#f47230")
    for w in o:
        p = [(x["rpm"], x["efficiency"], x["plus_minus"]) for x in o[w]["points"]]; a.errorbar(*zip(*[(x, y) for x, y, _ in p]), yerr=[e for *_, e in p], color=C[w], marker="o", lw=1.8, capsize=3, label={"A": "A, copy of the published wheel", "B": "B, new nozzle", "C": "C, Turgo wheel"}[w])
    for s in ("top", "right"): a.spines[s].set_visible(False)
    a.set(xlabel="speed of the shaft at 2.00 m, rpm", ylabel="efficiency, nozzle to shaft, %", ylim=(0, None)); a.grid(axis="y", color="#e4e7eb"); a.set_axisbelow(True); a.legend(frameon=False); f.tight_layout(); f.savefig(path); print("\npicture:", path)

def selftest():
    """Invented wheels: water, torque line and head are given, the script has to find efficiency, best speed and free-running speed again."""
    g = random.Random(4); worst = 0.
    for w, k, t0, n0 in (("A", 2.42, 1.10, 924), ("B", 2.33, 1.25, 1150), ("C", 3.04, 3.6, 690)):
        up = NOZZLE_C if w == "C" else 0.; rows = []; true = G * 0
        for i, x in enumerate((.35, .42, .48, .5, .53, .6, .68, 1.)):
            h = 2.05 + up + .03 * g.random(); q = k * math.sqrt(h); n = x * n0 * math.sqrt(h / 2); t = t0 * h / 2 * (1 - x); tube = h - up - (q / 1000 / (math.pi / 4 * BORE ** 2)) ** 2 / 2 / G
            rows.append(dict(line=i + 2, wheel=w, kind="free" if x == 1 else "load", water_kg=60. if i % 2 == 0 else None, seconds=60. / q if i % 2 == 0 else None, tube_mm=1000 * tube, scale_g=1000 * t / G / LEVER, rpm=n))
        o = work(rows)[w]; true = 100 * t0 * n0 * math.pi / 30 / 4 / (G * 2 * k * math.sqrt(2)); d = (o["efficiency"] - true, o["best_rpm"] / n0 - .5, o["free_over_best"] - 2); worst = max(worst, abs(d[0]), 100 * abs(d[1])); print(f"{w}: true {true:.2f} %, found {o['efficiency']:.2f} %; best speed off by {100 * d[1]:.2f} %; free-running ratio {o['free_over_best']:.3f}, true 2")
    assert worst < .2, worst; print("self-test passed")
if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest(); sys.exit()
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    rows = read(sys.argv[1])
    if not rows: raise SystemExit("No readings yet: fill in readings.csv, one line per reading. See procedure.md.")
    o = work(rows); report(o); picture(o, os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "results.png"))
