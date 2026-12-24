"""Paths and checked loading of the project files. Everything the page says comes from here, so a missing or contradicting file stops the build."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))                # Version-2-Wind
REPO = os.path.dirname(ROOT)
V1 = os.path.join(REPO, "Magnetic-Generator")
WARNINGS = []


def fail(message):
    raise SystemExit("BUILD STOPPED: " + message)


def warn(message):
    if message not in WARNINGS: WARNINGS.append(message)


def path(p):
    return os.path.join(ROOT, p)


def need(p, made_by=""):
    f = path(p)
    if not os.path.exists(f): fail(f"{p} is missing." + (f" It is made by {made_by}." if made_by else ""))
    return f


def text(p):
    return open(need(p), encoding="utf-8").read()


def load(p, made_by=""):
    try: return json.load(open(need(p, made_by), encoding="utf-8"))
    except json.JSONDecodeError as e: fail(f"{p} cannot be read as JSON ({e}). Is another script writing it right now?")


def same(a, b, tol, what):
    """Two files must say the same."""
    if abs(float(a) - float(b)) > tol: fail(f"{what}: {a} and {b} do not match")


def rx(pattern, s, what):
    m = re.search(pattern, s)
    if not m: fail(f"could not read {what}; pattern {pattern!r}")
    return m.group(1) if len(m.groups()) == 1 else m.groups()


def rnd(x, n=6):
    """Fewer digits, smaller page."""
    if isinstance(x, float): return float(f"{x:.{n}g}")
    if isinstance(x, dict): return {k: rnd(v, n) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [rnd(v, n) for v in x]
    return x


def project():
    """All data files, compared with each other."""
    P = load("design_params.json", "make_params.py")
    curve = load("calculations/power_curve.json", "calculations/wind_power.py")
    S = load("calculations/structure.json", "calculations/structure.py")
    W = load("calculations/wind_house.json", "calculations/wind_house.py")
    B = load("parts/parts.json", "parts/build_parts.py")
    L = load("parts/source.json")
    G = load("where/summary.json", "where/where_in_germany.py")
    man = load("cad/parts_manifest.json", "cad/build_cad.py")
    sim = load("electronics/controller_sim.json", "electronics/controller_sim.py")
    checks = {k: load(f"calculations/check_{k}.json", f"calculations/check_{k}.py") for k in ("generator", "power_curve", "rotor")}
    family = load("calculations/rotor_family.json", "calculations/rotor_family.py")

    # parts list: the total must be the sum of the positions, and the page of the regions must use the same cost
    total = sum(x["qty"] * x["unit_eur"] for x in L)
    same(total, B["total_eur"], 1, "parts/source.json and parts/parts.json, total price. Run parts/build_parts.py again")
    same(B["total_eur"], G["numbers"]["cost_eur"], 1, "parts/parts.json and where/summary.json, cost of the machine. Run where/where_in_germany.py again")
    same(sum(B["groups"].values()), B["total_eur"], 4, "parts/parts.json, sum of the groups")
    price, upkeep = G["numbers"]["price"], G["numbers"]["upkeep"]
    for v, y in B["payback_years"].items():
        if v not in W["by_mean_wind"]: fail(f"parts/parts.json has a payback for {v} m/s, wind_house.json has no gain for it")
        same(B["total_eur"] / (W["by_mean_wind"][v]["wind_adds"] * price - upkeep), y, .06 + .002 * y, f"payback at {v} m/s, wind_house.json against parts.json. Run parts/build_parts.py again")

    # generator: design, CAD and controller
    n = lambda i: sum(len(p["instances"]) for p in man["parts"] if p["id"] == i)
    if n("magnet") != P["generator"]["magnets_total"]: fail(f"cad/parts_manifest.json has {n('magnet')} magnets, design_params.json {P['generator']['magnets_total']}")
    if n("coil") != 12: fail("cad/parts_manifest.json does not have 12 coils")
    size = rx(r"block ([\d.]+ x [\d.]+ x [\d.]+) mm", P["generator"]["magnet"], "the size of the magnet")
    if size not in next(p["name"] for p in man["parts"] if p["id"] == "magnet"): fail(f"the magnet in the CAD is not {size} mm. Run cad/build_cad.py again")
    winding = f"{P['generator']['turns']} turns of {P['generator']['strands']} x {P['generator']['wire_d_bare']} mm"
    if winding not in next(p["name"] for p in man["parts"] if p["id"] == "coil"): fail(f"the coil in the CAD is not wound with {winding}. Run cad/build_cad.py again")
    same(P["rotor"]["diameter"] / 1000, load("calculations/rotor.json")["diameter_m"], .001, "diameter of the rotor, design_params.json and rotor.json")
    same(P["derived"]["ke_phase_peak_Vs_per_rad"], checks["generator"]["voltage_constant_program"], .001, "voltage constant, design_params.json and check_generator.json. Run calculations/check_generator.py again")

    # power curve against the second look at it
    at = lambda v: next((c for c in curve["curve"] if abs(c["wind"] - v) < 1e-6), None) or fail(f"power_curve.json has no point at {v} m/s")
    for v, q in checks["power_curve"]["points"].items(): same(at(float(v))["dc_W"], q["ours"], 1, f"power at {v} m/s, power_curve.json and check_power_curve.json. Run calculations/check_power_curve.py again")
    if curve["curve"][-1]["wind"] < 25: fail("power_curve.json ends below 25 m/s")

    bad = [q["part"] for q in S["safety_factors"] if not q["ok"]]
    if bad: warn("structure.json: safety factors below the wanted value: " + ", ".join(bad))
    fell = [k for k, c in sim["cases"].items() if not c["passed"]]
    if fell: warn("controller_sim.json: cases that did not pass: " + ", ".join(fell))
    return dict(P=P, curve=curve, S=S, W=W, B=B, L=L, G=G, man=man, sim=sim, checks=checks, family=family, at=at, total=total, price=price, upkeep=upkeep, winding=winding, magnet=size)


def differ(D):
    """Numbers in the documents that differ from the data files. The page copies texts from these documents, so correct them and build again."""
    W, B, G, at = D["W"], D["B"], D["G"]["numbers"], D["at"]; n = lambda v: f"{v:,.0f}"; O = []
    ev, rd, tests, el, rep = (text(p) for p in ("EVIDENCE.md", "README.md", "tests.md", "electronics/README.md", "where/report.md"))
    def look(name, s, wants):
        for what, v in wants:
            if v not in s: O.append(f"{name}: {what} should be {v}")
    look("EVIDENCE.md", ev, [("power at 5 m/s", f"{at(5.)['dc_W']:.0f} W"), ("power at 7 m/s", f"{at(7.)['dc_W']:.0f} W"), *((f"gain at {v} m/s", f"{W['by_mean_wind'][v]['wind_adds']} kWh") for v in ("3.0", "4.0", "4.5", "5.0")),
        ("number of safety factors", f"{len(D['S']['safety_factors'])} safety factors"), ("second checks", f"{len(D['S']['checks'])} main results"), ("cases of the controller", f"{sum(c['passed'] for c in D['sim']['cases'].values())} of {len(D['sim']['cases'])}"),
        ("measured hours", f"{G['hours_million']} million"), ("stations", f"{G['stations']} weather stations"), ("voltage constant", f"{D['checks']['generator']['voltage_constant_program']}")])
    look("README.md", rd, [("magnet", D["magnet"] + " mm"), ("magnet discs", f"{D['P']['generator']['disc_od']:g} mm")])
    look("where/report.md", rep, [("cost", f"{n(B['total_eur'])} EUR"), ("gain of the best region", str(D["G"]["ten_best"][0]["gain_kwh"]))])
    trip = rx(r"thyristor fires at ([\d.]+) V", el, "the trip voltage"); hw = D["P"]["electrical"].get("hardware_overvoltage_relay_V")
    if hw is not None and abs(float(trip) - hw) > .01: O.append(f"design_params.json: hardware_overvoltage_relay_V is {hw:g}, but electronics/README.md sets the trip board to {float(trip):g} V")
    if "3 m rotor" in tests: O.append("tests.md: rotor size")
    return O
