"""Shaded pictures of the CAD model from the meshes in meshes/ and ../print/stl (about half a minute). Run build_cad.py first.
    ../../Magnetic-Generator/.venv/bin/python -B previews.py [names]
Results: ../images/cad_*.png. They are pictures of a model, nothing has been built."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import numpy as np, trimesh
from shade import shot as _shot
from PIL import Image, ImageChops
OUT = os.path.join(HERE, "..", "images"); man = json.load(open(os.path.join(HERE, "parts_manifest.json"))); D = {d["id"]: d for d in man["parts"]}; _M = {}
COL = dict(printed=(.92, .47, .16), magnet=(.75, .76, .82), coil=(.8, .42, .18), laser=(.42, .50, .60), bought=(.66, .68, .71), fastener=(.35, .36, .38), cast=(.88, .82, .5))
def mesh(i):
    if i not in _M: _M[i] = trimesh.load(os.path.join(HERE, D[i]["mesh"]))
    return _M[i]
def items(sel=lambda d, x: True, alpha=lambda d, x: 1.0, k=0.0):
    """Placed parts; k moves them along their exploded offset."""
    r = []
    for d in man["parts"]:
        for x in d["instances"]:
            if sel(d, x): T = np.array(x["transform"], float); T[:3, 3] += k * np.array(x["explode"]); r.append((mesh(d["id"]).vertices, mesh(d["id"]).faces, COL[d["category"]], alpha(d, x), T))
    return r
def shot(it, path, *a, **k):
    """Picture without the empty white border."""
    _shot(it, path, *a, **k); m = Image.open(path).convert("RGB"); b = ImageChops.difference(m, Image.new("RGB", m.size, (255, 255, 255))).getbbox(); m.crop((max(0, b[0] - 30), max(0, b[1] - 30), min(m.size[0], b[2] + 30), min(m.size[1], b[3] + 30))).save(path)
def out(n): return os.path.join(OUT, f"cad_{n}.png")
BLADE = ("blade_segment", "blade_pin", "spar_", "root_stud", "blade_socket", "anchor_block"); TIN = 24.5e-3
blade = lambda d: d["id"].startswith(BLADE)
gen = lambda d, x: x["group"] in ("rotor", "head") and not blade(d) and not d["id"].startswith(("frame", "bar_", "hinge", "stop", "rubber", "buffer", "yaw", "cable_grip", "plate_angle", "bolt_m12", "bolt_m16", "bolt_m20", "nut_m16", "nut_m20", "washer_m16", "washer_m20", "bolt_m5x60", "generator_cable")) and not (x["explode"][0] == 0 or x["explode"][1] != 0)
def machine(): shot(items(), out("machine"), (1, .55, .35), size=(1900, 1900))
def machine_rear(): shot(items(), out("machine_rear"), (-1, -.8, .45), size=(1900, 1900))
def head(): shot(items(lambda d, x: not blade(d) and not d["id"].startswith(("tail_vane", "vane", "angle_cap"))), out("head"), (-1, -.7, .55), size=(1500, 1200), focus=(-60, 70, 0), scale=300)
def generator_exploded(): shot(items(gen, k=1.0), out("generator_exploded"), (.55, -1, .45), size=(3000, 1500), zoom=1.1)
def generator_section():
    shot(items(lambda d, x: x["group"] != "tail" and not d["id"].startswith(("blade_segment_2", "blade_segment_3", "blade_segment_4", "blade_segment_5", "spar_4", "spar_5"))), out("generator_section"), (0, -1, 0), size=(1700, 1300), focus=(55, 0, 0), scale=250, clip=((0, 170, 0), (0, 1, 0)))
def blade_parts():
    it = []; loc = np.array(next(x for x in D["blade_segment_1"]["instances"])["transform"], float); inv = np.linalg.inv(loc)
    for d in man["parts"]:
        if not blade(d): continue
        x = [x for x in d["instances"] if x["name"].startswith("blade_1") or x["name"].endswith("_1")] or d["instances"][:1]
        n = int(d["id"][-1]) if d["id"].startswith(("blade_segment", "spar_")) and d["id"][-1].isdigit() else 0
        if d["id"].startswith("blade_segment"): m = inv @ np.array(d["instances"][0]["transform"], float); m[2, 3] += 60 * (n - 1); it.append((mesh(d["id"]).vertices, mesh(d["id"]).faces, COL["printed"], 1.0, m))
        elif d["id"].startswith("spar_") and n: m = inv @ np.array(d["instances"][0]["transform"], float); m[0, 3] -= 130; m[1, 3] -= 170 + 45 * n; it.append((mesh(d["id"]).vertices, mesh(d["id"]).faces, (.18, .19, .21), 1.0, m))
    shot(it, out("blade_parts"), (.9, .5, -.12), up=(0, 1, 0), size=(2600, 1200), zoom=1.1)
def printed():
    """All printed parts as they lie on the bed, on a grid with names."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, tempfile
    plt.rcParams["font.family"] = "Arial"
    P = [d for d in man["parts"] if d.get("print")]; f, ax = plt.subplots(4, 8, figsize=(20, 11.4))
    with tempfile.TemporaryDirectory() as t:
        for a, d in zip(ax.ravel(), P):
            m = trimesh.load(os.path.join(HERE, d["stl"])); p = os.path.join(t, d["id"] + ".png"); _shot([(m.vertices, m.faces, COL["printed"] if d["role"] != "tool" else (.25, .55, .75), 1.0, None)], p, (.7, -1, .8), size=(560, 480), zoom=.92); a.imshow(plt.imread(p)); q = d["print"]; a.set_title(f"{d['qty']} x {d['id']}", fontsize=11, pad=2); a.text(.5, -.02, f"{q['size_mm'][0]:g} x {q['size_mm'][1]:g} x {q['size_mm'][2]:g} mm, {q['mass_g']:g} g", transform=a.transAxes, ha="center", va="top", fontsize=8.5, color="#444")
        [a.axis("off") for a in ax.ravel()]; f.suptitle("Printed parts in print position. Orange: machine, blue: tools. Mass by formula, not weighed.", fontsize=14, y=.985); f.subplots_adjust(.01, .03, .99, .92, .03, .2); f.savefig(out("printed_parts"), dpi=100, metadata={"Software": None}); plt.close(f)
JOBS = dict(machine=machine, machine_rear=machine_rear, head=head, generator_exploded=generator_exploded, generator_section=generator_section, blade_parts=blade_parts, printed=printed)
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n in sys.argv[1:] or JOBS: JOBS[n](); print("picture", n)
