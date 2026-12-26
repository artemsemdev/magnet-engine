"""Shaded pictures of the test rig from the model (about 20 seconds). Run build_rig.py first.
    ../../../Magnetic-Generator/.venv/bin/python -B pictures.py [names]
Results: ../images/*.png. Pictures of a model: nothing has been built."""
import json, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np, trimesh
from PIL import Image, ImageChops
from rig_parts import *; from build_rig import load_meshes
sys.path.insert(0, os.path.join(ROOT, "../../Version-2-Wind/cad"))
from shade import shot as _shot
IMG = os.path.join(ROOT, "images"); D = {d["id"]: d for d in json.load(open(os.path.join(HERE, "parts.json")))["parts"]}
ORANGE, BLUE, STEEL, GREY, WOOD, MAG, ALU = (.92, .47, .16), (.25, .55, .80), (.60, .62, .66), (.80, .82, .85), (.86, .74, .55), (.45, .47, .55), (.80, .82, .84)
def color(i, d): return MAG if i.startswith("magnet") else ALU if i == "brake_disc" else WOOD if i == "board" else STEEL if not d.get("print") else BLUE if d["turns"] else ORANGE
MESH = {}
def mesh(i):
    if not MESH: MESH.update(load_meshes())
    return MESH[i]
def items(head, skip=(), alpha=None):
    r = []
    for i, d in D.items():
        if i in skip: continue
        v = None
        for c in d["copies"]:
            if head in c["heads"]: v = v or mesh(i); r.append((*v, color(i, d), (alpha or {}).get(i, 1.), np.array(c["place"], float)))
    return r
def shot(it, name, *a, **k):
    p = os.path.join(IMG, name + ".png"); _shot(it, p, *a, **k); m = Image.open(p).convert("RGB"); b = ImageChops.difference(m, Image.new("RGB", m.size, (255, 255, 255))).getbbox(); m.crop((max(0, b[0] - 25), max(0, b[1] - 25), min(m.size[0], b[2] + 25), min(m.size[1], b[3] + 25))).save(p)
Y = (0, 1, 0)
def head_a(): shot(items("A", ("board", "A_cover")), "head_a", (.45, .35, 1), Y, (1500, 1200))
def head_b(): shot(items("B", ("board", "B_cover")), "head_b", (.45, .35, 1), Y, (1500, 1200))
def head_c(): shot(items("C", ("board",)), "head_c", (.75, .25, 1), Y, (1500, 1200))
def brake(): shot(items("C", ("board", "C_nozzle", "C_ring", "C_blade", "C_hub")), "brake", (-.75, .35, -1), Y, (1500, 1200))
def section(h, z): shot(items(h, ("board",)), f"section_{h.lower()}", (0, 0, 1), Y, (1600, 1300), clip=((0, 0, z), (0, 0, -1)))
def section_a(): section("A", ZJ)
def section_b(): section("B", ZJ)
def printed():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = "Arial"; P = [d for d in D.values() if d.get("print")]; f, ax = plt.subplots(4, 6, figsize=(16.5, 11.6)); [a.axis("off") for a in ax.ravel()]
    with tempfile.TemporaryDirectory() as t:
        for a, d in zip(ax.ravel(), P):
            m = trimesh.load(os.path.join(ROOT, "print/stl", d["id"] + ".stl")); p = os.path.join(t, d["id"] + ".png"); _shot([(m.vertices, m.faces, BLUE if d["turns"] else ORANGE, 1.0, None)], p, (.7, -1, .8), size=(560, 480), zoom=.74 if m.extents[2] > .9 * max(m.extents[:2]) else .92); a.imshow(plt.imread(p)); q = d["print"]
            a.set_title(f"{d['qty']} x {d['id']}", fontsize=11, pad=2); a.text(.5, -.02, f"{q['size_mm'][0]:.0f} x {q['size_mm'][1]:.0f} x {q['size_mm'][2]:.0f} mm, {q['mass_g']:.0f} g", transform=a.transAxes, ha="center", va="top", fontsize=9, color="#444")
    f.suptitle("Printed parts in print position. Blue: turns with the shaft. Orange: stands still.", fontsize=14, y=.985); f.subplots_adjust(.01, .03, .99, .92, .03, .2); f.savefig(os.path.join(IMG, "printed_parts.png"), dpi=100, metadata={"Software": None}); plt.close(f)
JOBS = dict(head_a=head_a, head_b=head_b, head_c=head_c, brake=brake, section_a=section_a, section_b=section_b, printed=printed)
def run(n): JOBS[n](); return n
if __name__ == "__main__":
    os.makedirs(IMG, exist_ok=True)
    with ProcessPoolExecutor(4) as ex: print("pictures:", *ex.map(run, sys.argv[1:] or JOBS))
