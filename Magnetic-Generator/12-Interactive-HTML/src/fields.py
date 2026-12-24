"""Magnetic data for the page, computed with the project's own field model 04-Calculations/afpm_core.py.   [CALC]
Field lines: 4th-order Runge-Kutta traces between the two steel discs, for one north pole; the page repeats them around the ring."""
import math, sys, os
import numpy as np
from collect import module, path, rnd
def lines(P):
    core = module("afpm_core", "04-Calculations/afpm_core.py"); mp = module("make_params", "03-Engineering/make_params.py"); g = mp.geom(P); D = g.gap_mm + 2 * g.mag_h
    B = lambda q: core.b_field(g, q); R = g.r_mean; rad = g.mag_t / 2; seeds = [(R, 0.)]
    for fr, n in ((.36, 6), (.68, 10), (.93, 16)): seeds += [(R + rad * fr * math.cos(a), rad * fr * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    p = np.array([(x, y, .05) for x, y in seeds]); h = .6; alive = np.ones(len(p), bool); tr = [[q.copy()] for q in p]; mag = [[] for _ in p]
    f = lambda q: (lambda b: b / np.maximum(np.linalg.norm(b, axis=1, keepdims=True), 1e-12))(B(q))
    for k in range(int(6 * D / h)):
        i = np.flatnonzero(alive)
        if not len(i): break
        q = p[i]; b0 = B(q); nb = np.linalg.norm(b0, axis=1); k1 = b0 / nb[:, None]; k2 = f(q + h / 2 * k1); k3 = f(q + h / 2 * k2); k4 = f(q + h * k3); new = q + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        for j, a in enumerate(i):
            mag[a].append(nb[j]); z = new[j, 2]
            if z >= D or z <= 0: t = ((D if z >= D else 0) - q[j, 2]) / (z - q[j, 2]); tr[a].append(q[j] + t * (new[j] - q[j])); mag[a].append(nb[j]); alive[a] = False
            else: tr[a].append(new[j])
        p[i] = new
    out = []
    for q, b in zip(tr, mag):
        q, b = np.array(q), np.array((b + b[-1:])[:len(q)]); s = max(1, len(q) // 26); idx = np.unique(np.r_[np.arange(0, len(q), s), len(q) - 1]); q = q[idx]; q[:, 2] -= D / 2; out.append(dict(p=np.round(q, 2).ravel().tolist(), b=np.round(b[idx], 3).tolist()))
    # flux density along the mean circle at mid gap, on the coil face, for one pole pair
    th = np.linspace(0, 360, 361); c = lambda z: B(np.stack([R * np.cos(np.radians(th)), R * np.sin(np.radians(th)), np.full_like(th, z)], -1))[:, 2]
    return dict(lines=out, poles=g.poles, steel_z=D / 2, steel_t=g.iron_h, r=R, bmax=max(max(o["b"]) for o in out), ring=rnd(dict(deg=th, mid=c(D / 2), face=c(D / 2 - g.stator_h / 2 + g.skin)), 4), evidence="[CALC]")
if __name__ == "__main__":
    import json, time; t = time.time(); d = lines(json.load(open(path("03-Engineering/design_params.json")))); print(len(d["lines"]), "lines", sum(len(l["b"]) for l in d["lines"]), "points, max", d["bmax"], "T; mid gap", max(d["ring"]["mid"]), "T;", round(time.time() - t, 1), "s"); print([ (l["p"][-3:], len(l["b"])) for l in d["lines"][::6]])
