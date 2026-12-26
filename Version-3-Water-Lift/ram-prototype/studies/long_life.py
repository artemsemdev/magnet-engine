"""Which drive pipe lasts 10 years, and what makes the valves last 1 year?   [CALC] formulas, [SIM] ram_model.py
1. Runs the ram with five drive pipes and two models of the closing disc.  2. Compares the swing of pressure with published fatigue rules.
3. Turns the energy of the hit into a force, once with a formula and once step by step in time.  4. Stem, cage, guide, lid.  5. Two cheap tests.  6. Money.
Nothing was built or measured. Writes long_life.json and long_life.png, about 20 s, three processes."""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numba import njit
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H, H + "/../proof", H + "/../../calculations"]
from ram_model import ram, moving, wave_speed
import e5_module as E                                              # masses, valve curves and magnet of the finished module
YEAR = 525600.; BEATS, MOST = 81 * YEAR, 109 * YEAR                # beats a year at a gap of 7 mm, and the most the module can do
NEED, NEED_MOST = 10 * BEATS, 10 * MOST; BAR = .0981               # bar per m of water
DRAWS = 18; P95 = lambda x: float(np.percentile(x, 95)); MED = lambda x: float(np.median(x))

# ---------- 1. the ram with other pipes and discs ----------
PIPES = {                                                          # outside mm, wall mm, stiffness Pa (short push), nominal pressure bar
    "PVC-U 110 x 4.2, PN 10 (today)": (110., 4.2, 3.2e9, 10.), "PVC-U 110 x 6.6, PN 16": (110., 6.6, 3.2e9, 16.), "PE100 110 x 6.6, PN 10": (110., 6.6, 1.1e9, 10.),
    "PE100 110 x 10, PN 16": (110., 10., 1.1e9, 16.), "Stainless 114.3 x 2": (114.3, 2., 2.0e11, None)}
VALVES = {                                                         # disc mm, thickness mm, layers of rubber, more steel in the stem kg
    "today, 75 mm": (75., 10., 1, 0.), "new, 80 mm": (80., 12., 2, .055), "new, 85 mm": (85., 12., 2, .055)}
def one(a):
    """model 0: the disc sweeps through the water. model 1: the disc also pushes water, then it shuts more slowly. The truth lies between them."""
    pipe, model, gap, together, valve, seed = a; disc, thick, layers, steel = VALVES[valve]; disc /= 1e3; od, w, e, _ = PIPES[pipe]; U = np.random.default_rng(seed + 1).uniform; stiff = e > 1e11
    ar = lambda d: math.pi / 4 * d * d; plastic, rubber = 1.41 * (thick * ar(disc) - 10. * ar(.075)), 1.2 * 5. * (layers * ar(disc) - ar(.075)); own = E.OWN + plastic + rubber + steel; pull = float(np.interp(gap, E.GAPS, E.PULL)) * (disc / .075) ** 2
    x = ram(5., (od - 2 * w) / 1e3, w / 1e3, e * (1. if stiff else U(.8, 1.2)), E.SUP, E.LIFT, 4, disc, .063, .015 * U(.93, 1.07), moving(disc, own), weight=4 * (E.WEIGHT + 9.81 * (.29 * plastic + .17 * rubber + .87 * steel)), magnet=4 * pull,
            k0=U(0, .5), f=U(.015, .02), k_in=U(.2, .5), n=12 if stiff else 30, low=-3., g0=U(.0035, .006), table=E.TABLE, dv=E.DV, spread=0. if together else U(0, .25), disp=float(model), T=14.)
    return x["delivered_l_s"] * U(.88, 1.04), x["eff"], x["beats_min"], x["peak_m"], x["hit_j"], x["hit_open_j"], x["delivery_hit_m_s"], moving(disc, own)
def group(ex, pipe, model, gap=7., together=False, valve="today, 75 mm"):
    q = np.array(list(ex.map(one, [(pipe, model, gap, together, valve, s) for s in range(DRAWS)], chunksize=3)))
    return dict(delivers_l_s=round(MED(q[:, 0]), 3), eff=round(MED(q[:, 1]), 3), beats_min=round(MED(q[:, 2])), peak_m=[round(MED(q[:, 3]), 1), round(P95(q[:, 3]), 1)], hit_j=[round(MED(q[:, 4]), 2), round(P95(q[:, 4]), 2)], open_j=round(P95(q[:, 5]), 3), delivery_disc_m_s=round(P95(q[:, 6]), 2), moving_kg=round(float(q[0, 7]), 3))

# ---------- 2. the pipe ----------
hoop = lambda bar, od, w: bar * .1 * (od - w) / (2 * w)            # MPa
PE_N, PE_F = [3e5, 5e5, 1e6, 5e6, 1e7, 5e7], [1., .95, .88, .74, .68, .57]          # PIPA POP010A, table 1
def pe_factor(n):
    """Straight line on log-log paper; beyond the last point the last slope goes on."""
    x, y = np.log(PE_N), np.log(PE_F); return float(np.exp(np.interp(math.log(n), x, y) if n <= PE_N[-1] else y[-1] + (y[-1] - y[-2]) / (x[-1] - x[-2]) * (math.log(n) - x[-1])))
PVC_F = .38                                                        # PIPA POP101: constant from 2.5 to 10 million beats. We go on with it: an assumption
def threshold_flaw(sw, dp, dk): return (dk / (1.15 * (sw + dp * .1))) ** 2 / math.pi * 1e3         # mm: a longer scratch inside grows. Wide scratch, 1.15; the water pushes into it
C_, M_ = 2.7e-8, 3.26                                              # crack growth in PVC-U, m per beat, MPa*sqrt(m): thesis, Cape Town 2008
def paris(sw, a0, ac, Y): return ((a0 / 1e3) ** (1 - M_ / 2) - (ac / 1e3) ** (1 - M_ / 2)) / (C_ * (Y * sw * math.sqrt(math.pi)) ** M_ * (M_ / 2 - 1))

# ---------- 3. from energy to force ----------
gent = lambda shore: .0981 * (56 + 7.62336 * shore) / (.137505 * (254 - 2.54 * shore))             # MPa: stiffness of rubber from its hardness (Gent 1958)
def ring_k(shore, D, d, t, layers=1, fast=1.5):
    """N/m of a flat rubber ring, mm. The rubber cannot escape sideways, so a wide thin ring is much stiffer. fast: rubber is stiffer in a hit, ESTIMATE."""
    w = (D - d) / 2; S = w / (2 * t); area = math.pi / 4 * (D * D - d * d); return fast * 4 / 3 * gent(shore) * (1 + .53 * S * S) * area / t * 1e3 / layers, area
@njit(cache=False)
def _hit(u, M1, M2, k, t, film, k12, press, loss, dt):
    """M1 lands on the rubber k, the rod k12 has to stop M2. film: water that must leave the narrow gap. Starts 0.2 mm above the seat."""
    x1 = x2 = -2e-4; v1 = v2 = u; c = loss * math.sqrt(k * (M1 + M2)); c12 = .02 * math.sqrt(k12 * M2); Fr = Fs = xm = 0.
    if film == 0.: x1 = x2 = 0.
    for i in range(int(.02 / dt)):
        fm = ff = fr = 0.
        if x1 < 0 and film > 0: g = -x1 + 1e-4; fm = film / g; ff = 2 * film * v1 * v1 / g ** 2 if v1 > 0 else 0.
        if x1 > 0: fr = max(0., k * x1 * (1 + 2 * (x1 / t) ** 2) + c * v1) if t > 0 else k * x1
        f12 = k12 * (x2 - x1) + c12 * (v2 - v1); v1 += (press - fr - ff + f12) / (M1 + fm) * dt; v2 -= f12 / M2 * dt; x1 += v1 * dt; x2 += v2 * dt; Fr = max(Fr, fr); Fs = max(Fs, f12); xm = max(xm, x1)
        if v1 < 0 and v2 < 0: break
    return Fr, Fs, xm
def disc_spring(thick, e=2.8e9, nu=.35, a=.0345, b=.012):
    """N/m between the washer in the middle and the seat: round plate, bending and shear. The plastic disc is as soft as the rubber."""
    D = e * thick ** 3 / 12 / (1 - nu ** 2); g = e / 2 / (1 + nu); return 1 / (((a * a - b * b) * (3 + nu) / 2 / (1 + nu) - b * b * math.log(a / b)) / (8 * math.pi * D) + 1.2 * math.log(a / b) / (2 * math.pi * g * thick))
def disc_stress(middle, spread, thick, a=34.5, b=12.):
    """MPa. middle: force from the stem at the washer, spread: force from water and disc over the whole hole, N"""
    return 6 * middle / (4 * math.pi) * (1.35 * math.log(a / b) + .325 * (1 - b * b / a / a)) / thick ** 2 + 3 * 3.35 / 8 * spread / math.pi / thick ** 2
POM = 1 / (1 / 17. + 1 / 60.) * 2                                  # MPa of swing from zero: maker's curve ±17 MPa at 100 million bends, tensile strength 60 MPa, straight line between them (Goodman)
STEMS = {                                                          # steel in the thread mm², tube around it mm², tight steel on steel?, mass above the disc kg, free length m
    "today": (36.6, math.pi / 4 * (100 - 64), False, .135, .11), "new": (36.6, math.pi / 4 * (144 - 81), True, .18, .15)}          # M8 both times. New: tube 12 x 1.5, two guides, 40 mm longer
def stem(name, force): a, tube, tight, *_ = STEMS[name]; return force / (a + tube if tight else a)                                  # MPa of swing in the thread: the tight tube takes its share
CUT, CONST = .737 * .549 * 50, .737 * 50                           # Eurocode 3, class 50, thread in tension: endless with mixed hits, endless if all hits are alike. Both ask for 1.35 x
def landing(who, disc, thick, layers, shore, energy, mass, film, fast=1.5, e=2.8e9):
    """One hit: rubber, stem and disc. film: with or without the water that has to leave the last gap."""
    a, tube, tight, up, long = STEMS[who]; k, area = ring_k(shore, disc, 63., 5., layers, fast); k12 = 1 / (long / (2e11 * (a + tube * tight) * 1e-6) + 1 / disc_spring(thick / 1e3, e)); w = (disc - 63) / 2e3; edge = math.pi * (disc + 63) / 2e3
    Fr, Fs, xm = _hit(math.sqrt(2 * energy / mass), mass - up, up, k, 5e-3 * layers, 1000 * w ** 3 * edge / 12 * film, k12, 9810 * 9.8 * math.pi / 4 * (disc / 1e3) ** 2, .2, 1e-7)
    return math.sqrt(2 * k * energy), Fr, Fr / area, 100 * xm / 5e-3 / layers, Fs, stem(who, Fs), disc_stress(Fs, max(Fr - Fs, 0.), thick)
def rubber_and_stem(D):
    out = []
    for v in list(VALVES)[:2]:
        for m in (0, 1):
            who = v.split(",")[0]; disc, thick, layers, _ = VALVES[v]; h = D[f"{v}, model {m}"]; r = [landing(who, disc, thick, layers, 70 if who == "today" else 65, h["hit_j"][1], h["moving_kg"], film) for film in (1., 0.)]; z = lambda i, n=0: [round(q[i], n) if n else round(q[i]) for q in r]
            out.append(dict(valve=who, model=m, energy_j=h["hit_j"][1], order="with, without water film", formula_force_n=round(r[0][0]), force_on_rubber_n=z(1), rubber_mpa=z(2, 2), squeeze_pct=z(3), stem_force_n=z(4), stem_mpa=z(5, 1), stem_limit_mpa=[round(CONST / 1.35, 1), round(CUT / 1.35, 1)], stem_million_beats_design=[round(2 * (50 / 1.35 / q[5]) ** 3, 2) if q[5] > CONST / 1.35 else "endless if all hits are alike" for q in r], disc_mpa=z(6, 1), disc_limit_mpa=round(POM, 1)))
    return out
def doubt(D):
    """Stress in the stem if rubber (1 to 2.5 x stiffer in a hit) and plastic (2.2 to 3.4 GPa) are not what we think. Lowest and highest, MPa"""
    out = {}
    for v in list(VALVES)[:2]:
        who = v.split(",")[0]; disc, thick, layers, _ = VALVES[v]; h = [D[f"{v}, model {m}"] for m in (0, 1)]; q = [landing(who, disc, thick, layers, 70 if who == "today" else 65, x["hit_j"][1], x["moving_kg"], film, fast, e)[5] for x in h for film in (0., 1.) for fast in (1., 1.5, 2., 2.5) for e in (2.2e9, 2.8e9, 3.4e9)]; out[who] = [round(min(q), 1), round(max(q), 1)]
    out["today, by energy of the hit"] = {f"{x} J": [round(landing("today", 75., 10., 1, 70, x, .393, film)[5], 1) for film in (1., 0.)] for x in (.3, .75, 1., 1.5)}; return out
def cage(force, wide, high): return force / 3 * 25. / (wide * high ** 2 / 6)                       # MPa: three ribs, each 50 mm free and held at both ends
def opening(energy, mass, new):
    """The open valve lands on the hub. Today 3 mm of rubber. New: 5 mm more below the steel washer, so the magnet still gets close enough."""
    k = ring_k(70, 24., 13. if new else 11., 3.)[0]
    if new: k = 1 / (1 / k + 1 / ring_k(65, 30., 13., 5.)[0])
    f = math.sqrt(2 * k * energy); return f, stem("new" if new else "today", f * (mass - .15) / mass)
BUSH = lambda gap, over=75.: 1 + over / gap                        # side force on the lower guide per N at the disc; gap between the middles of two bushes, disc 75 mm below, mm

# ---------- 5. tests at home ----------
def ring_test(cut_mm, squeeze_mm, od=110., w=6.6, e=3200., wide=40.):
    """A ring cut from the pipe is squeezed between two plates again and again. Highest stress inside, under the plates."""
    R = (od - w) / 2; s = 1.067 * e * w * squeeze_mm / R ** 2; F = squeeze_mm * e * wide * w ** 3 / 12 / (.149 * R ** 3); return s, F, 1.12 * s * math.sqrt(math.pi * cut_mm / 1e3)

def picture(d):
    import charts as C
    plt = C.plt; f = plt.figure(figsize=(12, 5.6), dpi=130); f.text(.025, .935, "A thicker pipe, softer seats and tight stems bring the parts below their limits", fontsize=16, weight="bold")
    f.text(.025, .885, "Calculated, not built. Orange: today. Line: from the mildest to the hardest of our models, dot: the middle. Dashed: what we ask for. The life of the rubber cannot be calculated", fontsize=10.5, color=C.MUT)
    a = f.add_axes([.215, .15, .27, .62]); rows = [(n, q["times_safe_10_years"]) for n, q in d["pipes"].items() if q["times_safe_10_years"]][::-1]
    for i, (n, v) in enumerate(rows): col = C.ORANGE if "today" in n else C.BLUE; a.plot([min(v), max(v)], [i, i], color=col, lw=2, solid_capstyle="round"); a.plot(sum(v) / 2, i, "o", ms=9, color=col, mec="white", mew=1.5); a.text(3.6, i, f"{min(v):.2f} to {max(v):.2f} x", va="center", ha="right", fontsize=10.5)
    a.axvline(1.5, color=C.INK, lw=1, ls=(0, (4, 3))); a.set_yticks(range(len(rows)), [r[0].replace(", PN", "\nPN") for r in rows], color=C.INK); a.set(xlim=(0, 3.6), ylim=(-.6, len(rows) - .4), xlabel="allowed swing / swing in the hardest beats, after 10 years"); a.set_title("Drive pipe", loc="left", fontsize=12.5, weight="bold")
    b = f.add_axes([.655, .15, .32, .62]); k = d["cage_and_opening"]; g = []
    for who, new in (("today", False), ("new", True)):
        q = [x for x in d["rubber_and_stem"] if x["valve"] == who]; pick = lambda key: [v for x in q for v in x[key]]
        g += [(f"Stem, {who}", [v / (CONST / 1.35) for v in pick("stem_mpa")]), (f"Disc, {who}", [v / POM for v in pick("disc_mpa")]), (f"Cage, {who}", [x["cage_mpa"] / k["limit_printed_mpa"] for x in k["cases"] if x["new"] == new])]
    g = [g[n] for n in (5, 2, 4, 1, 3, 0)]
    for i, (n, v) in enumerate(g):
        lo, hi = 100 * min(v), 100 * max(v); col = C.BLUE if "new" in n else C.ORANGE; b.plot([lo, hi], [i, i], color=col, lw=2, solid_capstyle="round"); b.plot((lo + hi) / 2, i, "o", ms=9, color=col, mec="white", mew=1.5); b.text(520, i, f"{lo:.0f} to {hi:.0f} %", va="center", ha="right", fontsize=10.5)
    b.axvline(100, color=C.INK, lw=1, ls=(0, (4, 3))); b.set_yticks(range(len(g)), [q[0] for q in g], color=C.INK); b.set(xlim=(0, 520), ylim=(-.6, len(g) - .4), xlabel="stress of the hardest hits, % of what is allowed"); b.set_title("Waste valve", loc="left", fontsize=12.5, weight="bold")
    for z in (a, b):
        [z.spines[k].set_visible(False) for k in ("top", "right", "left")]; z.spines["bottom"].set_color("#b8bec6"); z.grid(axis="x", color=C.GRID, lw=1); z.set_axisbelow(True); z.tick_params(length=0)
    f.savefig(H + "/long_life.png"); plt.close(f)

if __name__ == "__main__":
    names = list(PIPES); O = dict(evidence="[CALC] and [SIM]. Nothing was built or measured", beats_10_years_million=[round(NEED / 1e6), round(NEED_MOST / 1e6)])
    # checks of the method
    K = O["checks"] = dict(crack_growth_example_beats=dict(ours=round(paris(20., .3, 6.75, 1.20)), thesis=41000), pe_factor_at_2_million=dict(ours=round(pe_factor(2e6), 2), guideline_example=.8), pvc_allowed_swing_pn10_bar=round(PVC_F * 10, 2))
    fr = _hit(2., .3, .1, 2e6, 0., 0., 6e8, 0., 0., 2e-8); K["hit_without_losses_n"] = dict(step_by_step=round(fr[0]), formula=round(2. * math.sqrt(2e6 * .4))); print(K)
    with ProcessPoolExecutor(3) as ex:
        O["pipes"] = {}
        for n in names:
            od, w, e, pn = PIPES[n]; q = O["pipes"][n] = dict(wave_m_s=round(wave_speed((od - 2 * w) / 1e3, w / 1e3, e)), models=[dict(normal=group(ex, n, m), all_at_once_gap7=group(ex, n, m, together=True), all_at_once_gap5=group(ex, n, m, 5., True)) for m in (0, 1)])
            top = [m["all_at_once_gap5"]["peak_m"][1] for m in q["models"]]; dp = [(p + 3.) * BAR for p in top]; usual = [(m["normal"]["peak_m"][0] + 3.) * BAR for m in q["models"]]; sw = [hoop(p, od, w) for p in dp]; q.update(swing_bar=[round(p, 2) for p in dp], usual_swing_bar=[round(p, 2) for p in usual], hoop_swing_mpa=[round(s, 2) for s in sw], usual_hoop_mpa=[round(hoop(p, od, w), 2) for p in usual], times_safe_10_years=None)
            if pn: fac = PVC_F if "PVC" in n else pe_factor(NEED_MOST); q.update(factor=round(fac, 3), allowed_swing_bar=round(fac * pn, 2), times_safe_10_years=[round(fac * pn / p, 2) for p in dp], times_safe_usual_beats=[round(fac * pn / p, 2) for p in usual])
            if "PVC" in n: q.update(scratch_that_grows_mm={f"threshold {k}": [round(threshold_flaw(s, p, k), 2) for s, p in zip(sw, dp)] for k in (.15, .30)}, million_beats_if_there_were_no_threshold=[round(paris(s + p * .1, .3, w / 2, 1.2) / 1e6, 1) for s, p in zip(sw, dp)])
            print(n, q["swing_bar"], q["hoop_swing_mpa"], q["times_safe_10_years"], [m["normal"] for m in q["models"]], flush=True)
        new = names[1]; O["discs"] = {f"{v}, model {m}": dict(group(ex, new, m, valve=v), all_together_hit_j=group(ex, new, m, together=True, valve=v)["hit_j"]) for v in VALVES for m in (0, 1)}
    for n, q in O["discs"].items(): d = VALVES[n.rsplit(",", 1)[0]][0]; q["energy_per_seat_j_cm2"] = round(q["hit_j"][1] / (math.pi / 4 * (d * d - 63 ** 2) / 100), 3); print(n, q)
    O["rubber_and_stem"] = rubber_and_stem(O["discs"]); [print(q) for q in O["rubber_and_stem"]]; O["stem_if_stiffness_is_wrong_mpa"] = doubt(O["discs"]); print(O["stem_if_stiffness_is_wrong_mpa"])
    c = O["cage_and_opening"] = dict(limit_printed_mpa=4., limit_note="Printed ASA broke at 8 MPa after 1 million bends. Halved for 43 million: ESTIMATE", cases=[])
    for new_ in (False, True):
        for m in (0, 1):
            q = O["discs"][f"{list(VALVES)[int(new_)]}, model {m}"]; F, s = opening(q["open_j"], q["moving_kg"], new_); c["cases"].append(dict(new=new_, model=m, energy_j=q["open_j"], force_n=round(F), cage_mpa=round(cage(F, 12, 30) if new_ else cage(F, 8, 21), 2), stem_mpa=round(s, 1))); print(c["cases"][-1])
    k = ring_k(70, 75., 63., 5.)[0]; u = max(P["models"][m]["normal"]["delivery_disc_m_s"] for P in [O["pipes"][new]] for m in (0, 1)); en = .5 * E.DV[4] * u * u
    O["hand_check"] = dict(rubber_n_per_mm=round(k / 1e3), force_at_4_2_j_n=round(math.sqrt(2 * k * 4.2)), force_at_0_3_j_n=round(math.sqrt(2 * k * .3))); z = [landing("today", 75., 10., 1, 70, en, E.DV[4], w) for w in (1., 0.)]; O["delivery_valve"] = dict(hit_m_s=u, energy_j=round(en, 2), stem_today_mpa=[round(q[5], 1) for q in z], stem_new_mpa=[round(landing("new", 75., 10., 1, 65, en, E.DV[4] + .03, w)[5], 1) for w in (1., 0.)]); print(O["hand_check"], O["delivery_valve"])
    # guide: side force of the leaning disc, wear = K * force * way / (diameter * length)
    side = dict(one=round(1 + 75 / (20 * 2 / 3), 1), two=round(BUSH(37.5), 1)); way = 2 * .015 * BEATS; wear = lambda f, d, L: 1e-6 * f * way / (d * L); O["guide"] = dict(force_on_the_guide_per_n=side, way_km_a_year=round(way / 1e3), wear_mm_a_year=dict(today_one_bush=round(wear(2 * side["one"], 10, 20), 2), new_two_bushes=round(wear(2 * side["two"], 12, 20), 2)), note="2 N at the disc and the wear constant 1e-6 mm³/Nm are ESTIMATES, clean water"); print(O["guide"])
    L = {q["thickness_mm"]: q for q in json.load(open(H + "/../proof/e4_lid.json"))["lids"]}[15.]; O["lid"] = {}
    for n in names[:3]:
        for g in ("gap7", "gap5"):
            p = [m["all_at_once_" + g]["peak_m"][1] * BAR for m in O["pipes"][n]["models"]]; O["lid"][f"{n}, {g}"] = dict(peak_bar=[round(x, 2) for x in p], lid_times_safe=[round(50 / L["stress_mpa_per_bar"] / x, 2) for x in p], rod_m16_times_safe=[round(20.2 * 157 / L["bolt_n_per_bar"] / x, 2) for x in p]); print(n, g, O["lid"][f"{n}, {g}"])
    O["bare_steel_lid_years"] = {f"{s:.0f} MPa": round(2e6 * (125 / s) ** 3 / BEATS, 1) for s in (L["stress_mpa_per_bar"] * 1.75, L["stress_mpa_per_bar"] * 2.61)}; print("lid without paint, best case", O["bare_steel_lid_years"])
    s, F, dk = ring_test(1., .47); q = O["pipes"][new]; serv = 1.15 * (q["hoop_swing_mpa"][1] + .1 * q["swing_bar"][1]) * math.sqrt(math.pi * .3e-3)
    O["ring_test"] = dict(squeeze_mm=.47, stress_mpa=round(s, 2), force_n=round(F), cut_mm=1., k_test=round(dk, 3), k_in_service_0_3_mm_flaw=round(serv, 3), faster=round((dk / serv) ** M_, 1), beats_a_day_million=round(1400 * 1440 / 1e6, 2)); print(O["ring_test"])
    glue = 6 * 7.66; O["money_eur"] = dict(today=round(5 * 12.71 + glue, 2), pn16_pieces=round(5 * 15.83 + glue, 2), pn16_one_length=round(84.73 + 15.83 + 2 * 7.66, 2), pe_pn10=round(169.40 + 64.65 + 15.83 + 7.66, 2))
    X = O["money_eur"]["extra"] = {"pipe PN 16 in pieces": 15.6, "rubber NR/SBR with fabric, 1 m²": 27., "tube 12 x 1.5, 1 m (ESTIMATE)": 6., "8 bushes 12/14 x 20 instead of 4 (ESTIMATE)": 8., "4 discs POM 80 x 12 (ESTIMATE)": 4., "longer screws, lock nuts (ESTIMATE)": 6., "epoxy 2 x 0.55 kg instead of zinc paint": 40., "blasting of the plates (ESTIMATE)": 25.}; O["money_eur"]["extra_together"] = round(sum(X.values())); print(O["money_eur"])
    json.dump(O, open(H + "/long_life.json", "w"), indent=1, ensure_ascii=False); picture(O)
