"""One large ram or several small ones? Expensive pressure pipe or cheap sewer pipe? Long or short?   [SIM]
Every case is run many times with all unknown values drawn at random. Then three modules work together on one air vessel and one nozzle. Writes ram_modules.json and ram_modules.png, about 60 s."""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H_, H_ + "/../../calculations"]
from ram_model import ram, moving, wave_speed, G, RHO
SUP, LIFT, NEED = 1.88, 9.8, 2.10                                 # m of drop at the pipe, m of pressure behind the ram, L/s for 100 W
PIPES = {"PVC pressure pipe 110 x 4.2": (.110, .0042, 3.2e9), "PP sewer pipe 110 x 3.4": (.110, .0034, 1.5e9), "PVC pressure pipe 200 x 6.2": (.200, .0062, 3.2e9)}      # outside, wall, stiffness for short pulses in Pa (ESTIMATE, varied by 20 %)
DISC, HOLE, STROKE, OWN = .075, .063, .025, .16                   # m; kg of one disc with rod, ESTIMATE
def draw_one(a):
    """hold: holding force per cm² of pipe, N. It sets how fast the water gets, so how much a module takes from the stream."""
    pipe, L, discs, hold, H, h, seed = a; od, wall, E = PIPES[pipe]; r = np.random.default_rng(seed); U = r.uniform if seed >= 0 else None; d = od - 2 * wall; A = math.pi * d * d / 4; s = A / .0083
    v = lambda lo, hi, mid: U(lo, hi) if seed else mid
    F = hold * A * 1e4; w = min(discs * OWN * .87 * G, F)
    x = ram(L * v(.98, 1.02, 1), d, wall, E * v(.8, 1.2, 1), H, h, discs, DISC, HOLE, STROKE * v(.9, 1.1, 1), moving(DISC, OWN), weight=w, magnet=F - w, km=v(1., 3., 1.5), k0=v(.6, 1.8, 1.), f=v(.015, .022, .017), k_in=v(.15, .5, .3), Vb=v(2e-5, 1e-4, 5e-5) * s, g0=v(.003, .007, .005), spread=v(0, .25, .12), T=24, n=40, low=-3.)
    return x["drive_l_s"], x["delivered_l_s"], x["eff"] * v(.92, 1.06, 1), x["beats_min"], x["peak_m"], x["hit_j"]      # last factor: gap between model and measured rams
def cloud(ex, pipe, L, discs, hold, H=SUP, h=LIFT, n=48):
    R = np.array(list(ex.map(draw_one, [(pipe, L, discs, hold, H, h, s + 1) for s in range(n)], chunksize=6))); run = R[:, 3] > 5; R = R[run]; q = np.percentile(R[:, 2], (5, 50, 95)); D = np.median(R[:, 0])
    return dict(pipe=pipe, length_m=L, discs=discs, hold_n_per_cm2=hold, drop_m=round(H / .94, 2), runs_pct=round(100 * float(run.mean())), eff_p5=round(float(q[0]), 3), eff=round(float(q[1]), 3), eff_p95=round(float(q[2]), 3), stream_l_s=round(float(D), 2), delivered_l_s=round(float(D * q[1] * H / h), 3),
                modules_for_100_w=round(float(NEED / (D * q[1] * H / h)), 1), water_for_100_w=round(float(NEED * h / (q[1] * H)), 1), beats_min=round(float(np.median(R[:, 3]))), peak_m=round(float(np.percentile(R[:, 4], 95)), 1), hit_j=round(float(np.median(R[:, 5])), 1))

def together(delivered, beats, close, air_l, nozzle_cm2, T=60., on=3):
    """`on` modules with slightly different beats push into one air vessel at 9.8 m; the nozzles let it out. Pressure over time, isothermal gas, one push lasts `close` s."""
    r = np.random.default_rng(3); dt = .002; V0, p0 = air_l / 1000., (LIFT + 10.3); V = V0; t0 = r.uniform(0, 1, 3) * 60 / beats; per = 60 / beats * np.array([.96, 1., 1.05]); q1 = delivered / 1000 * per / close; hs = []
    for i in range(int(T / dt)):
        t = i * dt; h = p0 * V0 / V - 10.3; q_in = sum(q1[k] * 2 * max(0., 1 - ((t - t0[k]) % per[k]) / close) for k in range(on)); q_out = nozzle_cm2 * 1e-4 * math.sqrt(2 * G * max(h - .5 - .5, 0.)); V -= (q_in - q_out) * dt; hs.append(h)
    hs = np.array(hs[len(hs) // 2:]); return dict(modules=on, air_l=air_l, mean_m=round(float(hs.mean()), 2), swing_pct=round(100 * float((hs.max() - hs.min()) / hs.mean()), 1))

def chart(d):
    import charts as C
    plt = C.plt; f = plt.figure(figsize=(12, 5.6), dpi=130); f.text(.025, .94, "Cheap, thin and short pipes are good enough for our low pressure", fontsize=16, weight="bold"); f.text(.025, .885, "Share of the water energy that arrives as pressure at 2 m of drop. Simulation with all unknown values at random: line = middle, band = 9 of 10 cases", fontsize=11, color=C.MUT)
    a = f.add_axes([.06, .12, .52, .69])
    for (pipe, col) in (("PVC pressure pipe 200 x 6.2", C.GRAY), ("PVC pressure pipe 110 x 4.2", C.BLUE), ("PP sewer pipe 110 x 3.4", C.ORANGE)):
        x = [q for q in d["length"] if q["pipe"] == pipe]; L = [q["length_m"] for q in x]; a.plot(L, [100 * q["eff"] for q in x], color=col, lw=2.4, marker="o", ms=6, label=pipe + " mm"); a.fill_between(L, [100 * q["eff_p5"] for q in x], [100 * q["eff_p95"] for q in x], color=col, alpha=.13, lw=0)
    a.set(ylim=(0, 85), xlabel="length of the drive pipe, m", ylabel="percent"); a.legend(frameon=False, loc="lower right", labelcolor=C.INK)
    b = f.add_axes([.66, .12, .32, .69]); s = d["tuning"]; b.plot([q["stream_l_s"] for q in s], [q["delivered_l_s"] / NEED * 100 for q in s], color=C.ORANGE, lw=2.4, marker="o", ms=6); b.set(xlim=(0, 9), ylim=(0, 50), xlabel="one module takes from the stream, L/s", ylabel="gives, W into the battery"); b.text(.3, 46, "One module, sewer pipe of 6 m", fontsize=11, color=C.INK)
    for x in (a, b):
        for k in ("top", "right", "left"): x.spines[k].set_visible(False)
        x.spines["bottom"].set_color("#b8bec6"); x.grid(axis="y", color=C.GRID, lw=1); x.set_axisbelow(True); x.tick_params(length=0)
    f.savefig(H_ + "/ram_modules.png"); plt.close(f)

if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex:
        length = [cloud(ex, p, L, 4 if "110" in p else 12, .6) for p in PIPES for L in (3, 4, 6, 8, 10)]; [print(x) for x in length]
        tuning = [cloud(ex, "PP sewer pipe 110 x 3.4", 6, 4, k) for k in (.2, .3, .4, .5, .6, .7, .85, 1.0, 1.2)]; print("one module, holding force"); [print("  ", x) for x in tuning]
        drops = [cloud(ex, "PP sewer pipe 110 x 3.4", 6, 4, .6, H=h * .94) for h in (1., 1.5, 2., 2.5, 3., 4.)]; print("other drops"); [print("  ", x) for x in drops]
        levels = [cloud(ex, "PP sewer pipe 110 x 3.4", 6, 4, .6, H=h, n=24) for h in (1.2, 1.4, 1.6, 1.88, 2.1)]; print("the pond rises and falls, same setting"); [print("  ", x) for x in levels]
    m = tuning[4]; noz = 3 * m["delivered_l_s"] / 1000 / math.sqrt(2 * G * (LIFT - 1.)) * 1e4; team = [together(m["delivered_l_s"], m["beats_min"], .18, a, noz, on=k) for a in (5, 10, 20, 40) for k in (3, 2, 1)]; [print(x) for x in team]
    out = dict(evidence="[SIM]", length=length, tuning=tuning, drops=drops, pond_level=levels, together=team, nozzle_cm2=round(noz, 2), wave_speed_m_s={k: round(wave_speed(od - 2 * w, w, E)) for k, (od, w, E) in PIPES.items()}); json.dump(out, open(H_ + "/ram_modules.json", "w"), indent=1); chart(out)
