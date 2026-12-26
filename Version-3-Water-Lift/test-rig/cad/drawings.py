"""Drawings of the test rig, A3, true to scale (about 15 seconds). Run build_rig.py first.
    ../../../Magnetic-Generator/.venv/bin/python -B drawings.py [names]
Results: ../drawings/*.pdf and *.png. The printed parts are cut out of the model; frame, pipes and tubs are drawn from the sizes below. Nothing has been built or tested."""
import json
from concurrent.futures import ProcessPoolExecutor
import manifold3d as mf, matplotlib, numpy as np
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from rig_parts import *; from build_rig import load_meshes
OUT = os.path.join(ROOT, "drawings"); D = {d["id"]: d for d in json.load(open(os.path.join(HERE, "parts.json")))["parts"]}
plt.rcParams.update({"font.family": "Arial", "pdf.fonttype": 42})
ORANGE, BLUE, STEEL, WOOD, ALU, MAG, WATER, PIPE, INK, DIM = "#f3a977", "#8fbfe6", "#c9ccd2", "#ead9b8", "#dfe2e6", "#8d93a5", "#cfe8f7", "#e6e8eb", "#22262b", "#444b55"

# ------------------------------------------------------------ sizes of the stand, mm. x and y from the shaft axis, z from the wet face of the board, h from the floor
H_SH = 1050.; BX0, BX1, BY0, BY1 = -300., 700., -350., 450.
POSTS = [(-290., -230.), (630., 690.)]; FRAME = [(-260, -310), (-260, 50), (-260, 410), (660, -310), (660, 50), (660, 410)]                       # uprights; M8 bolts of the board
CLAMP_A = [tuple(a * cos(30) - T0 * sin(30) if k == 0 else a * sin(30) + T0 * cos(30) for k in (0, 1)) for a in (340., 640.)]; CLAMP_B = [(340., YP), (560., YP)]
OVER = 2040.; RISER_X, RISER_Z = 1000., 60.                                     # overflow edge above the shaft; riser pipe
CATCH = dict(x0=-300., x1=300., y0=-370., y1=-150., z0=5., z1=405.); SHELF_C = dict(x0=320., x1=700., y=-150., z1=400.); SHELF_S = dict(x=225., y=-225., d=250.)
OUTLET_X, OUTLET_Z = 25., 205.; TUB1 = dict(x0=170., x1=1170., h=450., z0=0., z1=700.); TUB2 = dict(x0=-820., x1=-120., h0=30., h=340., z0=0., z1=470.)
BOLT_Y, SCALE_H = -45., 35.                                                     # tip of the lever bolt; height of the kitchen scale

VIEW = dict(front=np.eye(3), rear=np.array([[-1, 0, 0], [0, 1, 0], [0, 0, -1.]]), side=np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0.]]), top=np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]))      # side: seen from the right, water on the left; top: seen from above, the board is up
_M = {}
def outlines(head, view, cut_at=None, only=None, skip=()):
    """Outline of every part copy in this view, or its section; from far to near."""
    if not _M: _M.update(load_meshes())
    r = []; V = VIEW[view]
    for i, d in D.items():
        if i in skip or (only and i not in only): continue
        for c in d["copies"]:
            if head not in c["heads"]: continue
            v, f = _M[i]; P = np.array(c["place"], float); w = (v @ P[:3, :3].T + P[:3, 3]) @ V.T; m = mf.Manifold(mf.Mesh(np.asarray(w, np.float32), np.asarray(f, np.uint32))); q = m.project() if cut_at is None else m.slice(cut_at)
            if not q.is_empty(): r.append((float(w[:, 2].max()), i, d, q.to_polygons()))
    return sorted(r, key=lambda x: x[0])
def fill(i, d): return MAG if i.startswith("magnet") else ALU if i == "brake_disc" else WOOD if i == "board" else STEEL if not d.get("print") else BLUE if d["turns"] else ORANGE

class Sheet:
    def __init__(s, no, title, scale, note):
        s.f = plt.figure(figsize=(420 / 25.4, 297 / 25.4)); s.a = s.f.add_axes([0, 0, 1, 1]); s.a.set(xlim=(0, 420), ylim=(0, 297)); s.a.axis("off"); s.a.plot([8, 412, 412, 8, 8], [8, 8, 289, 289, 8], color=INK, lw=1)
        s.a.plot([8, 412], [22, 22], color=INK, lw=.8); t = lambda x, y, q, **k: s.a.text(x, y, q, **{**dict(va="center", color=INK, fontsize=9), **k})
        t(12, 15, f"Magnet Engine, version 3   |   Test rig for three water wheels   |   Sheet {no} of 4", fontsize=10); t(200, 15, title, fontsize=13, weight="bold"); t(408, 18, f"Scale {scale} on A3, sizes in mm", ha="right"); t(408, 12, "Not built, not tested. © 2026 Artem Semenov, Magnet Engine License", ha="right", fontsize=8); s.note = note
    def save(s, name):
        os.makedirs(OUT, exist_ok=True); s.f.savefig(os.path.join(OUT, name + ".pdf"), metadata={"Creator": None, "Producer": None, "CreationDate": None, "Author": "Artem Semenov"}); s.f.savefig(os.path.join(OUT, name + ".png"), dpi=140, metadata={"Software": None}); plt.close(s.f)
    def text(s, x, y, q, size=9, **k): s.a.text(x, y, q, **{**dict(fontsize=size, color=INK, va="top", linespacing=1.45), **k})
    def table(s, x, y, widths, rows, size=8, dy=5.2):
        for k, r in enumerate(rows):
            if k == 1: s.a.plot([x, x + sum(widths)], [y - dy * k + dy * .55] * 2, color=INK, lw=.7)
            for j, c in enumerate(r): s.a.text(x + sum(widths[:j]) + 1, y - dy * k, c, fontsize=size, color=INK, va="center", weight="bold" if k == 0 else "normal")
class V:
    """A view: world coordinates in mm are drawn at (ox, oy) on the sheet, reduced by n."""
    def __init__(s, sh, ox, oy, n): s.a, s.ox, s.oy, s.n = sh.a, ox, oy, n
    def p(s, x, y): return s.ox + x / s.n, s.oy + y / s.n
    def poly(s, polys, fc=PIPE, ec=INK, lw=.6, z=2, **k):
        v, c = [], []
        for q in polys: q = [s.p(*t) for t in q]; v += q + [q[0]]; c += [Path.MOVETO] + [Path.LINETO] * (len(q) - 1) + [Path.CLOSEPOLY]
        if v: s.a.add_patch(PathPatch(Path(v, c), fc=fc, ec=ec, lw=lw, zorder=z, joinstyle="round", **k))
    def rect(s, x0, x1, y0, y1, fc=PIPE, **k): s.poly([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], fc, **k)
    def line(s, pts, c=INK, lw=.8, z=4, ls="-", **k): s.a.plot(*zip(*[s.p(*t) for t in pts]), color=c, lw=lw, zorder=z, ls=ls, solid_capstyle="butt", **k)
    def tube(s, pts, d, fc=PIPE, z=3):
        """Pipe or hose with diameter d along a line."""
        w = d / s.n * 72 / 25.4; x, y = zip(*[s.p(*t) for t in pts]); s.a.plot(x, y, color=INK, lw=w + 1, zorder=z, solid_capstyle="butt", solid_joinstyle="round"); s.a.plot(x, y, color=fc, lw=w - .4, zorder=z + .01, solid_capstyle="butt", solid_joinstyle="round")
    def circle(s, x, y, d, fc="white", **k): s.poly([[(x + d / 2 * cos(a), y + d / 2 * sin(a)) for a in range(0, 360, 10)]], fc, **k)
    def parts(s, items, z=5, dy=0., **k):
        for n, (_, i, d, q) in enumerate(items): s.poly([[(x, y + dy) for x, y in t] for t in q], k.get("fc") or fill(i, d), z=z + n * .01, lw=k.get("lw", .6))
    def dim(s, a, b, off, text=None, side="h", size=8, ext=True):
        """Dimension from a to b. side h: horizontal, drawn at height off; v: vertical, drawn at off."""
        A, B = ((a[0], off), (b[0], off)) if side == "h" else ((off, a[1]), (off, b[1])); (x0, y0), (x1, y1) = s.p(*A), s.p(*B)
        if ext:
            for p, q in ((a, A), (b, B)): s.a.plot(*zip(s.p(*p), s.p(*q)), color=DIM, lw=.35, zorder=8)
        s.a.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="<|-|>,head_width=.12,head_length=.3", color=DIM, lw=.6, shrinkA=0, shrinkB=0), zorder=9); t = text or f"{abs((b[0] - a[0]) if side == 'h' else (b[1] - a[1])):,.0f}"
        s.a.text((x0 + x1) / 2, (y0 + y1) / 2, t, fontsize=size, color=INK, ha="center", va="center", rotation=0 if side == "h" else 90, zorder=10, bbox=dict(fc="white", ec="none", pad=.8))
    def label(s, at, to, text, size=8, ha="left", **k):
        """Text at a place on the view with a thin line to the thing it names."""
        x, y = s.p(*at); u, v = s.p(*to); s.a.annotate(text, (u, v), (x, y), fontsize=size, color=INK, ha=ha, va="center", zorder=11, linespacing=1.3, bbox=dict(fc="white", ec="none", pad=.6, alpha=.92), arrowprops=dict(arrowstyle="-|>,head_width=.1,head_length=.25", color=DIM, lw=.6, shrinkA=1, shrinkB=0), **k)
    def head(s, x, y, text): s.a.text(*s.p(x, y), text, fontsize=11, weight="bold", color=INK, va="bottom", zorder=11)

# ------------------------------------------------------------ sheet 1
def overview():
    s = Sheet(1, "The whole stand", "1 : 15", ""); n = 15.; F = V(s, 78, 30, n); S = V(s, 228, 30, n); y = lambda v: v + H_SH                      # F, S: height from the floor
    # front view
    F.rect(-960, 1230, -14, 0, "#d9d9d9"); [F.rect(a, b, 80, 1500, WOOD, z=1) for a, b in POSTS]; [F.rect(a, b, 0, 80, WOOD, z=1) for a, b in POSTS]; F.rect(-230, 630, 540, 620, WOOD, z=.9); F.rect(970, 1030, 0, 3300, WOOD, z=1)
    F.rect(BX0, BX1, y(BY0), y(BY1), "#f4ead2", z=1.5); F.rect(-345, -305, 1150, 3250, WOOD, z=1.4)
    F.parts(outlines("A", "front", skip=("board", "brake_arm", "caliper_inner", "caliper_outer", "caliper_spacer", "magnet_25x7", "brake_disc", "brake_hub", "disc_spacer", "bearing_block", "ball_bearing_6001", "shaft_collar")), dy=H_SH)
    ax = lambda t: (t * cos(30) - T0 * sin(30), y(t * sin(30) + T0 * cos(30))); F.tube([ax(247), ax(747)], 75, z=6); F.tube([ax(192), ax(250)], 88, z=6.1)
    for c in CLAMP_A: F.poly([[(c[0] + a * cos(30) - b * sin(30), y(c[1] + a * sin(30) + b * cos(30))) for a, b in ((-12, -48), (12, -48), (12, 48), (-12, 48))]], STEEL, z=7)
    F.tube([ax(735), (760, y(500)), (850, y(440)), (880, y(200)), (890, y(-30)), (905, y(-95)), (945, y(-110))], 80, "#dcebf5", z=5.5)
    F.tube([(RISER_X, 560), (RISER_X, 3260)], 75, z=5); F.tube([(RISER_X, 940), (930, 940)], 75, z=5.6); F.tube([(RISER_X, y(OVER) + 37), (1120, y(OVER) + 37), (1120, 420)], 75, z=4.9); F.line([(963, y(OVER)), (1037, y(OVER))], "#1b75bb", 1.4, z=7)
    F.rect(TUB1["x0"], TUB1["x1"], 0, TUB1["h"], "#eef1f4", z=1.8); F.rect(TUB1["x0"] + 12, TUB1["x1"] - 12, 12, 310, WATER, z=1.9, lw=0); F.rect(TUB2["x0"], TUB2["x1"], TUB2["h0"], TUB2["h"], "#eef1f4", z=3); F.rect(TUB2["x0"] + 170, TUB2["x1"] - 170, 0, 30, STEEL, z=3)
    for x, e in ((700, 780), (860, 680)): F.rect(x - 75, x + 75, 12, 300, "#5f6b7a", z=3); F.tube([(x + 20, 300), (x + 20, e - 40), (x + 50, e - 8), (966, e)], 40, "#7fb2d9", z=4.5)
    F.rect(CATCH["x0"], CATCH["x1"], y(CATCH["y0"]), y(CATCH["y1"]), "#f3f6f8", z=4.2, alpha=.85); F.tube([(OUTLET_X, 680), (OUTLET_X, 560), (-250, 548)], 110, z=4); F.line([(OUTLET_X, 548), (330, 548), (330, 493), (OUTLET_X, 493)], DIM, .7, ls="--", z=4.3)
    tap = ax(174); F.line([tap, (120, y(330)), (-200, y(480)), (-325, y(560)), (-325, y(1957))], "#1b75bb", 1.3, z=8); F.line([(-360, y(1957)), (-290, y(1957))], "#1b75bb", 1.6, z=9)
    F.head(-960, 3335, "Front view with wheel A (water side)")
    F.dim((-960, 0), (-960, H_SH), -905, "1,050 shaft", "v", ext=False); F.line([(-930, H_SH), (0, H_SH)], DIM, .5, ls=(0, (8, 3, 2, 3)), z=8); F.dim((-300, H_SH), (-300, y(OVER)), -640, "2,040 overflow edge", "v", ext=False); F.line([(-670, y(OVER)), (960, y(OVER))], DIM, .5, ls=(0, (8, 3, 2, 3)), z=2)
    F.dim((-325, H_SH), (-325, y(1957)), -480, "water in the tube: 1,957 expected", "v", ext=False); F.dim((BX0, y(BY1)), (BX1, y(BY1)), y(BY1) + 330, "1,000 board"); F.dim((BX0, y(BY0)), (BX0, y(BY1)), -740, "800", "v"); F.dim((1180, 0), (1180, 3300), 1210, "3,300", "v", ext=False)
    F.label((-30, y(1500)), (-325, y(1450)), "clear tube 6 mm and\ntape measure, zero at\nthe height of the shaft"); F.label((340, y(1700)), (965, y(1500)), "riser DN 75, open at the top:\nkeeps the drop constant"); F.label((330, y(1250)), (1090, y(1080)), "what is too much\nruns back"); F.label((210, y(920)), (600, y(420)), "measuring pipe DN 75, 500 long,\ntwo rubber-lined clamps"); F.label((500, y(75)), (880, y(210)), "spiral hose 75,\n1.5 m")
    F.label((370, 830), (300, 800), "collecting box\n600 x 400 x 220"); F.label((-560, 640), (-240, 560), "swivel outlet DN 110", ha="center")
    for x, yy, t in ((-470, 185, "tub 2: weighing, 90 L\non a person scale"), (395, 180, "tub 1: stock, about\n300 L, two pumps")): s.a.text(*F.p(x, yy), t, fontsize=8, ha="center", va="center", zorder=11, color=INK)
    # side view
    S.rect(-520, 640, -14, 0, "#d9d9d9"); S.rect(-500, 500, 0, 80, WOOD, z=1); S.rect(18, 98, 80, 1500, WOOD, z=1); S.poly([[(98, 900), (98, 820), (440, 80), (500, 80)]], WOOD, z=.9); S.rect(0, 18, y(BY0), y(BY1), "#f4ead2", z=6)
    S.parts(outlines("A", "side", skip=("board", "A_nozzle")), dy=H_SH, z=3); S.parts(outlines("A", "side", only=("A_nozzle",)), dy=H_SH, z=2.5)
    S.rect(18, 18 + SHELF_S["d"], y(SHELF_S["y"] - 18), y(SHELF_S["y"]), WOOD, z=5); S.rect(47, 227, y(SHELF_S["y"]), y(SHELF_S["y"] + SCALE_H), "#5f6b7a", z=5); S.rect(117, 157, y(SHELF_S["y"] + SCALE_H), y(BOLT_Y), WOOD, z=2.9); S.line([(137, y(BOLT_Y)), (137, y(20))], INK, 1.6, z=6)
    S.rect(-CATCH["z1"], -CATCH["z0"], y(CATCH["y0"]), y(CATCH["y1"]), "#f3f6f8", z=2); S.tube([(-OUTLET_Z, 680), (-OUTLET_Z, 500)], 110, z=1.8); S.rect(-TUB2["z1"], -TUB2["z0"], 30, TUB2["h"], "#eef1f4", z=1.7); S.rect(-380, -90, 0, 30, STEEL, z=1.7)
    S.line([(-430, 1480), (-430, 790)], "#1b75bb", 1.2, ls="--", z=8); S.line([(-430, 1480), (0, 1500)], "#1b75bb", 1.2, ls="--", z=8); S.rect(-20, 0, 1500, 3250, WOOD, z=1.4)
    S.head(-520, 3335, "Side view (water left, brake right)");
    S.dim((-CATCH["z1"], y(CATCH["y1"])), (0, y(CATCH["y1"])), 1590, "405"); S.dim((18, 1500), (206, 1160), 1590, "188"); S.dim((560, 0), (560, y(SHELF_S["y"])), 590, "825 shelf", "v", ext=False); S.line([(268, y(SHELF_S["y"])), (610, y(SHELF_S["y"]))], DIM, .35)
    S.label((190, 1900), (160, 1150), "magnetic brake,\nguard not drawn"); S.label((330, 1330), (152, 960), "wooden post\non the scale"); S.label((330, 1150), (225, 845), "kitchen scale\n5 kg, 1 g"); S.label((-505, 1760), (-430, 1400), "clear splash\ncurtain"); S.label((180, 430), (330, 300), "timber 60 x 80")
    # notes
    x = 283; s.text(x, 281, "How the water runs", 11, weight="bold")
    s.text(x, 274, "1  Two pumps lift the water from tub 1 into the riser.\n2  The riser overflows at a fixed height. So the drop stays the\n   same, whatever the pumps do.\n3  Hose and measuring pipe lead the water to the nozzle.\n4  Wheel, collecting box, swivel outlet, back into tub 1.\n5  For a measurement turn the outlet to tub 2 for 15 to 20 s,\n   then weigh the water.")
    s.text(x, 232, "Expected at 2.00 m", 11, weight="bold"); E = json.load(open(os.path.join(ROOT, "expected.json"))); g = lambda k: E[k]; A_, B_, C_ = g("A, 40 %: the old test counted the full head"), g("B, hoped, 59 %"), g("C, hoped")
    s.table(x, 223, [48, 22, 22, 22], [["", "A", "B", "C"]] + [[t] + [f"{q[k]:,}" for q in (A_, B_, C_)] for t, k in (("Water, L/s", "water_l_s"), ("Best speed, rpm", "rpm"), ("Shaft power, W", "shaft_w"), ("Kitchen scale, g", "scale_g"), ("Seconds for 60 kg", "seconds_for_60_kg"), ("Tube, mm", "tube_mm"))]); s.text(x, 189, "A: if the published test is right. B, C: hoped values. The overflow\nstays at 2,040 for all three. C then gets 7 cm more, because its\nnozzle lies lower. The evaluation converts everything to 2.00 m.", 8)
    s.text(x, 176, "Rules for the stand", 11, weight="bold")
    s.text(x, 169, "•  Shaft level and square to the board: check with a spirit level.\n•  Screw the 3.3 m post to a wall or brace it: the riser holds\n   12 kg of water high up.\n•  Hold every push-fit joint of the pipes with a clamp. 2 m of\n   water push the pipe off the nozzle with 87 N.\n•  Pumps on a 30 mA residual current device. Sockets, plugs\n   and the kitchen scale stay on the dry side.\n•  Cover brake disc and magnets before the wheel turns.\n•  Room height below 3.4 m: build it outdoors at a wall.")
    s.text(x, 118, "Timber and board", 11, weight="bold"); s.table(x, 109, [62, 16, 40], [["Piece", "Number", "Size"], ["Board, film-faced plywood", "1", "1,000 x 800 x 18"], ["Upright", "2", "60 x 80 x 1,420"], ["Foot", "2", "60 x 80 x 1,000"], ["Rail between the uprights", "1", "60 x 80 x 860"], ["Brace", "2", "60 x 80 x 920"], ["Post for the riser", "1", "60 x 80 x 3,300"], ["Batten for the tape measure", "1", "20 x 40 x 2,100"], ["Shelf for the kitchen scale", "1", "450 x 250 x 18"], ["Shelf for pipe C", "1", "380 x 400 x 18"]])
    s.text(x, 55, "Sheet 2: holes in the board.  Sheet 3: shaft and brake.\nSheet 4: the three wheels with their nozzles.", 8); s.save("1_stand")

# ------------------------------------------------------------ sheet 2
def board():
    s = Sheet(2, "Board: holes and what sits where", "1 : 4", ""); B_ = V(s, 104, 124, 4.); B_.rect(BX0, BX1, BY0, BY1, "#fbf5e6", lw=1.1, z=1)
    for h, c in (("A", "#d8713a"), ("B", "#2f7fc0")):
        for _, i, d, q in outlines(h, "front", only=(h + "_body", h + "_nozzle", h + "_adapter")): B_.poly(q, "none", c, .8, 2, ls="--")
    for x0, x1 in POSTS: B_.rect(x0, x1, BY0, BY1, "none", ec="#b09a6a", ls=":", lw=.8)
    r = CATCH; B_.rect(r["x0"], r["x1"], BY0, r["y1"], "none", ec="#777", ls="--", lw=.7); B_.rect(SHELF_C["x0"], SHELF_C["x1"], SHELF_C["y"] - 18, SHELF_C["y"], "none", ec="#777", ls="--", lw=.7); B_.rect(-225, 225, SHELF_S["y"] - 18, SHELF_S["y"], "none", ec="#b09a6a", ls=":", lw=.8)
    B_.line([(BX0, 0), (BX1, 0)], DIM, .4, ls=(0, (8, 3, 2, 3)), z=1.5); B_.line([(0, BY0), (0, BY1)], DIM, .4, ls=(0, (8, 3, 2, 3)), z=1.5)
    def hole(x, y, d, t, dx=9, dy=9, ha="left"): B_.circle(x, y, d, "white", lw=1, z=6); B_.line([(x - d, y), (x + d, y)], INK, .35, z=7); B_.line([(x, y - d), (x, y + d)], INK, .35, z=7); s.a.text(*B_.p(x + dx, y + dy), t, fontsize=8, weight="bold", ha=ha, va="center", zorder=9, bbox=dict(fc="white", ec="none", pad=.3, alpha=.85))
    L = [("1", 0, 0, 32, "shaft")]; hole(0, 0, 32, "1", 20, 14)
    for k, (x, y) in enumerate([(-38, 38), (38, 38), (38, -38), (-38, -38)]): L.append((f"2{'abcd'[k]}", x, y, 6.6, "bearing block, behind")); hole(x, y, 6.6, L[-1][0], 0, 15 if y > 0 else -15, "center")
    for k, (x, y) in enumerate(EARS): L.append((f"3{'abcd'[k]}", x, y, 6.6, "housings A and B, M6 rods")); hole(x, y, 6.6, L[-1][0], 14 * (1 if x > 0 else -1), 0, "left" if x > 0 else "right")
    for k, (x, y) in enumerate(CLAMP_A): L.append((f"4{'ab'[k]}", x, y, 8.5, "pipe clamps, wheel A")); hole(x, y, 8.5, L[-1][0], 0, 17, "center")
    for k, (x, y) in enumerate(CLAMP_B): L.append((f"5{'ab'[k]}", x, y, 8.5, "pipe clamps, wheel B")); hole(x, y, 8.5, L[-1][0], 0, 17, "center")
    for k, (x, y) in enumerate(FRAME): L.append((f"6{'abcdef'[k]}", x, y, 8.5, "bolts to the uprights")); hole(x, y, 8.5, L[-1][0], 14 if x < 0 else -14, 0, "left" if x < 0 else "right")
    B_.dim((BX0, BY1), (BX1, BY1), BY1 + 62, "1,000"); B_.dim((BX0, BY1), (0, BY1), BY1 + 26, "300"); B_.dim((0, BY1), (BX1, BY1), BY1 + 26, "700"); B_.dim((BX0, BY0), (BX0, BY1), BX0 - 55, "800", "v"); B_.dim((BX0, 0), (BX0, BY1), BX0 - 22, "450", "v"); B_.dim((BX0, BY0), (BX0, 0), BX0 - 22, "350", "v")
    B_.label((130, 330), (150, 140), "nozzle A", ha="center"); B_.label((420, -20), (200, 26), "nozzle B"); B_.label((-150, 250), (-52, 60), "housing", ha="center"); s.a.text(*B_.p(-292, -165), "collecting box in front, top edge 150 below the shaft", fontsize=8, va="center"); s.a.text(*B_.p(330, -183), "shelf for pipe C in front, top edge at -150", fontsize=8, va="center"); s.a.text(*B_.p(-215, -258), "shelf for the kitchen scale behind, top edge at -225", fontsize=8, va="center"); s.a.text(*B_.p(-222, 300), "upright behind", fontsize=8, rotation=90, va="center", color="#8a7440"); s.a.text(*B_.p(606, 250), "upright behind", fontsize=8, rotation=90, va="center", color="#8a7440")
    s.text(12, 285, "Seen from the water side. All sizes from the center of the shaft.", 10)
    s.text(284, 281, "Holes", 11, weight="bold"); s.table(284, 271, [13, 19, 19, 17, 50], [["Hole", "x", "y", "Diameter", "For"]] + [[a, f"{x:.0f}", f"{y:.0f}", f"{d:g}", t] for a, x, y, d, t in L], dy=5.4)
    s.text(284, 153, "How to mark it", 11, weight="bold"); s.text(284, 146, "•  Mark the shaft first, then draw both axes over the whole board.\n•  Drill 2a to 2d through the printed bearing block: it is the best\n   template. The shaft must not touch the 32 mm hole.\n•  For 3a to 3d hold housing A in place, wheel on the shaft, and\n   drill through its holes. B uses the same four holes.\n•  4 and 5 carry M8 rods with nuts on both sides. The pipe axis is\n   75 in front of the board: that is where the nozzle needs it.\n•  Seal all cut edges and holes with varnish. Wet plywood swells\n   and tilts the shaft.")
    s.text(284, 94, "Brackets, screwed on", 11, weight="bold"); s.table(284, 85, [52, 34, 34], [["For", "Side", "x of the brackets"], ["Collecting box, long leg below it", "front", "-120 and 120"], ["Shelf for pipe C, 380 x 400", "front", "370 and 610"], ["Shelf for the kitchen scale", "behind", "-180 and 180"]])
    s.text(284, 60, "Screws at most 16 long: the board is 18 thick.", 8); s.save("2_board")

# ------------------------------------------------------------ sheet 3
def shaft_and_brake():
    s = Sheet(3, "Shaft and magnetic brake", "1 : 2", ""); C_ = V(s, 107, 190, 2.); it = outlines("B", "side", cut_at=.01); C_.parts([q for q in it if q[1] != "board"], z=5)
    for y0, y1 in ((16, 128), (-128, -16)): C_.rect(0, 18, y0, y1, WOOD, z=3)
    C_.line([(-175, 0), (225, 0)], DIM, .5, ls=(0, (8, 3, 2, 3)), z=9); C_.rect(-7, -1, -11, 11, "#5f6b7a", z=6, alpha=.9); q = lambda w: 18 + w
    C_.head(-175, 172, "Section along the shaft with wheel B")
    s.a.text(*C_.p(-150, 135), "water", fontsize=9, style="italic"); s.a.text(*C_.p(196, 135), "dry", fontsize=9, style="italic")
    top = 150; C_.dim((-154, 6), (206, 6), top, "360 shaft, 12 h6")
    for a, b, o, t in ((0, 18, -140, "18"), (18, 118, -140, "100"), (q(W_COL), q(W_ARM), -140, "11"), (q(W_DISC), q(W_DISC + DISC_T), -186, "4"), (q(W_CAL + CAL_T), q(W_OUT), -172, "8")): C_.dim((a, -20 if o != -186 else -100), (b, -20 if o != -186 else -100), o, t, size=7)
    C_.dim((18, -100), (q(W_DISC), -100), -158, f"{W_DISC:.0f} back of the board to the disc", size=7); C_.dim((-zB + B["back"], -60), (0, -60), -105, f"{zB - B['back']:g}")
    C_.label((-165, 100), (-75, 47), "wheel, clamped\nwith its front disc"); C_.label((-95, 122), (-4, 10), "splash ring VA12", ha="center"); C_.label((40, 118), (9, 10), "collar", ha="center"); C_.label((62, 78), (62, 24), "bearing block with\ntwo bearings 6001", ha="center"); C_.label((104, 122), (q(W_COL) + 5, 10), "collar", ha="center"); C_.label((128, 60), (q(W_ARM) + 7, 19), "brake arm on\ntwo bearings", ha="center"); C_.label((224, 40), (q(W_DISC) + 25, 14), "hub"); C_.label((216, 90), (q(W_DISC) + 3, 85), "aluminum disc 200 x 4"); C_.label((214, -60), (q(W_OUT) + 5, -80), "holders with 6 + 6\nmagnets 25 x 7 N42"); C_.label((214, -118), (q(W_CAL + CAL_T) + 4, -117), "spacer bar 8")
    # rear view
    n = 2.5; K = V(s, 322, 196, n); K.parts([q for q in outlines("A", "rear", only=("brake_arm", "caliper_inner", "caliper_spacer", "magnet_25x7", "ball_bearing_6001", "shaft", "brake_disc")) if q[1] != "magnet_25x7"], z=5)
    M = outlines("A", "rear", only=("magnet_25x7",)); K.parts(M[-6:], z=7)
    for k, a in enumerate(MAGS): s.a.text(*K.p(*(lambda p: (p[0], -p[1]))(pol(MAG_R, a))), "NS"[k % 2], fontsize=9, ha="center", va="center", zorder=9, color="white", weight="bold")
    sy = SHELF_S["y"]; K.rect(LEVER - 3, LEVER + 3, BOLT_Y, 26, STEEL, z=6); K.rect(LEVER - 20, LEVER + 20, sy + SCALE_H, BOLT_Y, WOOD, z=4); K.rect(LEVER - 80, LEVER + 80, sy, sy + SCALE_H, "#5f6b7a", z=4)
    K.rect(-140, 212, sy - 18, sy, WOOD, z=4); K.head(-140, 200, "Brake from behind, set up for A and B, 1 : 2.5"); s.a.annotate("", K.p(66, 118), K.p(-66, 118), arrowprops=dict(arrowstyle="-|>", lw=1.6, color="#1b75bb", connectionstyle="arc3,rad=-.3"), zorder=12); s.a.text(*K.p(0, 150), "A and B turn this way", fontsize=8, ha="center", color="#1b75bb")
    K.dim((0, 0), (LEVER, 0), 62, "110.0");
    K.label((-140, 112), (-112, 19), "spirit level lies\non this edge", ha="center"); K.label((-140, -128), (0, -150), "slot: slide the magnets\nout to brake less", ha="center"); K.label((150, 120), (LEVER, 22), "bolt M6 x 80\nwith cap nut", ha="center"); K.label((172, -92), (LEVER + 18, -110), "wooden\npost", ha="center"); s.a.text(*K.p(LEVER, sy + 17), "kitchen scale", fontsize=8, ha="center", va="center", color="white", zorder=9)
    # bottom
    s.text(14, 84, "Where the wheels sit", 11, weight="bold"); s.table(14, 75, [44, 28, 28, 22], [["", "A", "B", "C"], ["Board to back of the wheel", f"{zA - A['back']:g}", f"{zB - B['back']:g}", f"{C['rear']:g}"], ["Turns, seen from the water", "counterclockw.", "counterclockw.", "clockwise"], ["Scale, seen from behind", "right", "right", "left"], ["Gap wheel to housing", "1.0", "0.5", "open"]])
    s.text(148, 84, "Put it together", 11, weight="bold"); s.text(148, 77, "1  Bearings into the block, block behind the board, shaft through.\n2  Collars on both sides of the block: 0.5 mm of play, no more.\n3  Brake arm with its two bearings, spacer tube, disc, hub.\n4  Magnets: the first one any way round, every neighbor the other\n   way. The two holders must pull each other, through the disc.\n5  Turn the disc by hand: no rubbing. Air on both sides 2.0 mm.", 8.5)
    s.text(284, 78, "Why magnets and not a cord", 11, weight="bold"); s.text(284, 71, "The brake takes up to 64 W. A cord would heat a printed drum until\nit is soft. Magnets only heat the disc, and nothing touches or wears.\nThe arm floats on the shaft, so it feels the whole torque:", 8.5); s.text(284, 52, "torque in Nm = reading in g / 1,000 x 9.81 x 0.110", 9, weight="bold"); s.save("3_shaft_and_brake")

# ------------------------------------------------------------ sheet 4
def wheels():
    n = 3.; s = Sheet(4, "The three wheels and their nozzles", "1 : 3", ""); a = V(s, 52, 188, n); b = V(s, 192, 196, n); c = V(s, 65, 82, n); t = V(s, 186, 138, n); own = lambda h: tuple(i for i in D if i.startswith(h + "_") and "standoff" not in i) + ("shaft",)
    bore = lambda r, z1: [(PIPE_IN / 2, 0)] + smooth(PIPE_IN / 2, r, INLET, z1); tx = lambda v, x, y, q, **k: s.a.text(*v.p(x, y), q, **{**dict(fontsize=8, color=INK, va="center", linespacing=1.35, zorder=31), **k})
    w = bore(D_IN / 2, 122); a.poly([[st(q[0], q[1]) for q in TRACE] + [st(S_END - z, T0 - r) for r, z in w[::-1]] + [st(S_END - z, T0 + r) for r, z in w] + [st(q[0], q[2]) for q in TRACE[::-1]]], WATER, lw=0, z=3); a.parts(outlines("A", "front", cut_at=ZJ, only=own("A")), z=5)
    a.head(-122, 250, "A: copy of the published wheel"); a.dim((-50, 0), (50, 0), -122, "100"); a.dim((-28.35, -100), (28.35, -100), -145, "57"); p = st(31, 46.6); a.label((-110, 175), p, "slot 11.5 at the edge\nof the lip, 80 wide"); a.label((112, 44), st(95, 47), "37.5 round to 80 wide"); a.label((-30, 222), st(174, T0), "pressure tap G1/8,\nfacing you", ha="center"); a.label((-122, 70), (-51, 10), "gap 1.0"); tx(a, 72, -60, "18 blades, 3.0 thick,\n1.2 at the rim\nwheel 80 wide")
    a.line([st(120, T0), st(262, T0)], DIM, .5, ls=(0, (8, 3, 2, 3)), z=8); a.line([st(120, T0), (st(120, T0)[0] + 125, st(120, T0)[1])], DIM, .5, z=8); tx(a, st(120, T0)[0] + 102, st(120, T0)[1] + 14, "30°")
    b.poly([WATER_B[:-2]], WATER, lw=0, z=3); b.circle(0, 0, 2 * R_B, lw=0, z=3.5); w = [(X_IN + L_AD - z, r) for r, z in [(PIPE_IN / 2, 0), (PIPE_IN / 2, INLET), (30, 167), (30, 175)]]; b.poly([[(x, YP + r) for x, r in w] + [(x, YP - r) for x, r in w[::-1]]], WATER, lw=0, z=2.9); b.parts(outlines("B", "front", cut_at=ZJ, only=own("B")), z=5)
    b.head(-110, 226, "B: thick sheet of water, wrapped around a quarter of the wheel"); b.dim((-50, 0), (50, 0), -84, "100"); b.dim((0, 0), (0, YP), -92, f"{YP:.0f}", "v"); b.dim((4, R_B + 1), (4, R_OUT), 14, "22.5", "v", ext=False); b.dim((75, Y0), (75, Y1), 90, "60", "v", ext=False); b.label((-110, 125), (-50.4, 4), "gap 0.5"); b.label((190, 140), (177, YP), "pressure tap G1/8,\nfacing you", ha="center"); tx(b, 72, -42, "24 blades, 1.5 thick, 0.9 at the rim, entry angle 33°\nwheel and channel 25 wide")
    c.parts(outlines("C", "front", only=own("C")), z=5); c.head(-160, 134, "C: Turgo wheel, from the water side"); c.circle(0, 0, 180, "none", ec="#1b75bb", ls="--", lw=.8, z=30); c.dim((-122, 0), (122, 0), -141, "244"); tx(c, 0, 97, "pitch circle 180", ha="center", color="#1b75bb", bbox=dict(fc="white", ec="none", pad=.4)); c.dim((0, 0), (0, -90), -139, "90", "v")
    X_ = lambda k, r=0.: (STRIKE[0] + k * UP[0] + r * UP[2], -(STRIKE[2] + k * UP[2]) + r * UP[0]); end = C["free"] + L_C; w = bore(C["d"] / 2, 145) + [(C["d"] / 2, L_C), (C["d"] / 2, end)]      # plan seen from above, cut at the height of the nozzle axis: x to the right, z downward
    t.rect(-135, 310, 0, 18, WOOD, z=2); t.poly([[X_(end - z, r) for r, z in w] + [X_(end - z, -r) for r, z in w[::-1]]], WATER, lw=0, z=3); t.parts(outlines("C", "top", cut_at=-C["R"], only=own("C")), z=5); t.line([X_(-30), X_(238)], DIM, .5, ls=(0, (8, 3, 2, 3)), z=8)
    t.head(-135, 26, "C from above, cut at the height of the nozzle"); t.dim(X_(0), (X_(0)[0], 0), -150, "121", "v"); t.line([X_(0), (250, X_(0)[1])], DIM, .5, z=8); tx(t, 195, X_(0)[1] - 26, "20°"); t.label((-45, -190), X_(30), "jet 30, free for 61\nalong its axis", ha="center"); t.label((140, -262), X_(148, -44), "pressure tap on\nthe front side", ha="center"); tx(t, 230, 9, "board", zorder=9); tx(t, -100, -240, "11 blades glued into the hub,\nouter ring glued on")
    x = 338; s.text(x, 281, "What each wheel answers", 11, weight="bold"); s.text(x, 273, "A  Is the rig right? Is the published\n    value of 39.6 % true?\nB  Is the narrow slot the weak point?\n    Below 45 %: drop it.\nC  Does a printed wheel with a thick\n    jet work at 2 m?\n    Below 54 %: drop it.", 8.5)
    s.text(x, 138, "How to line them up", 11, weight="bold"); s.text(x, 130, "A, B  Lay feeler strips between wheel\nand housing (1.0 and 0.5 mm), press\nthe housing against them, tighten the\nfour M6 nuts, pull the strips out.\n\nC  Push the aiming gauge into the\nnozzle. Its slanted face must lie flat\non the front edges of the blades at the\nlowest point of the wheel. Then\ntighten the pipe clamps.\n\nSource of A: Jurnal Polimesin 22-6,\n2024, figure 3, traced. About 0.5 mm\naccurate. The width of its inlet cone\nis not published; we assumed a\nstraight widening.", 8.5); s.save("4_wheels")

JOBS = dict(stand=overview, board=board, brake=shaft_and_brake, wheels=wheels)
def run(n): JOBS[n](); return n
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: print("drawings:", *ex.map(run, sys.argv[1:] or JOBS))
