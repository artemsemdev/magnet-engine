"""Can electricity from the home-built ram get cheaper than from a small water wheel? Where the watts and the money are lost, what can be left out, and the same savings given to the wheel.   [CALC] and [SIM], nothing was built, many prices ESTIMATE
1 generator at small flow   2 cheaper generator and bought hub motor   3 connection box and heat when nobody stops the water   4 one lid, one block, one vessel for several rams   5 money, same method as proof/e6_money.py   6 random draws   7 picture
Uses the generator and heat model of more_watts.py, the ram results of proof/e5_module.json and the strength numbers of proof/e4b_strength.json. Writes cheaper.json and cheaper.png, about 45 s, one process."""
import csv, json, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, H); os.chdir(H)
import more_watts as W                                             # adds the folders of version 1 and of calculations/ to the path
import make_params as MP
from afpm_core import build
from house_gain import gain
M, S, G, NRUN = W.M, W.S, 9.81, W.NRUN
get = lambda p: json.load(open(os.path.join(H, p))); E5, STR, LID, E6 = get("../proof/e5_module.json"), get("../proof/e4b_strength.json"), get("../proof/e4_lid.json"), get("first_money.json")
PEAK, STALL, BLOCK = STR.get("worst_peak_bar", STR.get("peak_bar")), STR.get("outlet_shut_without_safety_valve_bar", 30 * .0981), get("../cad/verification.json")["block, kg"]
LIST = float(list(csv.DictReader(open(H + "/../parts-list.csv")))[-1]["eur_together"]); LESS = 25 + 40 + 19 / 2 + 15       # EUR a further module is cheaper: form is there, cutting and freight shared, half the glue, rest of the material; as in e6
MODULE = dict(first_design=(609.92, 520.), parts_list=(LIST, LIST - LESS))                 # EUR for the first and for every further module. first_design: price with which e6_money.json was made. parts_list: ../parts-list.csv as it is now, stronger and dearer
OUT = dict(evidence="[CALC] and [SIM], nothing was built, many prices ESTIMATE", inputs_read=dict(ram_drops=E5["drops"], knob=[dict(smallest_gap_mm=q["smallest_gap_mm"], stream_l_s=q["stream_l_s"][1], delivers_l_s=q["delivers_l_s"][1]) for q in E5["knob"]], worst_peak_bar=PEAK, outlet_shut_bar=STALL, block_kg=BLOCK, module_eur=MODULE))
def say(*a): print(*a, flush=True)

# ================================================================ generator: any number of magnets, coils, turns. Field and resistance from afpm_core.py, rectifier map, bearings and air drag from version 1
BASE = build(MP.geom(turns=24, strands=10), fast=True); L0 = S.LS * (24 / 38) ** 2        # H, one phase of the 24-turn winding
def machine(turns, strands=10, **kw):
    """ke: V per rad/s of one phase, peak. R: ohm at 20 C. L: scaled with turns², coils in series, length of a turn and magnetic gap."""
    m = build(MP.geom(turns=turns, strands=strands, **kw), fast=True); g = m.g; gap = lambda g: g.gap_mm + (2 if g.two_magnet_rotors else 1) * g.mag_h
    L = L0 * (turns / 24) ** 2 * g.coil_per_phase / 4 * m.coil["mlt"] / BASE.coil["mlt"] * gap(BASE.g) / gap(g)
    return dict(turns=turns, ke=float(m.ke_ph_pk), R=float(m.R20), L=float(L), p=g.p, eddy=float(m.p_eddy(1000.)), fill=m.coil["fill_actual"])
def run(mc, shaft, free, vd=W.SCH, Tc=45., Tm=32.):
    """shaft: most watts the water wheel can give, at half its free speed. free: its free speed, rpm. Finds the speed with the most watts into the battery input (16 to 60 V)."""
    best = None
    for n in np.linspace(.25 * free, .8 * free, 100):
        w = n * math.pi / 30; have = 4 * shaft * n / free * (1 - n / free); E = mc["ke"] * S.BR_T(Tm) * w; R = mc["R"] * (1 + .00393 * (Tc - 20)); q = min(mc["p"] * w * mc["L"] / R, S.MP["q"][-1]); v0 = math.sqrt(3) * E; v = np.linspace(.3 * v0, .999 * v0, 120); i = np.zeros(120)
        for _ in range(4): x = np.clip((v + 2 * (vd[0] + vd[1] * i)) / v0, .05, 1.); pt = np.stack([x, np.full(120, q)], -1); i = np.maximum(0, S.f_i(pt)) * E / R
        ir = np.maximum(0, S.f_r(pt)) * E / R; eddy, bear, air = mc["eddy"] * (n / 1000) ** 2, S.TB(800) * w, float(S.p_wind(n)); need = v * i + 3 * ir ** 2 * R + 2 * (vd[0] + vd[1] * i) * i + eddy + bear + air; k = np.flatnonzero(need <= have)
        if k.size == 0 or k[0] == 0: continue
        j = k[0]; f = (have - need[j]) / (need[j - 1] - need[j]); mix = lambda a: float(a[j] + f * (a[j - 1] - a[j])); V, I = mix(v), mix(i)
        if V >= 16. and (best is None or V * I > best["dc"]): best = dict(dc=V * I, rpm=float(n), volts=V, amps=I, copper=float(3 * mix(ir) ** 2 * R), diodes=2 * (vd[0] + vd[1] * I) * I, eddy=float(eddy), bearings=float(bear), air=air)
    return best
def v_open(mc, rpm): return float(math.sqrt(3) * mc["ke"] * S.BR_T(-10.) * rpm * math.pi / 30 * 1.32 / 1.28 * 1.021)       # no load, strongest magnets, -10 C, gap 0.3 mm too small: worst case of version 1
WIDE = (25 / 32) ** 4                                                                    # loss of a 32 mm hose compared with 25 mm, same number of bends
def net(h, q, nozzles=2, wide=False): return h - .5 - min(.5, .5 * (WIDE if wide else 1.) * (q / (1.05 * nozzles)) ** 2)        # m in front of the nozzle: 0.5 for the height, 0.5 for a 25 mm hose at 1.05 L/s, as in the first ram study
def free(head, pitch=.150): return NRUN * math.sqrt(head) * .150 / pitch                 # rpm of the nozzle wheel without load
RELIEF, RUNNER = 13., .65                                                                # m, relief valve; share of the water power that reaches the shaft: printed wheel, one jet 0.654 [MEASURED by others], see more_watts.md
def knob(stream): k = sorted((q["stream_l_s"][1], q["delivers_l_s"][1]) for q in E5["knob"]); return float(np.interp(stream, [a for a, _ in k], [b for _, b in k]))      # 2 m of drop: the magnet gap sets how much water the ram takes

def question_1():
    say("\n1  GENERATOR AT SMALL FLOW: one module, 2 m, 0.72 L/s"); m24 = machine(24); m22 = machine(22); q = E5["drops"][1]["delivers_l_s"][1]; hd = net(9.8, q); water = q * G * hd; shaft = RUNNER * water; pairs = [(run(machine(t), x, free(9.24)), W.work(x, free(9.24), t, 10, Ta=25.)) for t, x in ((24, 42.7), (22, 45.), (22, 90.), (24, 37.2))]
    say(f"check, W here / more_watts.py: {[(round(a['dc'], 1), b['dc_w']) for a, b in pairs]}; worst voltage at 11 m {v_open(m24, free(11.)):.2f} V, version 1 {M.v_worst(24, 11.):.2f} V")
    r = run(m24, shaft, free(hd)); ledger = dict(water_at_nozzle_w=round(water, 1), lost_in_nozzle_wheel_w=round(water - shaft, 1), shaft_w=round(shaft, 1), wheel_not_at_best_speed_w=round(shaft - r["dc"] - sum(r[k] for k in ("copper", "diodes", "eddy", "bearings", "air")), 1), **{k + "_w": round(r[k], 1) for k in ("copper", "diodes", "eddy", "bearings", "air")}, battery_input_w=round(r["dc"], 1), generator_and_diodes_pct=round(100 * r["dc"] / shaft), e6_reads_w=round(float(np.interp(q, [.25, .85], [0, 40])), 1)); say("where the watts go:", ledger); T = []
    def row(name, mc, q=q, h=9.8, eta=RUNNER, pitch=.150, vd=W.SCH, nozzles=2, wide=False, relief=RELIEF, note=""):
        hd = net(h, q, nozzles, wide); r = run(mc, eta * q * G * hd, free(hd, pitch), vd); T.append(dict(change=name, dc_w=round(r["dc"], 1), rpm=round(r["rpm"]), volts=round(r["volts"], 1), worst_open_v=round(v_open(mc, free(relief - .5, pitch)), 1), note=note)); say("  ", T[-1])
    row("as designed, silicon diodes", m24, vd=W.SIL); row("as designed, Schottky diodes", m24); row("22 turns, needed for the relief valve", m22, note="this is the base for the lines below"); row("one nozzle in place of two", m22, nozzles=1, note="more loss in the single hose"); row("one nozzle, hose of 32 mm", m22, nozzles=1, wide=True, note="planned"); row("half the copper: 22 turns of 5 wires", machine(22, 5)); row("smaller nozzle wheel, 100 mm", machine(15), pitch=.100); row("larger nozzle wheel, 200 mm", machine(29, 7), pitch=.200)
    row("less air between coil and magnets, 1 mm", machine(20, clear=1.)); row("transistors in place of diodes", m22, vd=(.03, .01), note="extra board, not planned"); row("nozzle wheel 70 %", m22, eta=.70); row("bought nozzle wheel 80 %", m22, eta=.80, note="about 400 USD")
    P = []
    for p in E5["pressure"]:
        h, q_ = p["pressure_m"], p["delivers_l_s"][1]
        if h > 16: continue
        t = int(55. / v_open(machine(1, 1), free(h * RELIEF / 9.8 - .5))); hd = net(h, q_); r = run(machine(t, max(1, 220 // t)), RUNNER * q_ * G * hd, free(hd)); P.append(dict(pressure_m=h, stream_l_s=p["stream_l_s"][1], turns=t, dc_w=round(r["dc"], 1), dc_w_per_l_s_of_stream=round(r["dc"] / p["stream_l_s"][1], 2))); say("  ", P[-1])
    return dict(check=dict(watts_here_and_more_watts=[(round(a["dc"], 1), b["dc_w"]) for a, b in pairs], worst_v_here=round(v_open(m24, free(11.)), 2), worst_v_version_1=round(M.v_worst(24, 11.), 2)), ledger=ledger, levers=T, pressure=P)

# ================================================================ 2  cheaper generator
HUB = dict(kv=16., R_phase=.18, drag_nm_worst=.9, eur=55., rest=dict(plate_shaft_adapter_splash_housing=90, larger_nozzle_wheel_in_segments=45, tools=40, shipping=40))      # KV, ohm: ODrive guide for hoverboard motors. 0.9 Nm: 60 W at 640 rpm with its driver, 27-slot scooter motor, MDPI Electronics 15(7) 1478. EUR: search result only; rest ESTIMATE
def question_2():
    say("\n2  CHEAPER GENERATOR"); V = []; cases = [("one module, 2 m", knob(6.)), ("1.6 L/s", 1.6)]
    for name, saved, kw in (("32 magnets 25 x 7, 12 coils (as designed)", 0, {}), ("16 magnets on one disc, plain steel disc opposite", 26, dict(two_magnet_rotors=False)), ("the same with a stator of 8 mm", 26, dict(two_magnet_rotors=False, stator_h=8.)), ("32 smaller magnets 20 x 5", None, dict(mag_t=20., mag_r=20., mag_h=5.)), ("24 magnets, 9 coils", 13, dict(poles=12, coils=9, r_mean=58.5))):
        turns = int(55. / v_open(machine(1, 1, **kw), free(RELIEF - .5))); o = dict(generator=name, turns=turns, saves_eur=saved)
        for lab, q in cases:
            hd = net(9.8, q); rs = [run(mc, RUNNER * q * G * hd, free(hd)) for mc in (machine(turns, s, **kw) for s in (4, 5, 6, 8, 10)) if mc["fill"] <= .45]; o[lab + ", dc_w"] = round(max(r["dc"] for r in rs if r), 1)
        V.append(o); say("  ", o)
    return V
def hub_motor(new, generator_eur):
    """Bought hub motor of a hoverboard in place of our generator, one module at 2 m. How much drag may it have before it is worse?"""
    q = knob(6.); hd = net(9.8, q, 1, True); shaft = RUNNER * q * G * hd; pitch = .150 * free(RELIEF - .5) * 1.04 / (57. * HUB["kv"]); fr = free(hd, pitch); n = fr / 2; eur = new["eur"] - generator_eur + FITTINGS["one_nozzle"] + HUB["eur"] + sum(HUB["rest"].values()); v = n / HUB["kv"]
    def value(drag): w = max(shaft - drag * n * math.pi / 30, 0.); i = w / v; dc = w - 2 * HUB["R_phase"] * i * i - 1.2 * i; k = gain(dc + (5 - OWN["A"]) / .92) if dc > 6 else 0; return dict(drag_nm=round(float(drag), 3), drag_w=round(drag * n * math.pi / 30, 1), dc_w=round(dc, 1), eur_per_yearly_kwh=round(eur / k, 2) if k > 5 else None)
    T = [value(x) for x in (0., .1, .2, .3, .5, HUB["drag_nm_worst"])]; lim = next(float(x) for x in np.arange(0, .9, .005) if (value(x)["eur_per_yearly_kwh"] or 99.) > new["eur_per_yearly_kwh"])
    o = dict(nozzle_wheel_mm=round(1e3 * pitch), free_rpm=round(fr), working_rpm=round(n), volts=round(n / HUB["kv"], 1), worst_open_v=57., eur=round(eur), drag=T, wins_below_nm=round(lim, 2), wins_below_w=round(lim * n * math.pi / 30, 1)); say("   hub motor:", o); return o

# ================================================================ 3  connection box. EUR: lean box of more_watts.md, new box A (small machine, no automatic stop), new box B (automatic stop without electronics)
BOX = [("Rectifier: six Schottky diodes", 11.80, 11.80, 11.80, "needed"), ("Four capacitors, damper", 13.15, 13.15, 13.15, "needed for a steady voltage"), ("Trip board 57.5 V: thyristor and 1 ohm", 24.46, 24.46, 24.46, "needed: protects the battery"), ("Fuse and holder", 23.35, 23.35, 23.35, "needed: cable can short"),
       ("Surge arrester; new: two varistors", 40., 5., 5., "ESTIMATE; pull the plug in a thunderstorm"), ("Controller", 25., 0., 0., "not needed"), ("Three heat switches in the coils", 10.5, 0., 10.5, "B only"), ("Holding magnet, spring; new: plate that turns the jet away", 25., 0., 30., "B only, ESTIMATE"), ("12 V battery", 30., 0., 0., "not needed"),
       ("Relief valve 1.3 bar", 20., 20., 20., "needed behind a ram, not for a wheel"), ("Steel cabinet; new: plastic box IP65", 45., 22., 22., "ESTIMATE"), ("Metal sheet, glands; lamp left out", 25., 20., 20., "sheet carries the 1 ohm resistor outside the box"), ("Small box, cable ends, Y cable", 69., 40., 40., "12 + 3 + 25 EUR, ESTIMATE; 30 A cable seen at 7.95 EUR"), ("Cable 25 m, 2 x 10 mm2; new: 2 x 6 mm2", 150., 89., 89., "1.78 EUR a meter, shop page"), ("Small roof, earth rod; new: cover", 95., 15., 15., "plastic box below 60 V; ask the electrician")]
box = lambda k, wheel=False: sum(b[k] for b in BOX) - (20. if wheel else 0.) - (30. if wheel and k == 3 else 0.); OWN = dict(old=5., A=.5, B=2.); THICK = 61.      # W the box needs itself: 5 as in version 1; trip board; holding magnet, ESTIMATE. THICK: 10 mm2 cable above 104 W. The wheel stops with its own flap, which is in its water part
CABLE6, CABLE10 = .0175 * 50 / 6, .0175 * 50 / 10                                        # ohm. The house model already holds the loss of version 1: 5.1 A through 10 mm2 at 100 W
def to_house(r, thick=False): w = r["dc"]; return w - max((CABLE10 if thick else CABLE6) * r["amps"] ** 2 - CABLE10 * 5.1 ** 2 * w / 100, 0.)
COIL_MAX, RESIN = 65., 85.                                                               # C: limit of version 1; resin L with hardener GL 2 softens above 85 C (data sheet, version 1)
def nobody_stops(mc, shaft, fr, mode, Ta=35., amps=False):
    """The water keeps running and nobody comes. trip: trip board fired, 1 ohm across the rectifier. short: the three wires touch each other. open: plug pulled. Hottest turn of the coils when everything is steady, 35 C air."""
    Tc, Tm = 60., 45.; n = np.linspace(20, fr * .999, 1500); w = n * math.pi / 30; other = S.TB(800) * w + np.interp(n, [0, 400, 800, 1200, 1750], [0] + [S.ME["windage_W"][k] for k in ("400", "800", "1200", "1750")]); have = 4 * shaft * n / fr * (1 - n / fr); eddy = mc["eddy"] * (n / 1000) ** 2
    for _ in range(40):
        R = mc["R"] * (1 + .00393 * (Tc - 20)); E = mc["ke"] * S.BR_T(Tm) * w; X = mc["p"] * w * mc["L"]; ext = 0 * w
        if mode == "short": cu = 1.5 * E ** 2 * R / (R ** 2 + X ** 2)
        elif mode == "open": cu = 0 * w
        else:
            q = np.minimum(X / R, S.MP["q"][-1]); lo, hi = 0 * w, 0 * w + 60.; arg = lambda i: np.stack([np.clip((1.5 + i + 2 * (.545 + .011 * i)) / (math.sqrt(3) * E), .05, 1.), q], -1)
            for _ in range(30): i = (lo + hi) / 2; g = np.maximum(0, S.f_i(arg(i))) * E / R; lo, hi = np.where(g >= i, i, lo), np.where(g < i, i, hi)
            cu = 3 * (np.maximum(0, S.f_r(arg(i))) * E / R) ** 2 * R; ext = (1.5 + i) * i + 2 * (.545 + .011 * i) * i
        need = cu + ext + eddy + other; c = np.flatnonzero((have[:-1] >= need[:-1]) & (have[1:] < need[1:])); j = int(c[0]) + 1 if c.size else 0; t = W.heat(cu[j] + eddy[j], other[j], n[j], Ta)
        if abs(t["mean"] - Tc) < .05: break
        Tc, Tm = (Tc + t["mean"]) / 2, t["magnet"]
    return round(float(E[j] / math.hypot(R, X[j]) / math.sqrt(2)), 1) if amps else round(t["hot"])       # amps: effective current in one shorted wire once the machine is braked
SEEN = {}
def box_class(mc, shaft, fr):
    key = mc["turns"], round(shaft, 1), round(fr); t = SEEN[key] = SEEN.get(key) or {m: nobody_stops(mc, shaft, fr, m) for m in ("trip", "short", "open")}; return ("A" if t["trip"] <= COIL_MAX and t["short"] <= RESIN else "B"), t

# ================================================================ 4  several rams, one block, one lid
def question_4():
    say("\n4  SHARING PARTS BETWEEN RAMS"); peak = PEAK; lid = {l["thickness_mm"]: l for l in LID["lids"]}[15.]; f = lid["bolt_n_per_bar"]; T = [dict(what="one lid for two chambers, the shared M16 rods carry both", swing_mpa=round(2 * f * peak / 157, 1), limit=20.2, times_safe=round(20.2 * 157 / (2 * f * peak), 2), needed=1.35), dict(what="the same with M20 rods", swing_mpa=round(2 * f * peak / 245, 1), limit=20.2, times_safe=round(20.2 * 245 / (2 * f * peak), 2), needed=1.35)]
    for l in LID["lids"]: T.append(dict(what=f"lid {l['thickness_mm']:g} mm", swing_mpa=round(l["stress_mpa_per_bar"] * peak, 1), limit=50., times_safe=round(50 / (l["stress_mpa_per_bar"] * peak), 2), needed=1.35))
    for t in (15., 10., 8.): a, c = 130., 97.; load = STALL * .1 * math.pi * c * c; m = load / 4 / math.pi * (1.3 * math.log(a / c) + 1 - .7 * c * c / 4 / a / a); T.append(dict(what=f"top plate of the air vessel {t:g} mm, outlet shut, valve stuck, {STALL:g} bar, held by its rods", swing_mpa=round(6 * m / t / t, 1), limit=156.7, times_safe=round(156.7 * t * t / 6 / m, 2), needed=1.35))
    [say("  ", x) for x in T]
    w = dict(one_block_kg=2 * BLOCK, one_block=f"two blocks of {BLOCK:g} kg in one: two people cannot turn it, saves only a little concrete", one_vessel="saves about 25 EUR of pipe, needs about 20 EUR of connecting pipe, and one fault stops both rams", one_intake="already counted today: 150 EUR once, 25 EUR for every module"); return dict(strength=T, words=w)

# ================================================================ 5  money
GEN_RAM, GEN_WHEEL = 1759. - sum(b[1] for b in W.BOX), 672.31   # EUR, goods, tools and shipping of version 1 without box; the wheel needs no nozzles and hoses
GOODS = dict(asa_2_spools_at_18_99=-36.99, no_coil_sensors=-3., thinner_cable_to_the_box=-8.); FITTINGS = dict(today=90.5, one_nozzle=28.6 + 8, two_nozzles_no_ball_valves=68.6 + 16)       # new: 32 mm hoses, 8 EUR more for each nozzle, ESTIMATE
RAM = dict(couplers=-22.98, gauge=-10., valve_at_the_generator=-20., second_layer_of_starter_magnets=22.98); INLET, HEADER, COOL = 150., 25., 58.; PIPE_M, COUPLER = dict(first_design=12.71, parts_list=15.83), 7.66       # EUR; pipe for each meter, PN 10 and PN 16
WHEEL = dict(inlet=150., pipe=110., asa=125., shaft_bearings=90., belt=80., flap=90., bolts=45.); SLOW = 1394.
SHARE_WHEEL = lambda h, q, eff=.396: eff * G * q * (.94 * h - .2) * .95; SHARE_SLOW = lambda h, q, eff=.70: 117.4 / 20 / 9.81 * G * h * q * eff / .70       # W on the generator shaft: low_drop.py, ram_and_wheel.py
M24, M22 = machine(24), machine(22); FREE_W = dict(wheel=1730., slow=1779.)
def pack(eur, w, own, upkeep): k = gain(w + (5. - own) / .92); left = .33 * k - upkeep; return dict(eur=round(eur), watts=round(w, 1), own_use_w=own, kwh_a=round(k), eur_per_yearly_kwh=round(eur / k, 2), payback_y=round(eur / left) if left > 0 else None)
def limit(eur, r, own, upkeep, most=200.):
    """Below 104 W the coils need no cooling. Above it: cooled coils, thicker cable, 200 W at most, as in e6."""
    o = [pack(eur, min(to_house(r), 104.), own, upkeep)]
    if r["dc"] > 104. and most > 104.: o.append(pack(eur + COOL + THICK, min(to_house(r, True), most), own, upkeep))
    return min(o, key=lambda m: m["eur_per_yearly_kwh"])
def site(h, q):
    d = {x["drop_m"]: x for x in E5["drops"]}[h]; n = max(1, round(q / d["stream_l_s"][1])); each = knob(q / n) if h == 2. else d["delivers_l_s"][1] * min(1., q / n / d["stream_l_s"][1]); return n, n * each, n * d["delivers_l_s"][1] * min(1., q / n / d["stream_l_s"][1]), d["pipe_m"]
def ram(h, q, do=("curve", "knob", "box", "goods", "module"), full=False, eta=RUNNER, price="first_design"):
    """do: which changes are made. Without any change: the numbers of e6. price: see MODULE, or a pair of numbers."""
    first, more = MODULE.get(price) if isinstance(price, str) else price
    n, best_q, plain_q, pipe = site(h, q); q_ = best_q if "knob" in do else plain_q; up = 40 + 12 * n; noz = (1 if q_ <= 1.1 else 2) if "goods" in do else 2; hd = net(9.8, q_, noz, "goods" in do); mc = M22 if "goods" in do else M24
    r = run(mc, eta * q_ * G * hd, free(hd)) if "curve" in do else None; top = net(9.8, best_q, 1 if best_q <= 1.1 else 2, True); cls, heat = box_class(M22, eta * best_q * G * top, free(top)); own = OWN[cls] if "box" in do else 5.
    eur_box = box("AB".index(cls) + 2) if "box" in do else box(1); eur_gen = GEN_RAM + (sum(GOODS.values()) + FITTINGS["one_nozzle" if noz == 1 else "two_nozzles_no_ball_valves"] - FITTINGS["today"] if "goods" in do else 0.); eur_ram = first + (n - 1) * more
    if "module" in do:                                             # a higher drop needs a longer pipe. The module of today is counted as its parts list says, with one safety valve on every module set to 1.3 bar: so the one at the generator is left out. From 3 m on the starter magnet needs a second layer
        now = price == "parts_list"; eur_ram += (0. if now else n * RAM["couplers"]) + (n - 1) * RAM["gauge"] + n * (max(0., pipe - 5.) * PIPE_M.get(price if isinstance(price, str) else "", 12.71) + math.ceil(max(0., pipe - 5.) / (1. if now else 2.) - .11) * COUPLER + (RAM["second_layer_of_starter_magnets"] if now and h > 2.5 else 0.)); eur_gen += RAM["valve_at_the_generator"] if now else 0.
    eur = eur_box + eur_gen + eur_ram + INLET + n * HEADER
    if r is None: w = float(np.interp(q_, [0, .25, .85, 1.46, 2.10], [0, 0, 40, 70, 100])) if q_ <= 2.1 else 100 + (q_ - 2.1) * 46.; m = min((pack(eur, min(w, 104.), own, up), pack(eur + COOL, min(w, 200.), own, up)), key=lambda x: x["eur_per_yearly_kwh"])
    else: m = limit(eur, r, own, up)
    if full: m.update(modules=n, to_nozzles_l_s=round(q_, 3), nozzles=noz, box=cls, coil_c_if_nobody_stops=heat, worst_open_v=round(v_open(mc, free(RELIEF - .5)), 1), volts=round(r["volts"], 1), amps=round(r["amps"], 1), eur_parts=dict(generator=round(eur_gen), box=round(eur_box), rams=round(eur_ram), intake_and_pipes=round(INLET + n * HEADER)))
    return m
def wheel(h, q, new=True, cut=False, slow=False, eff=None, full=False):
    """cut: built narrower for this water, with a thinner pipe. slow: filled from above, 1.5 m, only for 2 m of drop."""
    shaft = SHARE_SLOW(h, q, eff or .70) if slow else SHARE_WHEEL(h, q, eff or .396); fr = FREE_W["slow" if slow else "wheel"]
    if not new: water = SLOW if slow else sum(WHEEL.values()); return min((pack(GEN_WHEEL + box(1) - 45 + water + c, min((.51 if slow else .27) * G * h * q, l), 5., 40) for c, l in ((0, 104.), (COOL, 104. if slow else 200.))), key=lambda x: x["eur_per_yearly_kwh"])
    cls, heat = box_class(M24, min(shaft, 240.), fr); p = dict(WHEEL, asa=95.); water = SLOW - 36. if slow else None
    if cut and q < 18: p.update(asa=19. * math.ceil(2 + 3 * q / 19), pipe=48. if q <= 6 else 75.)
    if cls == "A": p.update(flap=30.)
    eur = GEN_WHEEL + sum(GOODS.values()) + box("AB".index(cls) + 2, True) + (water or sum(p.values())); m = limit(eur, run(M24, shaft, fr), OWN[cls], 40, 104. if slow else 200.)
    if full: m.update(box=cls, coil_c_if_nobody_stops=heat, worst_open_v=round(v_open(M24, fr), 1))
    return m
GOAL = [(2., 6., 8.7), (2., 12., 6.0), (4., 6., 4.0)]; NAMES = dict(curve="generator read from its own model, not from the line in e6 (no change to the machine)", knob="magnet knob set so that the ram takes all the water", box="box without electronics", goods="simpler generator parts: one nozzle up to 1.1 L/s, wider hose, no ball valves", module="module bought as in its list; the longer pipe above 2 m of drop is now counted")
def money():
    say("\n5  MONEY"); grid, steps = [], []
    for h in (2., 3., 4.):
        for q in (6., 12., 19.):
            o = dict(drop_m=h, stream_l_s=q, ram_today=ram(h, q, ()), ram_new=ram(h, q, full=True), ram_today_parts_list=ram(h, q, (), price="parts_list"), ram_new_parts_list=ram(h, q, full=True, price="parts_list"), wheel_today=wheel(h, q, False), wheel_new=wheel(h, q, full=True), wheel_cut_to_size=wheel(h, q, cut=True, full=True))
            if h == 2.: o.update(slow_wheel_today=wheel(h, q, False, slow=True), slow_wheel_new=wheel(h, q, slow=True, full=True), slow_wheel_cautious=wheel(h, q, slow=True, eff=.55))
            grid.append(o); say(f"{h:g} m {q:g} L/s | " + " | ".join(f"{k}: {v['eur']} EUR {v['watts']} W {v['eur_per_yearly_kwh']}" for k, v in o.items() if isinstance(v, dict)), "|", o["ram_new"]["box"], o["ram_new"]["coil_c_if_nobody_stops"], o["wheel_new"]["box"], o["wheel_new"]["coil_c_if_nobody_stops"])
    chk = [(ram(e["drop_m"], e["stream_l_s"], (), price=(E6["first_module_eur"], E6["further_module_eur"]))["eur_per_yearly_kwh"], e["ram"]["eur_per_yearly_kwh"], o["wheel_today"]["eur_per_yearly_kwh"], e["wheel"]["eur_per_yearly_kwh"]) for o, e in zip(grid, E6["same_water"])]; say("check against e6_money.json, ram here / e6, wheel here / e6:", chk)
    for h, q, goal in GOAL:
        done, last, L = [], ram(h, q, ()), []; L.append(dict(step="today", **last))
        for k in NAMES: done.append(k); m = ram(h, q, tuple(done)); L.append(dict(step=NAMES[k], saves_eur_per_kwh=round(last["eur_per_yearly_kwh"] - m["eur_per_yearly_kwh"], 2), without_it=ram(h, q, tuple(x for x in NAMES if x != k))["eur_per_yearly_kwh"], **m)); last = m
        steps.append(dict(drop_m=h, stream_l_s=q, goal=goal, steps=L)); say(f"\n{h:g} m, {q:g} L/s, goal {goal}"); [say(f"   {x['eur']:5d} EUR {x['watts']:6.1f} W {x['kwh_a']:4d} kWh {x['eur_per_yearly_kwh']:6.2f} | saves {x.get('saves_eur_per_kwh', 0):5.2f} | all but this one {x.get('without_it', 0):5.2f} | {x['step']}") for x in L]
    return dict(grid=grid, check_against_e6=chk, steps=steps)

# ================================================================ 6  random draws: common prices, prices of the water part, water through the ram, nozzle wheel, water wheel
def dice(N=20000):
    say("\n6  RANDOM DRAWS"); rng = np.random.default_rng(5); X = np.linspace(10, 330, 65); T = []; gx = np.linspace(4, 215, 60); gy = np.array([gain(x) for x in gx]); kwh = lambda w, own: np.interp(w + (5 - own) / .92, gx, gy)
    def curve(mc, fr): y = [run(mc, x, fr) for x in X]; return np.array([to_house(r) if r else 0. for r in y]), np.array([to_house(r, True) if r else 0. for r in y])
    cr, cw, cs = curve(M22, free(9.05)), curve(M24, 1730.), curve(M24, 1779.)
    for h, q, goal in GOAL + [(2., 19., None), (3., 6., None), (3., 12., None)]:
        n, best_q, _, _ = site(h, q); d = {x["drop_m"]: x for x in E5["drops"]}[h]["delivers_l_s"]; R, C_, Z = ram(h, q, full=True), wheel(h, q, cut=True, full=True), wheel(h, q, slow=True, full=True) if h == 2. else None; price, own1, own2, own3 = (rng.uniform(.85, 1.25, N) for _ in range(4)); run_q = best_q * rng.triangular(d[0], d[1], d[2], N) / d[1]; eta = rng.triangular(.60, .65, .70, N); ew = rng.triangular(.31, .396, .50, N); es = rng.triangular(.55, .70, .80, N)
        L_ = ram(h, q, full=True, price="parts_list")
        def cost(m, water_eur, own): cool = m["watts"] > 104.; k = kwh(np.minimum(np.interp(m["shaft"], X, m["curve"][int(cool)]), 200. if cool else 104.), m["own_use_w"]); return ((m["eur"] - water_eur) * price + water_eur * own) / k
        hd = net(9.8, best_q, R["nozzles"], True); a = cost(dict(R, shaft=eta * run_q * G * hd, curve=cr), R["eur_parts"]["rams"] + n * HEADER, own1); a2 = cost(dict(L_, shaft=eta * run_q * G * hd, curve=cr), L_["eur_parts"]["rams"] + n * HEADER, own1); wc = C_["eur"] - GEN_WHEEL - sum(GOODS.values()) - box("AB".index(C_["box"]) + 2, True); b = cost(dict(C_, shaft=SHARE_WHEEL(h, q, ew), curve=cw), wc, own2); o = dict(drop_m=h, stream_l_s=q, goal=goal)
        P = lambda v: [round(float(x), 1) for x in np.percentile(v, (5, 50, 95))]; o.update(ram=P(a), wheel_cut_to_size=P(b), ram_parts_list=P(a2), ram_meets_goal_pct=round(100 * float(np.mean(a < goal))) if goal else None, ram_cheaper_than_wheel_pct=round(100 * float(np.mean(a < b))), parts_list_meets_goal_pct=round(100 * float(np.mean(a2 < goal))) if goal else None, parts_list_cheaper_than_wheel_pct=round(100 * float(np.mean(a2 < b))))
        if Z: c = cost(dict(Z, shaft=SHARE_SLOW(h, np.minimum(q, 11.), es), curve=cs), SLOW, own3); o.update(slow_wheel=P(c), ram_cheaper_than_slow_wheel_pct=round(100 * float(np.mean(a < c))))
        T.append(o); say("  ", o)
    return T
def ties():
    """What decides between ram and wheel: efficiency of the nozzle wheel or of the water wheel at which both cost the same, and small things that could tip the balance."""
    say("\n   WHAT TIPS THE BALANCE"); T = []; val = lambda m: m["eur_per_yearly_kwh"]
    for h, q, goal in GOAL:
        a, b = ram(h, q), wheel(h, q, cut=True); up = [(e, val(ram(h, q, eta=float(e)))) for e in np.arange(.50, .96, .01)]; wh = [(e, val(wheel(h, q, cut=True, eff=float(e)))) for e in np.arange(.24, .62, .01)]; tools = lambda m, eur: round((m["eur"] - eur) / m["kwh_a"], 2)
        n = site(h, q)[0]; first = MODULE["first_design"][0]; afford = lambda m, v: round(first + (v * m["kwh_a"] - m["eur"]) / n)       # EUR, average for one module before the small savings
        T.append(dict(drop_m=h, stream_l_s=q, goal=goal, ram=val(a), ram_parts_list=val(ram(h, q, price="parts_list")), wheel_cut_to_size=val(b), nozzle_wheel_efficiency_for_a_tie=next((round(float(e), 2) for e, v in up if v <= val(b)), None), nozzle_wheel_efficiency_for_the_goal=next((round(float(e), 2) for e, v in up if v <= goal), None), water_wheel_efficiency_for_a_tie=next((round(float(e), 2) for e, v in wh if v <= val(a)), None), ram_with_printed_turgo_wheel=val(ram(h, q, eta=RUNNER * TURGO)), a_module_may_cost_for_a_tie=afford(a, val(b)), a_module_may_cost_for_the_goal=afford(a, goal), parts_list_turgo_and_own_tools=tools(ram(h, q, eta=RUNNER * TURGO, price="parts_list"), OWN_TOOLS), own_tools_ram=tools(a, OWN_TOOLS), own_tools_wheel=tools(b, OWN_TOOLS), ram_loses_10_pct_of_the_year=round(a["eur"] / a["kwh_a"] / .9, 2))); say("  ", T[-1])
    return T
TURGO, OWN_TOOLS = float(np.mean(W.SURAT["Turgo", 1]) / np.mean(W.SURAT["Pelton", 1])), 64.      # printed Turgo against printed Pelton wheel, one jet, same rig [MEASURED by others]; drills, taps, reamer, straightedge

# ================================================================ 7  picture
def draw(d):
    import charts as C
    plt = C.plt; f = plt.figure(figsize=(12.6, 6.0), dpi=130); f.text(.02, .94, "Both machines get much cheaper, but the wheel stays ahead of the ram", fontsize=16, weight="bold"); f.text(.02, .893, "EUR for each kWh the house gains per year, less is better. Simulation and estimated prices, nothing was built", fontsize=11, color=C.MUT); GREEN = "#00a884"
    ROWS = [("Ram, module of\nthe first design", C.BLUE, "ram_today", "ram_new"), ("Ram, stronger\nmodule of today", C.BLUE, "ram_today_parts_list", "ram_new_parts_list"), ("Wheel of step 7", C.ORANGE, "wheel_today", "wheel_cut_to_size"), ("Slow wheel,\nuntested", GREEN, "slow_wheel_today", "slow_wheel_new")]
    for i, (h, q, goal) in enumerate(GOAL):
        o = next(x for x in d["money"]["grid"] if x["drop_m"] == h and x["stream_l_s"] == q); a = f.add_axes([.125 + .295 * i, .11, .27, .62])
        for k, (n, c, t, new) in enumerate(ROWS):
            if t not in o: a.text(18., -k, "fits 2 m of drop only", va="center", fontsize=10, color=C.MUT); continue
            for dy, key, al in ((.19, t, .35), (-.19, new, 1.)): v = o[key]["eur_per_yearly_kwh"]; a.barh(-k + dy, v, .34, color=c, alpha=al); a.text(24.2, -k + dy, f"{v:.1f} EUR, {o[key]['watts']:.0f} W", va="center", fontsize=10, color=C.INK, weight="bold" if al == 1. else "normal")
        a.plot([goal, goal], [-3.45, .5], color=C.INK, lw=1.2, ls=(0, (4, 3))); a.text(goal, .56, f"goal {goal:g}", fontsize=10, color=C.INK, va="bottom", ha="center"); a.set_yticks([-k for k in range(4)], [r[0] for r in ROWS] if i == 0 else [""] * 4, color=C.INK, fontsize=10.5); a.set(xticks=(0, 5, 10, 15, 20), xlim=(0, 38), ylim=(-3.5, .9)); a.set_title(f"{h:g} m of drop, {q:g} L/s", loc="left", fontsize=12.5, color=C.INK, pad=8)
        [a.spines[s].set_visible(False) for s in ("top", "right", "left")]; a.spines["bottom"].set_color("#b8bec6"); a.grid(axis="x", color=C.GRID, lw=1); a.set_axisbelow(True); a.tick_params(length=0); a.set_xticks([0, 5, 10, 15])
    f.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=C.MUT, alpha=al, label=t) for al, t in ((.35, "before"), (1., "with all changes"))], loc="upper left", bbox_to_anchor=(.012, .885), ncol=2, frameon=False, fontsize=11, labelcolor=C.INK, handlelength=1.2); f.savefig(H + "/cheaper.png"); plt.close(f)

if __name__ == "__main__":
    OUT["generator_at_small_flow"] = question_1(); OUT["cheaper_generator"] = question_2()
    say("\n3  BOX: lean today", round(box(1), 2), "| new A", round(box(2), 2), "| new B", round(box(3), 2), "| wheel A", round(box(2, True), 2), "| wheel B", round(box(3, True), 2)); OUT["box"] = dict(parts=[dict(part=b[0], eur_lean=b[1], eur_new_a=b[2], eur_new_b=b[3], note=b[4]) for b in BOX], sums=dict(lean=round(box(1), 2), new_a=round(box(2), 2), new_b=round(box(3), 2)), rule=f"A if the coils stay below {COIL_MAX:g} C with the trip board fired and below {RESIN:g} C with shorted wires, 35 C air, water running, nobody comes; else B")
    hd = RELIEF - .5; OUT["box"]["one_module_at_relief_pressure_c"] = {m: nobody_stops(M22, RUNNER * .6 * G * hd, free(hd), m) for m in ("trip", "short", "open")}; OUT["box"]["lasting_current_in_a_short_a"] = {n: nobody_stops(M22, RUNNER * q * G * net(9.8, q, k, True), free(net(9.8, q, k, True)), "short", amps=True) for n, q, k in (("1 module, 2 m", knob(6.), 1), ("2 modules, 2 m", 2 * knob(6.), 2), ("1 module, 4 m", site(4., 6.)[1], 2))}; OUT["box"]["blocked_nozzle_no_relief_valve_v"] = round(v_open(M22, free(17.4 - .5)), 1); say("   at relief pressure", OUT["box"]["one_module_at_relief_pressure_c"], "| lasting current in a short, A", OUT["box"]["lasting_current_in_a_short_a"], "| three quarters of the nozzle blocked, no relief valve:", OUT["box"]["blocked_nozzle_no_relief_valve_v"], "V")
    OUT["sharing"] = question_4(); OUT["money"] = money(); new = next(o for o in OUT["money"]["grid"] if o["drop_m"] == 2. and o["stream_l_s"] == 6.)["ram_new"]; new2 = next(o for o in OUT["money"]["grid"] if o["drop_m"] == 2. and o["stream_l_s"] == 6.)["ram_new_parts_list"]; OUT["hub_motor"] = dict(module_of_first_design=hub_motor(new, new["eur_parts"]["generator"]), module_of_parts_list=hub_motor(new2, new2["eur_parts"]["generator"])); OUT["random_draws"] = dice(); OUT["ties"] = ties()
    json.dump(OUT, open(H + "/cheaper.json", "w"), indent=1); draw(OUT)
