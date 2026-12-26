"""More electricity per euro from the generator behind a ram: water-cooled coils, pressure, nozzle wheel, a lean connection box, and what happens when a nozzle is blocked.   [CALC] and [SIM], nothing was built
1 heat model and its checks   2 watts allowed by each kind of cooling   3 nozzle wheels measured by others   4 which pressure   5 the ram as a pressure source: blocked nozzle, stopping   6 box   7 systems and money, the same improvements for the wheel of step 7
Generator model of version 1, ram model of innovations/magnet_ram.py. Writes more_watts.json and more_watts.png, about 60 s."""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); V3 = H + "/../.."; V1D = V3 + "/../Magnetic-Generator"; sys.dont_write_bytecode = True; sys.path[:0] = [V3 + "/calculations", V3 + "/innovations", V1D + "/05-Simulations", V1D + "/04-Calculations", V1D + "/03-Engineering"]
import stream_map as M; S = M.S
G, RHO, NRUN = 9.81, 1000., M.NRUN                               # NRUN: free-running rpm of the 150 mm wheel per root meter, rim as fast as the jet: upper bound
SIL, SCH = (.85, 0.), (.545, .011)                               # volts per diode = a + b x amps: silicon bridge as in version 1; MBR20L100CT, data sheet curve, innovations/mosfet_rectifier.py
TA, TW, TMAX, VMIN = 35., 22., 65., 16.                          # hot day; stream water on such a day, ESTIMATE; limit of the coils; lowest voltage at which the battery input tracks
CABLE = 2 * 25 * .0175 / 10                                      # ohm: 25 m, 2 x 10 mm2

# ---------------------------------------------------------------- 1  Heat. Version 1 treats a coil as one body. Here the winding is cut into rings from the hole to the outer edge, so a cold rim can be added
NC, LEG, HC, PIN = 12, .01455, .0098, .10712 - math.pi * .01455   # coils; width and height of the winding; length of the innermost turn, m (design_params.json)
K_WIND, K_RESIN, K_FILLED = .60, .25, .65                         # W/m K: across the wires as in version 1; plain epoxy; epoxy with 1.4 parts of aluminum powder, formula of Maxwell
def rim(k, flat=True, gap=.0005):
    """W/K from the outer turn of all coils to a copper tube of 6 x 1 mm around them. flat: pressed to 8.5 mm height, else round. gap: resin and tape between them, ESTIMATE. The corners of the coils bend away from the tube."""
    h, extra = (.0085, .0002) if flat else (.006, .00064); d = gap + extra; return NC * h * k * (.01536 / d + 2 * math.sqrt(2 * LEG / d) * math.atan(.014 / math.sqrt(2 * LEG * d)))
def heat(coil_w, other_w, rpm, Ta=TA, Tw=TW, film=1., tube=0., wet=0., vent=0., kw=K_WIND, N=40, faces=True):
    """coil_w: copper and eddy heat in the coils; other_w: bearings and air drag. tube: W/K to the cooling tube. wet: W/K from the air in the housing to water outside. vent: W/K carried away by fresh air."""
    Re = S.W(max(rpm, 30)) * .01 / 1.6e-5; h = film * max(.333 * math.sqrt(Re) * .27, 6.); r = .0006 / .25 / S.A_st + .5 * .0049 / .6 / S.A_st + 1 / h / S.A_st + .5 / h / S.A_ro; g_face = 1 / r if faces else 0.; g_out = film * 8. * S.A_ho + vent
    ds = LEG / N; edge = PIN + 2 * math.pi * np.arange(N + 1) * ds; v = .5 * (edge[1:] + edge[:-1]); v = v / v.sum(); gc = NC * kw * HC * edge / ds; A, b = np.zeros((N + 1, N + 1)), np.zeros(N + 1); i = np.arange(N); gf = g_face * v
    A[i, i] += gf; A[i, N] -= gf; A[N, i] -= gf; A[N, N] += gf.sum() + g_out + wet; b[:N] = coil_w * v; b[N] = g_out * Ta + wet * Tw + other_w
    j = i[:-1]; A[j, j] += gc[1:N]; A[j + 1, j + 1] += gc[1:N]; A[j, j + 1] -= gc[1:N]; A[j + 1, j] -= gc[1:N]
    gt = 1 / (1 / tube + .5 / gc[N]) if tube else 0.; A[N - 1, N - 1] += gt; b[N - 1] += gt * Tw; T = np.linalg.solve(A, b); to_face = g_face * float(((T[:N] - T[N]) * v).sum())
    return dict(mean=float((T[:N] * v).sum()), hot=float(T[:N].max()), air=float(T[N]), magnet=float(T[N] + .5 * to_face / h / S.A_ro), to_water=float(gt * (T[N - 1] - Tw) + wet * (T[N] - Tw)), to_air=float(g_out * (T[N] - Ta)))
COOL = {"as built": {}, "housing open to fresh air": dict(vent=5.), "water over the housing": dict(wet=1.25), "round tube, plain resin": dict(tube=rim(K_RESIN, False, .001)), "flat tube, plain resin": dict(tube=rim(K_RESIN)), "flat tube, filled resin": dict(tube=rim(K_FILLED))}
# vent: 4 to 5 L/s of air, ESTIMATE. wet: 0.1 m2 of printed wall, 6 mm, water outside, 20 W/m2 K inside
TUBE = COOL["flat tube, filled resin"]; TUBE_BAD = dict(tube=.5 * rim(K_RESIN), film=.6, kw=.4)

def work(shaft, nr, turns=24, strands=10, vd=SCH, cool=None, floor=None, Ta=TA):
    """Best DC power when the wheel can give `shaft` watts at half of its free speed nr. Straight torque line as in version 1. floor: the battery input pulls the voltage down to this value."""
    M.wind(turns, strands); Tc, Tm, a = 50., 40., None; cool = cool or {}; lost = lambda n: (float(S.p_eddy(n)), M.losses(n) - float(S.p_eddy(n)))
    for _ in range(4):
        out = []
        for n in np.linspace(.25 * nr, .8 * nr, 56):
            S.VD = vd[0]; sh = 4 * shaft * n / nr * (1 - n / nr); v0 = float(S.v_oc(n, Tm)); vs = np.linspace(.3 * v0, .999 * v0, 90); e, o = lost(n)
            for _ in range(3): g = S.gen_at_v(n, vs, Tc, Tm); S.VD = vd[0] + vd[1] * g["i"]
            tot = g["p_dc"] + g["p_cu"] + 2 * S.VD * g["i"] + e + o; k = np.flatnonzero(tot <= sh)
            if k.size == 0 or k[0] == 0: continue
            j = k[0]; f = (sh - tot[j]) / (tot[j - 1] - tot[j]); mix = lambda y: float(y[j] + f * (y[j - 1] - y[j])); out.append((n, mix(vs), mix(g["i"]), mix(g["p_dc"]), mix(g["p_cu"]), sh))
        S.VD = .85
        if not out: return None
        c = np.array(out); ok = c[c[:, 1] >= VMIN]
        if floor is None and len(ok) == 0: return None
        a = ok[ok[:, 3].argmax()] if floor is None else np.array([np.interp(floor, c[:, 1], c[:, q]) for q in range(6)]); e, o = lost(a[0]); t = heat(a[4] + e, o, a[0], Ta, **cool); Tc, Tm = t["mean"], t["magnet"]
        if Tc > 250: break
    return dict(rpm=round(float(a[0])), volts=round(float(a[1]), 1), amps=round(float(a[2]), 1), dc_w=round(float(a[3]), 1), shaft_w=round(float(a[5]), 1), coil_heat_w=round(float(a[4]) + e, 1), hottest_turn_c=round(t["hot"], 1), coil_mean_c=round(t["mean"], 1), magnet_c=round(t["magnet"], 1), heat_to_water_w=round(t["to_water"], 1))
def most(nr, cool, strict=True, **k):
    """Largest DC power with no turn above 65 C at 35 C air. strict: also when the battery input pulls the voltage down to 16 V."""
    lo, hi = 40., 700.
    for _ in range(10): m = (lo + hi) / 2; r = work(m, nr, cool=cool, floor=VMIN if strict else None, **k); lo, hi = (m, hi) if r and r["hottest_turn_c"] <= TMAX else (lo, m)
    return work(lo, nr, cool=cool, **k)
def check_heat():
    old = S.thermal(5.6739, 1.7583, 1.398, 865, 35.); new = heat(7.4322, 1.398, 865); c = heat(30., 1.4, 865, **TUBE); one = heat(30., 0., 865, tube=1e9, faces=False, N=400)
    a = PIN / 2 / math.pi; e = a + LEG; q = 30. / (NC * HC * math.pi * (e * e - a * a)); ring = q / 4 / K_WIND * (e * e - a * a) - q * a * a / 2 / K_WIND * math.log(e / a)      # ring with heat made inside, cold outside, no heat through the inner face: exact
    b = work(.65 * 2.1 * G * 8.8, NRUN * math.sqrt(8.8), vd=SIL); mx = lambda km, kd, f: km * (kd + 2 * km + 2 * f * (kd - km)) / (kd + 2 * km - f * (kd - km)); Re = S.W(1260) * .2 ** 2 / 1.6e-5
    return dict(version_1_at_100_w=dict(version_1_c=round(old[0], 1), here_c=round(new["mean"], 1)), whole_machine=dict(here=b, version_1=dict(rpm=865, volts=19.8, dc_w=100, coil_c=57)), heat_in_minus_out_w=round(31.4 - c["to_water"] - c["to_air"], 6), cold_rim_only=dict(here_k=round(one["hot"] - TW, 2), exact_k=round(ring, 2)),
                filled_rubber_16_percent_aluminum=dict(measured=.3288, formula=round(mx(.216, 204.2, .16), 3)), resin_with_140_parts_powder=round(mx(.25, 200., 1.4 / 2.7 / (1.4 / 2.7 + 1 / 1.1)), 2),
                stellenbosch_generator_2001=dict(measured_w_m2k=round(383 / 23.3 / (2 * math.pi * (.2 ** 2 - .11 ** 2))), our_formula_w_m2k=round(.333 * math.sqrt(Re) * .027 / .2), note="ironless stator, 0.4 m, 1,260 rpm, fresh air through the machine, 383 W, 23.3 K; inner radius 0.11 m is an ESTIMATE"))

def tube_eddy(rpm=1000.):
    """Heat made by the turning magnets in the copper tube itself, upper bound: the whole 8.5 mm height faces the field."""
    import make_params as P; from afpm_core import b_field
    g = P.geom(turns=24, strands=10); th = np.linspace(0, math.pi / 4, 33)[:-1]; r = 106.5; z = (g.gap_mm + 2 * g.mag_h) / 2; B = b_field(g, np.stack([r * np.cos(th), r * np.sin(th), np.full(32, z)], -1)); b = float(np.sqrt((B ** 2).sum(1).mean()))
    return dict(field_mt=round(b * 1e3, 1), tube_heat_w=round((8 * rpm / 60 * 2 * math.pi * b * .0085) ** 2 / 12 / 1.75e-8 * 1.57e-5, 3))
def bench():
    """The first test: one cast coil with its piece of tube, wrapped in foam, 2 W of direct current. Hottest turn above the water, K."""
    return {n: round(heat(24., 0., 30, faces=False, **c)["hot"] - TW) for n, c in (("filled_resin", TUBE), ("as_bad_as_plain_resin", COOL["flat tube, plain resin"]), ("poor_tube", dict(tube=.5 * rim(K_RESIN), kw=.4)))}

# ---------------------------------------------------------------- 3  Nozzle wheels with printed PLA buckets, 100 mm, 10 m, 80 tests (Lakdawala 2025, table 6): only straight jets (90 degrees)
SURAT = {("Pelton", 1): (.6285, .6765, .6455, .6565, .6515, .6655), ("Pelton", 2): (.6755, .6795, .6815, .6835, .6925), ("Turgo", 1): (.6855, .6695, .6915, .6735, .6715), ("Turgo", 2): (.7165, .7015, .6905, .7055, .7125)}
ETA = round(float(np.mean(SURAT["Pelton", 2])), 2); CV2 = .945    # what we plan with; jet power / head power for a nozzle of 0.972
WHEELS = [dict(wheel="Printed Pelton, 100 mm, 10 m, two jets", eff=ETA), dict(wheel="Printed Turgo, same rig", eff=round(float(np.mean(SURAT["Turgo", 2])), 2)), dict(wheel="Bought Harris Pelton, 100 mm, 13 to 28 m", eff=round(.73 * CV2, 2), usd=383), dict(wheel="Plastic Turgo, 131 mm", eff=round(.81 * CV2, 2), usd=425), dict(wheel="Plastic Turgo, 169 mm", eff=round(.85 * CV2, 2), usd=425)]      # 425 USD: a plastic Turgo wheel in a shop, not the tested one

# ---------------------------------------------------------------- 4 and 5  The ram
def ram_job(a):
    import magnet_ram as R, ram_valves as V
    kind = a[0]
    if kind == "eff": b = R.tune(("many", None, a[2], dict(R.BASE, spread=.15, h=a[1], H=a[3] * .94))); return None if b is None else (b["eff"], b["peak_m"], b["low_m"], b["drive_l_s"])
    if kind == "hold": return R.tune(("many", 2.1, None, dict(R.BASE, spread=.15)))["hold_n"]
    if kind == "curve": return max(R.ram(R.LEN, R.PIPE["d"], R.PIPE["wall"], R.PVC, R.SUP, a[1], **R.variant("many", a[2], {}), spread=.15, T=60., **R.BASE)["delivered_l_s"], 0.)
    v = R.variant("many", a[2], {}); s = 1 + .15 * np.linspace(-1, 1, 10); W = v["weight"] / 10 * s; W[:a[1]] = 1e5      # these discs are held open by the arm
    r = V._run(R.LEN, R.PIPE["d"], R.SUP, 9.8, V.wave_speed(R.PIPE["d"], R.PIPE["wall"], R.PVC), .015, .2, 1., .55 * math.pi * v["disc"], math.pi * v["disc"] ** 2 / 4, v["S"], v["m"], W, v["magnet"] / 10 * s, .005, 1.5, R.BACK, 0., -3., 60., 60, 10, 0); return dict(discs_held_open=a[1], delivered_l_s=round(r[1] * 1e3, 2), water_through_the_ram_l_s=round((r[0] + r[1]) * 1e3, 1), highest_pressure_m=round(r[3], 1))
HEADS = (6., 8., 9.8, 11.5, 13., 15., 20.); DRIVES = (14., 15., 16., 17., 18.); SITES = ((2., 16.), (3., 16.), (4., 16.)); CURVE = (4., 6., 8., 9., 10., 11., 12., 13., 14., 15., 17., 20., 23., 26., 30., 35., 40., 45., 50., 60.)
def nozzle_head(h, q): return h - .5 - .5 * (q / 2.1) ** 2        # m left in front of the nozzles: 0.5 for the height, 0.5 for the hoses at 2.1 L/s, as in the first ram study
def v_worst(turns, net): return float(M.v_worst(turns, net))
def behind_ram(h, eff, drop, water, turns, eta, cool, hoses=1., d=.150, vd=SCH, **k):
    """hoses: they are chosen for this many times 2.1 L/s. d: pitch circle of the nozzle wheel."""
    q = water * drop * .94 * eff / h; net = nozzle_head(h, q / hoses); nr = NRUN * math.sqrt(net) * .150 / d; r = work(eta * RHO * G * q * net / 1000, nr, turns, 10, vd, cool, **k)
    return r and dict(delivery_m=h, ram_eff=round(eff, 3), to_the_nozzles_l_s=round(q, 2), nozzle_head_m=round(net, 1), free_rpm=round(nr), worst_open_v=round(v_worst(turns, net * (.150 / d) ** 2), 1), turns=turns, **r)
def meet(curve, share, q0=2.1, net0=8.8):
    """Pressure at which the ram delivers what the open part of the nozzles lets through. q0, net0: flow and pressure for which the nozzles were made."""
    f = lambda h: float(np.interp(h, *curve)) - q0 * share * math.sqrt(max(h - .5, 0) / (net0 + .5 * (q0 * share / 2.1) ** 2)); lo, hi = 2., 60.
    for _ in range(50): m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) > 1e-6 else (lo, m)
    return lo
def blocked(curve, turns, q0=2.1, net0=8.8, relief=None):
    """relief: valve that keeps the pressure at this value, m."""
    T = []
    for share in (1., .75, .5, .25, 0.):
        h = min(meet(curve, share, q0, net0), relief or 99.); net = max(h - .5, 0.); T.append(dict(open_share_of_the_nozzles=share, pressure_m=round(h, 1), free_rpm=round(NRUN * math.sqrt(net)), worst_open_v=round(v_worst(turns, net), 1)))      # net: without loss in the hoses, upper bound
    return T
def deflector(q=1.05e-3, net=8.8): v = .97 * math.sqrt(2 * G * net); return dict(jet_push_n=round(RHO * q * v, 1), push_when_turned_by_90_deg_n=round(RHO * q * v * math.sqrt(2), 1))

# ---------------------------------------------------------------- 6  Connection box: part, EUR in version 1, EUR lean, note
BOX = [("Rectifier: six Schottky diodes MBR20L100CT", 11.50, 11.80, "from the rectifier study"), ("Four capacitors, damper", 13.15, 13.15, "keep"), ("Trip board 57.5 V: thyristor, 1 ohm, small parts", 24.46, 24.46, "keep: second barrier for the battery"),
       ("Fuse and holder", 38.30, 23.35, "keep, no spare fuse"), ("DC isolator", 53.07, 0., "stop the ram, then pull the solar plug"), ("Surge arrester", 40., 40., "keep"),
       ("Controller", 150.95, 25., "small board with relays, ESTIMATE; no longer a barrier"), ("Three heat switches, wired in series", 0., 10.5, "new, 3.49 EUR each, search result only"), ("Holding magnet and spring at the arm of the ram", 0., 25., "new, ESTIMATE: no current = ram stops"),
       ("24 V supply in the house, two batteries", 81.65, 30., "one 12 V battery charged by the generator, ESTIMATE"), ("Two motor valves with fittings", 153.40, 0., "wrong behind a ram"), ("Relief valve", 0., 20., "new and necessary, ESTIMATE"),
       ("Steel cabinet, IP66", 90.75, 45., "300 x 200 x 120 mm, search result only"), ("Metal sheet, glands, lamp", 25., 25., "keep"), ("Small box, short cable ends, Y cable", 69., 69., "keep"), ("Cable, 25 m", 150., 150., "2 x 10 mm2 at 2.99 EUR per meter, no signal cable"), ("Small roof, earth rod", 95., 95., "keep")]
COOLING = {"copper tube 6 x 1 mm, 1 m (search result only)": 7., "aluminum powder, 250 g": 11.09, "strainer, hose, fittings (ESTIMATE)": 15.}; STRONG = 25.      # EUR: nozzles of 14 mm, hoses of 32 mm, fuse 16 A for more than 130 W, ESTIMATE

def money(eur, r, upkeep, eta=None):
    """Cable: only the loss beyond the share that version 1 already has at 100 W and 5.1 A."""
    import magnet_ram as R; w = r["dc_w"]; w -= CABLE * max(r["amps"] ** 2 - 5.1 ** 2 * w / 100, 0); return R.money(eur, w, upkeep)
def held(r, nr, cool, turns, vd):
    """The same machine, but not above the power at which the coils stay below 65 C on a hot day even if the battery input pulls the voltage to 16 V."""
    top = most(nr, cool, True, turns=turns, vd=vd); return dict(r, limit_w=top["dc_w"], limited=False) if r["dc_w"] <= top["dc_w"] else dict(r, **top, limit_w=top["dc_w"], limited=True)
def ram_set(name, h, eff, drop, water, turns, eta, cool, vd, eur, upkeep, wide=False):
    q = water * drop * .94 * eff / h; hoses = max(1., q / 2.1) if wide else 1.; r = behind_ram(h, eff, drop, water, turns, eta, cool, hoses, vd=vd); r = held(r, r["free_rpm"], cool, turns, vd); m = money(eur, r, upkeep); print("  ", name, r, m); return dict(name=name, drop_m=drop, stream_l_s=water, **r, money=m)
def wheel_set(name, shaft, drop, water, cool, vd, eur, upkeep):
    nr = NRUN * math.sqrt(8.8); r = held(work(shaft, nr, 24, 10, vd, cool), nr, cool, 24, vd); m = money(eur, r, upkeep); print("  ", name, r, m); return dict(name=name, drop_m=drop, stream_l_s=water, **r, money=m)

def draw(d):
    import charts as C; plt = C.plt; f, a = C.frame("Cold water in the coil doubles what one generator can give", "Nothing was built. All values are calculated. Bars below: gray = generator of version 1, blue = ram, green = wheel in the stream", [.27, .56, .28, .27], (12, 9.4)); a.set_title("Watts one generator can give\nbefore a coil reaches 65 °C", loc="left", fontsize=12.5, color=C.INK)
    for i, c in enumerate(d["cooling"]): w = c["limit"]["dc_w"]; a.barh(-i, w, .6, color=C.BLUE if i == 5 else C.GRAY); a.text(w + 6, -i, f"{w:.0f} W", va="center", weight="bold" if i == 5 else "normal")
    a.set_yticks([-i for i in range(6)], ["As built, closed housing", "Fresh air through the housing", "Water over the housing", "Round tube, plain resin", "Flat tube, plain resin", "Flat tube, resin with aluminum"], color=C.INK); a.set(xlim=(0, 320)); a.set_xticks([0, 100, 200, 300])
    b = f.add_axes([.66, .56, .31, .27]); b.set_title("A blocked nozzle speeds the wheel up:\nhighest voltage if the battery takes nothing", loc="left", fontsize=12.5, color=C.INK); x = [100 - 100 * r["open_share_of_the_nozzles"] for r in d["blocked"]["old_24_turns"]][:4]
    for key, col, t, dy in (("old_24_turns", C.ORANGE, "24 turns, no relief valve", 20), ("new_22_turns_with_relief_valve", C.BLUE, "22 turns, relief valve at 13 m", -7)): y = [r["worst_open_v"] for r in d["blocked"][key]][:4]; b.plot(x, y, color=col, lw=2.4, marker="o", ms=7, mec="white"); b.text(0, y[0] + dy, t, color=col, weight="bold", va="center")
    b.axhline(60, color=C.INK, lw=1.2, ls=(0, (4, 3))); b.text(0, 61, "battery limit 60 V", ha="left", va="bottom", color=C.INK, fontsize=11); b.grid(axis="y", color=C.GRID, lw=1); b.set_axisbelow(True); b.tick_params(length=0); b.set(ylim=(30, 85), xlim=(-3, 78), xlabel="part of the nozzles that is blocked, %", ylabel="volts"); b.set_xticks([0, 25, 50, 75]); [b.spines[s].set_visible(False) for s in ("top", "right", "left")]; b.spines["bottom"].set_color("#b8bec6")
    c = f.add_axes([.42, .07, .53, .36]); c.set_title("Cost for each kWh the house gains per year", loc="left", fontsize=12.5, color=C.INK); S_ = d["systems"]
    for i, s in enumerate(S_): v = s["money"]["eur_per_yearly_kwh"]; new = "today" not in s["name"]; c.barh(-i, v, .62, color=(C.BLUE if "ram" in s["name"] else "#00a884") if new else C.GRAY); c.text(v + .08, -i, f"{v:.1f} EUR, {s['money']['watts']:.0f} W", va="center")
    c.set_yticks([-i for i in range(len(S_))], [s["name"] for s in S_], color=C.INK, fontsize=11); c.set(xlim=(0, 8.4)); c.grid(axis="x", color=C.GRID, lw=1); c.set_axisbelow(True); c.tick_params(length=0); [c.spines[s].set_visible(False) for s in ("top", "right", "left")]; c.spines["bottom"].set_color("#b8bec6"); f.savefig(H + "/more_watts.png"); plt.close(f)

if __name__ == "__main__":
    import magnet_ram as R
    chk = dict(check_heat(), copper_tube_near_the_magnets=tube_eddy()); test = bench(); print("checks", json.dumps(chk), test); n0 = NRUN * math.sqrt(8.8)
    cooled = [dict(cooling=k, limit=most(n0, c), limit_without_misled_tracker_w=most(n0, c, False)["dc_w"], cooling_air_40_percent_worse_w=most(n0, dict(c, film=.6))["dc_w"]) for k, c in COOL.items()]; [print("  ", c["cooling"], c["limit"], c["limit_without_misled_tracker_w"], c["cooling_air_40_percent_worse_w"]) for c in cooled]
    old_cap = most(n0, {}, True, vd=SIL), most(n0, {}, False, vd=SIL); bad = most(n0, TUBE_BAD); print("version 1, silicon:", old_cap, "\npoor tube", bad)
    with ProcessPoolExecutor(2) as pool:
        jobs = [("eff", h, w, 2.) for h in HEADS for w in DRIVES] + [("eff", 11.5, w, d) for d, _ in SITES[1:] for w in DRIVES] + [("eff", 9.8, w, d) for d, _ in SITES[1:] for w in DRIVES]; raw = list(pool.map(ram_job, jobs)); hold = pool.submit(ram_job, ("hold",)).result()
        curve = CURVE, list(pool.map(ram_job, [("curve", h, hold) for h in CURVE])); stop = list(pool.map(ram_job, [("stop", n, hold) for n in (0, 1, 2)]))
    E = {}
    for (_, h, w, d), r in zip(jobs, raw): E.setdefault((d, h), []).append(r)
    E = {k: [r[0] for r in v if r] for k, v in E.items()}; eff = {k: float(np.mean(v)) for k, v in E.items()}
    sweep = [dict(ram_eff_low=round(min(E[2., h]), 2), ram_eff_high=round(max(E[2., h]), 2), useful_share_at_the_nozzles=round(eff[2., h] * nozzle_head(h, 16 * 1.88 * eff[2., h] / h) / h, 3), jets_mm=round(2e3 * math.sqrt(16e-3 * 1.88 * eff[2., h] / h / 2 / math.pi / .97 / math.sqrt(2 * G * nozzle_head(h, 16 * 1.88 * eff[2., h] / h))), 1), **(behind_ram(h, eff[2., h], 2., 16., 24, .65, {}, vd=SCH) or dict(delivery_m=h))) for h in HEADS]; [print("  ", x) for x in sweep]
    q11 = 16 * 1.88 * eff[2., 11.5] / 11.5; n11 = nozzle_head(11.5, q11)
    block = dict(old_24_turns=blocked(curve, 24), new_24_turns=blocked(curve, 24, q11, n11), new_22_turns=blocked(curve, 22, q11, n11), new_22_turns_with_relief_valve=blocked(curve, 22, q11, n11, 13.)); [print(k, v) for k, v in block.items()]; print("stop", stop)
    box = sum(b[1] for b in BOX), sum(b[2] for b in BOX); lean = R.GEN_EUR - box[0] + box[1]; cool_eur = sum(COOLING.values()); water = R.COST - R.GEN_EUR; print("box", box, "generator", R.GEN_EUR, lean, "water part of the ram", water)
    lean_wheel = 2205 - (box[0] - 153.40) + box[1] - 20 - 25; second = 1144.
    systems = [ram_set("1 ram, 2 m, today", 9.8, eff[2., 9.8], 2., 16., 24, .65, {}, SIL, R.COST, 60), ram_set("1 ram, 2 m, lean box, 11.5 m, no cooling", 11.5, eff[2., 11.5], 2., 16., 22, .65, {}, SCH, water + lean, 60), ram_set("1 ram, 2 m, the same with cooling", 11.5, eff[2., 11.5], 2., 16., 22, .65, TUBE, SCH, water + lean + cool_eur, 60),
               ram_set("1 ram, 3 m, today", 9.8, eff[3., 9.8], 3., 16., 24, .65, {}, SIL, R.COST, 60), ram_set("1 ram, 3 m, cooled", 11.5, eff[3., 11.5], 3., 16., 22, .65, TUBE, SCH, water + lean + cool_eur + STRONG, 60, True), ram_set("1 ram, 4 m, cooled", 11.5, eff[4., 11.5], 4., 16., 22, .65, TUBE, SCH, water + lean + cool_eur + STRONG, 60, True),
               ram_set("2 rams, 2 m, one cooled generator", 11.5, eff[2., 11.5], 2., 32., 22, .65, TUBE, SCH, water + second + lean + cool_eur + STRONG, 90, True)]
    one = 117.4; systems += [wheel_set("Wheel of step 7, 2 m, 18.9 L/s, today", one, 2., 18.9, {}, SIL, 2205, 40), wheel_set("Wheel of step 7, 2 m, 18.9 L/s, lean box", one, 2., 18.9, {}, SCH, lean_wheel, 40), wheel_set("Wheel of step 7, 2 m, 38 L/s, cooled", 2 * one, 2., 37.8, TUBE, SCH, lean_wheel + cool_eur + STRONG + 400, 40), wheel_set("Wheel of step 7, 3 m, 16 L/s, cooled", one * 16 / 12.1, 3., 16., TUBE, SCH, lean_wheel + cool_eur, 40), wheel_set("Turgo wheel with belt, 2 m, 18.9 L/s, cooled", one * 18.9 / 11.3, 2., 18.9, TUBE, SCH, lean_wheel + cool_eur + STRONG, 40)]
    two_std = R.money(2 * R.GEN_EUR + water + second, 2 * 104, 90); print("two rams with two generators of version 1", two_std)
    p_new = lambda e, w=16., x=1., c=TUBE: behind_ram(11.5, eff[2., 11.5] * x, 2., w, 22, e, c)
    def water_for_100(e):
        lo, hi = 5., 40.
        for _ in range(25): m = (lo + hi) / 2; r = p_new(e, m); lo, hi = (m, hi) if not r or r["dc_w"] < 100 else (lo, m)
        return round(hi, 1)
    runner = [dict(wheel_eff=e, dc_w_from_16_l_s=p_new(e)["dc_w"], stream_l_s_for_100_w=water_for_100(e)) for e in (.60, .65, .68, .70, .75, .80)]; [print("  ", x) for x in runner]; k = [R.gain(round(p_new(e)["dc_w"])) for e in (.65, .80)]; bought = dict(price_eur_estimate=500, extra_kwh=round(k[1] - k[0]), eur_per_extra_kwh=round(500 / (k[1] - k[0]), 1)); print(bought)
    base = water + lean + cool_eur; span = {}      # range: wheel 0.60 to 0.70, ram 0.85 to 1.08 times the simulation (100 W from 14 to 20 L/s), poor or good tube
    for name, h_eff, drop, w, eur, up, wide in (("1 ram, 2 m", eff[2., 11.5], 2., 16., base, 60, False), ("1 ram, 3 m", eff[3., 11.5], 3., 16., base + STRONG, 60, True), ("1 ram, 4 m", eff[4., 11.5], 4., 16., base + STRONG, 60, True), ("2 rams, 2 m", eff[2., 11.5], 2., 32., base + second + STRONG, 90, True)):
        span[name] = [ram_set(name + t, 11.5, h_eff * x, drop, w, 22, e, c, SCH, eur * f, up, wide) for t, x, e, c, f in ((", everything bad", .85, .60, TUBE_BAD, 1.15), (", everything good", 1.08, .70, TUBE, .9))]
    r = systems[5]; dry = heat(r["coil_heat_w"], 1.6, r["rpm"]); cu = NC * LEG * HC * (PIN + math.pi * LEG) * .5 * 8960 * 385; no_water = dict(power_w=r["dc_w"], coil_c_if_the_water_stops=round(dry["mean"]), minutes_from_41_to_60_c_at_least=round(cu * (60 - r["coil_mean_c"]) / r["coil_heat_w"] / 60, 1), note="half of the winding is copper, ESTIMATE; resin and copper at higher resistance left out"); print(no_water)
    arm = dict(push_of_the_water_on_one_disc_n=round(RHO * G * 1.88 * math.pi / 4 * .075 ** 2), spring_n=120, relief_valve_bore_mm=round(2e3 * math.sqrt(2e-3 / .6 / math.sqrt(2 * G * 13) / math.pi), 1)); print(arm, deflector())
    d = dict(evidence="[CALC] and [SIM], nothing was built", checks=chk, cooling=cooled, version_1_silicon=dict(limit_input_pulls_to_16_v=old_cap[0], limit_best_voltage=old_cap[1]), poor_tube=bad, bench_test_k_above_water_at_2_w=test, wheels_measured=WHEELS, wheel_efficiency_means=runner, bought_wheel_080=bought, pressure=sweep, ram_efficiency={f"{a} m drop, {b} m delivery": [round(x, 3) for x in v] for (a, b), v in E.items()}, delivery_curve=[dict(pressure_m=h, l_s=round(q, 2)) for h, q in zip(*curve)], blocked=block, stopping=stop, arm=arm, deflector=deflector(), cooling_water_stops=no_water,
             box=[dict(part=b[0], eur_version_1=b[1], eur_lean=b[2], note=b[3]) for b in BOX], box_sum=dict(version_1=round(box[0], 2), lean=round(box[1], 2)), cooling_eur=COOLING, systems=systems, two_rams_two_generators_of_version_1=two_std, ranges=span)
    json.dump(d, open(H + "/more_watts.json", "w"), indent=1); draw(d)
