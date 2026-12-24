"""Figures for magnet_motor_hypothesis.py. Light theme, 150 dpi, US English labels."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
SHORT = {"a_v_gate": "(a) V-gate", "b_halbach_tilted": "(b) Halbach", "c_5_vs_7": "(c) 5 vs 7"}
COLOR = {"a_v_gate": BLUE, "b_halbach_tilted": ORANGE, "c_5_vs_7": AQUA}
plt.rcParams.update({
    "font.size": 10, "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.edgecolor": "#b5b5b5", "axes.labelcolor": INK, "text.color": INK, "xtick.color": INK2,
    "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True, "lines.linewidth": 2,
    "legend.frameon": False, "figure.facecolor": "white", "savefig.dpi": 150})


def save(fig, folder, name):
    fig.savefig(folder / name)
    plt.close(fig)


def theta_axis(ax):
    ax.set_xlim(0, 360)
    ax.set_xticks(range(0, 361, 90))


def sketches(folder, blocks):
    fig, axs = plt.subplots(1, 3, figsize=(13, 5), layout="constrained")
    for ax, (k, (rotor, stator)) in zip(axs, blocks.items()):
        for group, col in ((stator, "#d9d9d9"), (rotor, "#bcd8f7")):
            for b in group:
                a = np.deg2rad(b["rot_deg"])
                Q = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
                h = np.array(b["dim"][:2]) / 2
                c = np.array(b["pos"][:2])
                corners = c + (np.array([[1, 1], [-1, 1], [-1, -1], [1, -1]]) * h) @ Q.T
                ax.add_patch(Polygon(corners * 1e3, fc=col, ec=INK2, lw=1))
                m = Q @ np.array(b["J"][:2])
                m = m / np.hypot(*m) * 0.0045
                ax.annotate("", (c + m) * 1e3, (c - m) * 1e3,
                            arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2, mutation_scale=9))
        ax.set(xlim=(-92, 92), ylim=(-92, 92), aspect="equal", xlabel="x (mm)", ylabel="y (mm)")
        ax.plot(0, 0, "+", color=INK2, ms=10)
        ax.set_title({"a_v_gate": "(a) V-gate with spiral ramp\n36 stator blocks, 1 rotor block",
                      "b_halbach_tilted": "(b) Halbach rotor, tilted uneven ring\n8 stator blocks, 16 rotor blocks",
                      "c_5_vs_7": "(c) Unequal counts, repelling\n7 stator blocks, 5 rotor blocks"}[k])
    axs[0].text(-6, 42, "Stator blocks sit in pairs\nabove and below the plane:\nz = ±30 mm at 0°, closing\nto ±11 mm at 330°",
                ha="center", va="top", fontsize=8.5, color=INK2)
    fig.suptitle("Tested geometries, top view. Blue: rotor. Gray: stator. Arrows: magnetization (S to N).",
                 x=0.01, ha="left", fontsize=11)
    save(fig, folder, "fig1_geometries.png")


def torque_energy(folder, out, ref):
    fig, axs = plt.subplots(2, 3, figsize=(13, 7), sharex=True, layout="constrained")
    for j, (k, r) in enumerate(ref.items()):
        g = out["geometries"][k]
        n = len(r["T"])
        th = np.arange(n + 1) * 360 / n
        T, U = np.r_[r["T"], r["T"][0]], np.r_[r["U"], r["U"][0]]
        mil = k == "c_5_vs_7"
        s, uT, uU = (1e3, "mN·m", "mJ") if mil else (1, "N·m", "J")
        ax = axs[0, j]
        ax.fill_between(th, T * s, 0, where=T >= 0, interpolate=True, color=BLUE, alpha=0.22, lw=0)
        ax.fill_between(th, T * s, 0, where=T <= 0, interpolate=True, color=ORANGE, alpha=0.28, lw=0)
        ax.plot(th, T * s, color=INK, lw=1.4)
        thg = np.arange(len(r["getft"])) * 360 / len(r["getft"])
        ax.plot(thg[::3], r["getft"][::3] * s, "o", ms=3, mfc="white", mec=INK2, mew=0.8)
        ax.axhline(0, color=INK2, lw=0.8)
        ax.set_title(f"{g['title']}\nforward torque over {100 * g['fraction_of_revolution_positive_torque']:.1f} % of the turn")
        ax.set_ylabel(f"Torque ({uT})")
        ax = axs[1, j]
        ax.plot(th, U * s, color=INK, lw=1.4)
        for kind, mk, col in (("stable", "o", BLUE), ("unstable", "^", ORANGE)):
            e = np.array(g[f"{kind}_equilibria_deg"])
            ax.plot(e, np.interp(e, th, U * s), mk, ms=7, color=col, mec="white", mew=1, label=f"{kind} equilibrium ({len(e)})")
        lo, hi = U.min() * s, U.max() * s
        ax.set_ylim(lo - 0.1 * (hi - lo), hi + 0.42 * (hi - lo))
        ax.legend(loc="upper left", fontsize=9)
        ax.set_ylabel(f"Potential energy U ({uU})")
        ax.set_xlabel("Rotor angle (degrees)")
        theta_axis(ax)
    axs[0, 0].text(150, -0.32, "line: surface-charge method\ndots: magpylib getFT", fontsize=9, color=INK2, ha="center")
    save(fig, folder, "fig2_torque_energy.png")


def cumulative(folder, out, ref):
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.2), layout="constrained")
    for ax, (k, r) in zip(axs, ref.items()):
        g = out["geometries"][k]
        s, u = (1e3, "mJ") if k == "c_5_vs_7" else (1, "J")
        n = len(r["cum"])
        ax.plot(np.arange(n + 1) * 360 / n, np.r_[r["cum"], g["work_per_revolution_J"]] * s, color=BLUE, lw=1.6)
        ax.axhline(0, color=INK2, lw=0.8)
        ax.plot([360], [0], "o", color=ORANGE, ms=8, mec="white", clip_on=False, zorder=5)
        theta_axis(ax)
        ax.set(xlabel="Rotor angle (degrees)", ylabel=f"Cumulative magnetic work ({u})",
               title=f"{SHORT[k]}: net {g['work_per_revolution_J']:.1e} J per turn")
    save(fig, folder, "fig3_cumulative_work.png")


def convergence(folder, out):
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 5), layout="constrained")
    for k, c in out["convergence"].items():
        rows = c["angular_step"]
        a.loglog([r["step_deg"] for r in rows], [max(r["relative_residual"], 1e-17) for r in rows], "o-",
                 color=COLOR[k], ms=6, lw=1.6, label=SHORT[k])
    a.set_xticks([0.5, 1, 2, 5, 10, 20, 36], ["0.5", "1", "2", "5", "10", "20", "36"])
    a.minorticks_off()
    a.axhspan(1e-17, 1e-13, color="#f2f2f2", lw=0)
    a.text(36, 1.6e-17, "double-precision rounding floor", fontsize=9, color=INK2, va="bottom", ha="right")
    a.set(xlabel="Angular step (degrees)", ylabel="|work per turn| / ∫|T| dθ", title="Finer angular steps (surface-charge method)")
    a.legend(loc="center left", bbox_to_anchor=(0, 0.62))
    rows = out["convergence"]["a_v_gate"]["maxwell_stress"]
    n = [r["n_phi"] * r["n_z"] for r in rows]
    b.loglog(n, [r["relative_residual"] for r in rows], "o-", color=BLUE, ms=7, label="|work per turn| / ∫|T| dθ")
    b.loglog(n, [r["rms_error_vs_reference"] for r in rows], "s--", color=ORANGE, ms=6, label="rms torque error vs. reference")
    b.set(xlabel="Integration points on the cylinder wall", title="Finer mesh (Maxwell stress, geometry a)")
    b.legend()
    save(fig, folder, "fig4_convergence.png")


def dynamics(folder, out, traces):
    d = out["dynamics"]
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.6), layout="constrained")
    t = traces["rest"]
    axs[0].plot(t[:, 0], np.rad2deg(t[:, 1]), color=BLUE, lw=0.9)
    axs[0].axhline(out["geometries"]["a_v_gate"]["stable_equilibria_deg"][0], color=INK2, lw=1, ls="--")
    axs[0].set(xlabel="Time (s)", ylabel="Rotor angle (degrees)",
               title=f"Released from rest at 60°\nrings down, stops at {d['cases']['rest']['final_angle_deg']:.0f}°")
    for name, col, lab in (("kick", BLUE, "bearing friction only"), ("kick_loaded", ORANGE, "with 40 W-class generator load")):
        t = traces[name][traces[name][:, 0] > 1e-3]
        axs[1].plot(t[:, 0], np.abs(t[:, 2]) * 30 / np.pi, color=col, lw=1.2, label=lab)
    axs[1].set_xscale("log")
    axs[1].set(xlabel="Time (s, log scale)", ylabel="Speed (rpm, absolute)", ylim=(0, 1250),
               title=f"Kick start at {d['kick_speed_rpm']:.0f} rpm\nboth cases coast down and stop")
    axs[1].legend(loc="upper left", fontsize=9)
    names = [("rest", "From rest"), ("kick", "Kick,\nno load"), ("kick_loaded", "Kick,\nloaded")]
    x = np.arange(3)
    c = [d["cases"][n] for n, _ in names]
    ax = axs[2]
    w = 0.34
    kin, pot = [v["kinetic_in_J"] for v in c], [v["potential_released_J"] for v in c]
    fr, el = [v["friction_heat_J"] for v in c], [v["electrical_energy_J"] for v in c]
    kw = dict(width=w, edgecolor="white", linewidth=1.5)
    ax.bar(x - w / 2 - .02, kin, color=BLUE, label="in: starting kick", **kw)
    ax.bar(x - w / 2 - .02, pot, bottom=kin, color=AQUA, label="in: potential energy, once", **kw)
    ax.bar(x + w / 2 + .02, fr, color="#a3a3a3", label="out: friction heat", **kw)
    ax.bar(x + w / 2 + .02, el, bottom=fr, color=ORANGE, label="out: electrical", **kw)
    for i in range(3):
        ax.text(i, max(kin[i] + pot[i], fr[i] + el[i]) + 0.03, f"{kin[i] + pot[i]:.3f} J in\n{fr[i] + el[i]:.3f} J out", ha="center", fontsize=8.5)
    ax.set_xticks(x, [n for _, n in names])
    ax.set(ylabel="Energy (J)", ylim=(0, 2.75), title="Energy balance until standstill")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left", fontsize=8.5, ncol=2, columnspacing=1.0)
    save(fig, folder, "fig5_dynamics.png")


def loopholes(folder, out):
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 4.8), layout="constrained")
    g = out["switched_gate"]
    names, vals = list(g["work_done_by_magnets_J"]), list(g["work_done_by_magnets_J"].values())
    run = 0
    for i, v in enumerate(vals):
        a.bar(i, v, bottom=run, color=BLUE if v > 0 else ORANGE, width=0.6)
        a.text(i, max(run, run + v) + 0.012, f"{v:+.4f} J", ha="center", fontsize=9.5)
        run += v
        a.plot([i + 0.3, i + 0.7], [run, run], color=INK2, lw=1)
    a.text(4, 0.012, f"{run:+.1e} J", ha="center", fontsize=9.5)
    a.plot([3.7, 4.3], [run, run], color=INK, lw=2.5)
    a.set_xticks(range(5), ["Rotor pulled\nalong ramp", "Stator pulled\naway at well", "Rotor passes\nthe gate", "Stator\npushed back", "Sum"])
    a.set(ylabel="Work done by the magnets (J)", ylim=(-0.03, 0.5), title="Moving the stator out of the way costs what it gains")
    a.grid(axis="x", visible=False)
    rows = out["soft_iron_hysteresis"]["rows"]
    y = [r["work_per_revolution_J"] * 1e3 for r in rows]
    b.bar(range(len(rows)), y, color=ORANGE, width=0.55)
    for i, v in enumerate(y):
        b.text(i, v - 0.35, f"{v:.2f} mJ" if abs(v) > 1e-3 else "0.00 mJ", ha="center", va="top", fontsize=9.5)
    b.axhline(0, color=INK2, lw=0.8)
    b.set_xticks(range(len(rows)), [f"{r['pinning_field_A_per_m']:.0f}" for r in rows])
    b.set(xlabel="Pinning field of the iron (A/m)", ylabel="Net work per turn (mJ)", ylim=(-17, 1),
          title="Soft iron with hysteresis only brakes the rotor")
    b.grid(axis="x", visible=False)
    save(fig, folder, "fig6_loopholes.png")


def energy_scale(folder, out):
    m = out["magnet_energy"]
    rows = [("40 W for 24 h", m["demand_40W_24h_J"], "3.456 MJ"),
            ("Upper bound, Br²/2μ0 (N42)", m["ceiling_Br2_over_2mu0_J"], None),
            ("32 magnets, N52, (BH)max/2", m["grades"]["N52"]["stored_J"], None),
            ("32 magnets, N42, (BH)max/2", m["grades"]["N42"]["stored_J"], None)]
    fig, ax = plt.subplots(figsize=(10, 3.4), layout="constrained")
    for i, (n, e, lab) in enumerate(rows[::-1]):
        ax.barh(i, e, color=ORANGE if lab else BLUE, height=0.55)
        ax.text(e * 1.2, i, lab or f"{e:.1f} J = {e / 40:.2f} s at 40 W", va="center", fontsize=9.5)
    ax.set_yticks(range(4), [r[0] for r in rows[::-1]])
    ax.set_xscale("log")
    ax.set(xlim=(1, 3e8), xlabel="Energy (J, log scale)", title="Even fully drained, the magnets hold seconds of output, not a day")
    ax.grid(axis="y", visible=False)
    save(fig, folder, "fig7_magnet_energy.png")


def make_all(folder, out, ref, traces, blocks):
    sketches(folder, blocks)
    torque_energy(folder, out, ref)
    cumulative(folder, out, ref)
    convergence(folder, out)
    dynamics(folder, out, traces)
    loopholes(folder, out)
    energy_scale(folder, out)
