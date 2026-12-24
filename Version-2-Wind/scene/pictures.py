"""Raw pictures and label positions for the six pictures in images/. labels.py adds the text.
Blender -b -P pictures.py -- <raw dir> <width> <samples> <name ...>       names: field rotor exploded blade storm system battery head      field, storm, system, battery and head need wind_system.blend
Each picture writes <name>.jpg and <name>.json with the places of the labels in the picture (0 to 1, from the lower left corner). Illustration, not a test."""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bpy, json, math, time
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view as project
import wind_lib as W
from wind_lib import K, A
a = sys.argv[sys.argv.index("--") + 1:]; out, width, samples, names = os.path.abspath(a[0]), int(a[1]), int(a[2]), a[3:]; os.makedirs(out, exist_ok=True)
OUT = {"field", "storm", "system", "battery", "head"}
center = lambda *n: sum((bpy.data.objects[q].matrix_world @ (sum((Vector(c) for c in bpy.data.objects[q].bound_box), Vector()) / 8) for q in n), Vector()) / len(n)
def shoot(name, spots):
    S = bpy.context.scene; bpy.context.view_layer.update(); W.eevee(width, samples); S.render.image_settings.quality = 97; t = time.time(); json.dump({k: [round(q, 5) for q in project(S, S.camera, Vector(v))] for k, v in spots.items()}, open(f"{out}/{name}.json", "w"), indent=1); W.render(f"{out}/{name}.jpg"); print("PICTURE", name, "%.1f s" % (time.time() - t), flush=True)

for name in names:
    if name in OUT:
        bpy.ops.wm.open_mainfile(filepath=W.HERE + "/wind_system.blend"); S = bpy.context.scene; O = bpy.data.objects; sys.modules.pop("outside", None); import outside; ANCHOR = {k: Vector(v) for k, v in json.loads(S["anchors"]).items()}
        state, *_ = outside.setup("storm" if name == "storm" else "field", 300 if name == "storm" else 145); S.frame_set(1)
        if name == "storm":                                                                   # tail folded, rotor edge on, one lightning behind it
            state(172); A.show(O["lightning"], True); W.weather("storm", 1.25, .92); W.sun(38, 168, 1.0, (.74, .86, 1.), 12.); bpy.context.view_layer.update(); shoot(name, {}); continue
        state(70 if name != "field" else 52)
        if name == "field": h = O["wind_generator"].matrix_world.translation; W.eye(h + Vector((-4.9, -6.4, -1.9)), 49.5, 7.5, 34); W.sun(34, 38, 1.35)
        if name == "system": W.eye((-3.2, -22.6, 2.4), 87.4, 2.6, 58)
        if name == "battery": A.lights(150., 0.); W.eye((.52, .75, 1.02), 90, -17, 38)
        if name == "head": h = O["wind_generator"].matrix_world.translation; W.eye(h + Vector((-3.6, -4.4, -.5)), 50, 5, 45)
        bpy.context.view_layer.update(); spots = dict(ANCHOR, tail=center("tail_vane"), generator=center("generator_cover_1", "generator_cover_4"), rotor=center("blade_1_segment_4")); shoot(name, spots); continue
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; O = bpy.data.objects
    if name == "rotor":
        m = W.Machine(turns=True); st = W.Stage(); m.pose(0, 131, 0); st.place((0, .1, 0), 1., -6); st.light(1.05, .95, 1.2); v = ((0, .13, .10), -40, 7, 5.35, 42); W.cam(v, v, 0, (-.07, 0)); shoot(name, {})
    if name == "exploded":                                                                    # parts pulled apart along the rotor axis
        AT = {"wheel_hub": -.24, "rotor_disc_rear": 0., "magnet_rear": .18, "holder_rear": .35, "coil": .58, "stator_carrier": .58, "holder_front": .81, "magnet_front": .98, "rotor_disc_front": 1.16}; key = lambda o: ("magnet_" if o["part"] == "magnet" else "holder_") + ("front" if "front" in o.name else "rear") if o["part"] in ("magnet", "magnet_holder") else "stator_carrier" if o["part"].startswith("stator_carrier") else o["part"]
        m = W.Machine(turns=True, keep=lambda p: p in ("wheel_hub", "rotor_disc_rear", "rotor_disc_front", "magnet", "magnet_holder", "coil", "stator_carrier", "stator_carrier_cable")); st = W.Stage(); m.pose(0, 8, 0); bpy.context.view_layer.update(); ax = m.joint["rotor_axis"].matrix_world; C = ax @ Vector((.155, 0, 0)); D = (ax.to_3x3() @ Vector((1, 0, 0))).normalized(); up = (ax.to_3x3() @ Vector((0, 0, 1))).normalized()
        for o in m.parts: M = o.matrix_world.copy(); M.translation += D * AT[key(o)]; o.matrix_world = M
        R = {"wheel_hub": .058, "rotor_disc_rear": .150, "magnet_rear": .143, "holder_rear": .150, "coil": .163, "stator_carrier": .192, "holder_front": .150, "magnet_front": .143, "rotor_disc_front": .150}; DX = {"wheel_hub": -.03, "rotor_disc_rear": -.012, "magnet_front": .020, "rotor_disc_front": .024}; spots = {f"{k}_{e}": C + D * (d + DX.get(k, 0.)) + up * (r * v) for k, d in AT.items() for r in [R[k]] for e, v in (("top", .97), ("bottom", -.97))}; T = C + D * .47; st.place(T, .62, -20); st.light(1.1, 1.0, 1.15); v = (tuple(T), -60, 12, 2.35, 50); W.cam(v, v, 0, (.05, .005)); shoot(name, spots)
    if name == "blade":                                                                       # complete blade, its five printed pieces, the core of carbon tubes
        m = W.Machine(keep=lambda p: p.startswith(("blade_segment", "spar_", "root_stud", "anchor_block"))); st = W.Stage(); bpy.context.view_layer.update(); ROT = Matrix.Rotation(math.radians(-16), 4, "X") @ Matrix(((0, 0, 1), (-1, 0, 0), (0, -1, 0))).to_4x4(); spots = {}
        for k, z in ((1, .66), (2, .37), (3, .10)):
            F = O[f"blade_{k}_segment_1"].matrix_world.inverted()
            for o in [q for q in m.parts if q.name.startswith(f"blade_{k}_")]:
                seg = "_segment_" in o.name; i = int(o.name[-1]) if seg else 0
                if (k == 2 and not seg) or (k == 3 and seg): A.show(o, False); continue
                gap = (i - 3) * .062 if k == 2 else 0.; o.matrix_world = Matrix.Translation((gap, 0, z)) @ ROT @ F @ o.matrix_world
        bpy.context.view_layer.update(); lo = lambda n: min((O[n].matrix_world @ Vector(c)).z for c in O[n].bound_box); spots = {f"piece_{i}": (center(f"blade_2_segment_{i}").x, 0, lo(f"blade_2_segment_{i}")) for i in range(1, 6)}; spots["blade"] = center("blade_1_segment_3"); spots["core"] = center("blade_3_spar_3"); spots["root"] = (.19, 0, .10)
        T = Vector((.69, 0, .37)); st.place(T, .72, -108); st.light(1.0, .9, 1.4); v = (tuple(T), -90, 3, 2.62, 58); W.cam(v, v, 0); shoot(name, spots)
