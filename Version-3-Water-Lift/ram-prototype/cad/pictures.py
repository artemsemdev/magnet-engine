"""Shaded pictures of the ram module from the model (about 10 seconds). Run build_ram.py first.
    ../../../Magnetic-Generator/.venv/bin/python -B pictures.py
Results: ../images/*.png. Pictures of a model: nothing has been built."""
import json, os, sys
sys.dont_write_bytecode = True; from build_ram import *
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops
sys.path.insert(0, os.path.join(ROOT, "../../Version-2-Wind/cad")); from shade import shot as _shot
IMG = os.path.join(ROOT, "images"); Z = (0, 0, 1)
def items(skip=(), only=None, alpha=None, short=True, lift=None):
    D = json.load(open(os.path.join(HERE, "parts.json")))["parts"]; M = load(); r = []
    for d in D:
        i = d["id"]
        if i in skip or (only and i not in only) or not d["copies"]: continue
        v, f = M[i]
        if i == "drive_pipe" and short: q_ = mf.Manifold(mf.Mesh(np.asarray(v, np.float32), np.asarray(f, np.uint32))).trim_by_plane((1., 0., 0.), -900.).to_mesh(); v, f = np.asarray(q_.vert_properties[:, :3], float), np.asarray(q_.tri_verts)
        c = tuple(x / 255 for x in color(i)[:3])
        for q in d["copies"]: P = np.array(q["place"], float); P[2, 3] += (lift or {}).get(i, 0.); r.append((v, f, c, (alpha or {}).get(i, 1.), P))
    return r
def shot(it, name, *a, **k):
    p = os.path.join(IMG, name + ".png"); _shot(it, p, *a, **k); m = Image.open(p).convert("RGB"); b = ImageChops.difference(m, Image.new("RGB", m.size, (255, 255, 255))).getbbox(); m.crop((max(0, b[0] - 25), max(0, b[1] - 25), min(m.size[0], b[2] + 25), min(m.size[1], b[3] + 25))).save(p, optimize=True)
def module(): shot(items(), "module", (.55, -1, .55), Z, (1600, 1300), .88)
def section(): shot(items(), "section", (0, -1, 0), Z, (1800, 1400), clip=((0, 0, 0), (0, 1, 0)))
def valves(): shot([q for q in items(only=("lid", "cage_waste", "knob", "magnet_ring", "stem_waste", "washer_24", "washer_thick", "tube_waste", "tube_first", "stem_first", "knob_nuts", "starter_nut", "starter_cup", "starter_ring", "starter_disc", "starter_bar", "starter_rod", "starter_post", "disc", "disc_rubber", "screw_m6_waste", "bumper", "cushion", "target_washer", "bush", "lid_gasket")) if q[4][0, 3] > -200], "waste_valves", (.3, 1, .3), Z, (1500, 1100))
JOBS = dict(module=module, section=section, valves=valves)
def run(n): JOBS[n](); return n
if __name__ == "__main__":
    os.makedirs(IMG, exist_ok=True)
    with ProcessPoolExecutor(3) as ex: print("pictures:", *ex.map(run, sys.argv[1:] or JOBS))
