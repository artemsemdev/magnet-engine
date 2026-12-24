"""Set up one clip of the generator with real keyframes and render its frames.
Blender -b MG-40.blend -P animate.py -- <clip> <frames dir> [width] [samples] [every nth frame] [first frame]
Clips: assembly, start, rotation, magnets_coils, field, current, load, slow_motion. compose_videos.py adds text and charts and makes the MP4 files.
Motion, current, field and load follow the simulation data in data/scene.json. The clips are illustrations, not tests: water turns the machine."""
import bpy, json, math, os, sys, time; sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import mg40_lib as K
from mathutils import Vector
D = json.load(open(HERE + "/data/scene.json")); a = sys.argv[sys.argv.index("--") + 1:]; CLIP, OUT = a[0], os.path.abspath(a[1]); WIDTH = int(a[2]) if len(a) > 2 else 1600; SAMPLES = int(a[3]) if len(a) > 3 else 32; STEP = int(a[4]) if len(a) > 4 else 1; FIRST = int(a[5]) if len(a) > 5 else 1
S = bpy.context.scene; cam = S.camera; POINT = D["series"]["point"]; FPS = 30; ROT = bpy.data.objects["Rotor axis"]; COILS = [o for o in K.parts() if o["part"] == "coil"]; W = D["waves"]; TH = np.array(W["th"]); IW = np.array(W["I"]); EW = np.array(W["E"]); TW = np.array(W["T"]); meta = {}
floor = bpy.data.objects["Floor"]; ease = lambda u: 0. if u <= 0 else 1. if u >= 1 else u * u * (3 - 2 * u); wave = lambda A, th: np.interp(np.mod(th, 2 * math.pi), np.r_[TH, 2 * math.pi], np.r_[A, A[:1]])
def linear(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return
    for ly in ad.action.layers:
        for st in ly.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for q in fc.keyframe_points: q.interpolation = "LINEAR"
def camera(keys):
    """keys: (frame, target, azimuth, elevation, distance); keyed on every 5th frame with a smooth path."""
    fr = [k[0] for k in keys]
    for f in list(range(1, fr[-1], 5)) + [fr[-1]]:
        i = max(0, min(len(keys) - 2, sum(q <= f for q in fr) - 1)); u = ease((f - fr[i]) / max(1, fr[i + 1] - fr[i])) if len(keys) > 1 else 0; p, q = keys[i], keys[min(i + 1, len(keys) - 1)]; mix = lambda x, y: x + (y - x) * u
        K.aim(cam, tuple(mix(x, y) for x, y in zip(p[1], q[1])), mix(p[2], q[2]), mix(p[3], q[3]), mix(p[4], q[4]), 85, 0, SHIFT); cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
    linear(cam)
SHIFT = (.13, 0.)                                                         # leaves room for the chart on the right
def spin(phi):
    """phi: rotor angle per frame, rad. The jets turn the rotor clockwise seen from above."""
    for f, p in enumerate(phi, 1): ROT.rotation_euler.z = -p; ROT.keyframe_insert("rotation_euler", index=2, frame=f)
    linear(ROT)
def currents(phi, gain=1.):
    """Coil brightness and dash position from the simulated phase currents at the working point, 100 W."""
    for o in COILS:
        k = "ABC".index(o["phase"]); mat = "Copper wire, live current"; K.mat(o, mat); i = wave(IW[:, k], 8 * np.array(phi)) / np.abs(IW).max() * gain; run = np.cumsum(i) * .05
        for f in range(0, len(phi)): o["cur"], o["run"] = float(i[f]), float(run[f]); o.keyframe_insert('["cur"]', frame=f + 1); o.keyframe_insert('["run"]', frame=f + 1)
        linear(o)
def blur(steps=8, shutter=.9): S.render.use_motion_blur = True; S.eevee.motion_blur_steps = steps; S.render.motion_blur_shutter = shutter
def only(names=(), pred=None): [K.show(o, o["part"] in names or bool(pred and pred(o))) for o in K.parts()]

def assembly():
    K.set_mode("assembled"); [K.show(o, False) for o in K.group("Cable")]; per = 38; n = 11 * per + 60; floor.hide_render = True
    for o in K.parts():
        st = o["step"] or 9; e = Vector(o["explode"]); [o.driver_remove("delta_location", i) for i in range(3)]; late = o["category"] == "fastener"; f0 = 1 + (st - 1) * per + (13 if late else 0); f1 = f0 + (22 if late else 26)
        if o["module"] == "hydro" and o["rotating"]: e = Vector((0, 0, -270)); late = False; f0 = 1 + (st - 1) * per; f1 = f0 + 26       # the runner is put together on the bench and goes in from below as one unit
        elif o["module"] == "hydro" and st == 10 and e.xy.length > 25 and o["part"] != "foot": e = Vector((2 * e.x, 2 * e.y, 0))              # nozzles and window go in from the side
        e = e if e.length > 5 else Vector((0, 0, 40)); e = e * (1. if st > 1 else .8)
        for f in range(f0, f1 + 1, 2): u = ease((f - f0) / (f1 - f0)); o.delta_location = e * (1 - u); o.keyframe_insert("delta_location", frame=f)
        o.delta_location = (0, 0, 0); o.keyframe_insert("delta_location", frame=f1 + 1)
        if f0 > 1:
            for v, f in ((True, 1), (False, f0)): o.hide_render = o.hide_viewport = v; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
    seq = {q["step"]: q["title"] for q in D["sequence"]}; seq[9] = "Cover and casing"; seq[10] = "Water drive: runner, nozzles, feet"; seq[11] = "Lid of the cover"; meta["steps"] = [dict(frame=1 + (k - 1) * per, step=k, title=seq[k]) for k in range(1, 12)]
    global SHIFT; SHIFT = (0, 0); camera([(1, (0, 0, 5), -62, 24, 1350), (4 * per, (0, 0, 5), -52, 22, 1350), (8 * per, (0, 0, 15), -44, 17, 1750), (9 * per, (0, 0, -15), -50, 14, 2050), (n - 50, (0, 0, -20), -58, 13, 1950), (n, (0, 0, -36), -60, 15, 1500)]); return n

def start():
    sr = D["series"]["start"]; n = 300; slow = 5.; t = np.arange(n) / FPS / slow; rpm = np.interp(t, sr["t"], sr["rpm"]); phi = np.cumsum(rpm * 2 * math.pi / 60) / FPS / slow; K.set_mode("water"); spin(phi); blur(); meta.update(slow=slow, t=t.tolist(), rpm=rpm.tolist()); floor.hide_render = False; camera([(1, (0, 0, -30), -68, 11, 2000), (n, (0, 0, -32), -52, 14, 1850)]); return n
def steady(n, slow, rpm=float(POINT["rpm"])): return np.arange(n) * rpm * 2 * math.pi / 60 / FPS / slow
def rotation():
    n = 240; phi = steady(n, 20.); K.set_mode("no_housing"); [K.show(o, True) for o in K.group("Water")]; spin(phi); meta.update(slow=20.); floor.hide_render = True; camera([(1, (0, 0, -20), -75, 14, 1750), (n, (0, 0, -20), -35, 20, 1750)]); return n
def magnets_coils():
    n = 270; phi = steady(n, 100.); K.set_mode("stator"); [K.show(o, False) for o in K.group("Leads")]
    for o in K.parts():
        if o["part"] == "magnet" and o.name.startswith("magnet_lower"): K.show(o, True); K.mat(o, "Magnet poles")
        if o["part"] == "stator_carrier": K.show(o, False)
        if o.name in ("disc_lower", "shaft"): K.show(o, True)
        if o.name.startswith("magnet_lower") or o.name == "disc_lower": o.driver_remove("delta_location"); o.delta_location.z = -16          # gap opened for the view
        if o["part"] == "coil": K.mat(o, "Copper wire")
    spin(phi); meta.update(slow=100., phi=phi.tolist()); floor.hide_render = True; camera([(1, (0, 0, -8), -72, 34, 980), (n, (0, 0, -8), -48, 27, 900)]); return n
def field():
    n = 270; phi = steady(n, 200.); K.set_mode("stator"); [K.show(o, False) for o in K.group("Leads")]; [K.show(o, o.get("kind") == "map") for o in K.group("Field")]
    for o in K.parts():
        if o["part"] == "stator_carrier": K.show(o, False)
        if o["part"] == "coil": K.mat(o, "Phase A wire" if o.name == "coil_01_A" else "Clear housing")
    spin(phi); meta.update(slow=200., phi=phi.tolist()); floor.hide_render = True; camera([(1, (0, 0, 0), -62, 60, 980), (n, (0, 0, 0), -46, 54, 940)]); return n
def current():
    n = 270; phi = steady(n, 200.); K.set_mode("stator"); [K.show(o, True) for o in K.group("Leads")]; currents(phi); spin(phi); meta.update(slow=200., phi=phi.tolist()); floor.hide_render = True; camera([(1, (0, 0, 5), -68, 52, 1150), (n, (0, 0, 5), -50, 44, 1080)]); return n
def slow_motion():
    n = 270; phi = steady(n, 400.); K.set_mode("magnets"); [K.show(o, False) for o in K.parts() if o["part"] != "magnet" and o.name not in ("disc_lower", "shaft")]; [K.show(o, True) for o in COILS]; [K.show(o, False) for o in K.group("Field")]; currents(phi, 1.); spin(phi)
    for o in K.parts():
        if o.name.startswith("magnet_upper"): o.driver_remove("delta_location"); o.delta_location.z = 16; K.show(o, True); K.mat(o, "Magnet poles")
    meta.update(slow=400., phi=phi.tolist()); floor.hide_render = True; camera([(1, (62, -25, 4), -40, 24, 620), (n, (62, -25, 4), -22, 28, 560)]); return n
def load():
    sr = D["series"]["load"]; n = 400; t = np.clip(np.arange(n) / FPS * 1.5, 0, sr["t"][-1]); rpm = np.interp(t, sr["t"], sr["rpm"]); v = np.interp(t, sr["t"], sr["v_dc"]); phi = np.cumsum(rpm * 2 * math.pi / 60) / FPS / 30.; K.set_mode("water"); spin(phi); meta.update(time_scale=1.5, rotor_slow=30., t=t.tolist(), rpm=rpm.tolist(), v_dc=v.tolist()); floor.hide_render = False; camera([(1, (0, 0, -30), -64, 11, 1950), (n, (0, 0, -32), -50, 14, 1850)]); return n
CLIPS = dict(assembly=assembly, start=start, rotation=rotation, magnets_coils=magnets_coils, field=field, current=current, load=load, slow_motion=slow_motion)
t0 = time.time(); os.makedirs(OUT, exist_ok=True); n = CLIPS[CLIP](); S.frame_start, S.frame_end, S.frame_step = FIRST, n, STEP; S.render.fps = FPS; meta.update(clip=CLIP, frames=n, fps=FPS); json.dump(meta, open(OUT + "/meta.json", "w"))
R = S.render; R.engine = "BLENDER_EEVEE"; S.eevee.taa_render_samples = SAMPLES; R.resolution_x, R.resolution_y = WIDTH, WIDTH * 9 // 16; R.image_settings.file_format = "JPEG"; R.image_settings.quality = 94; R.filepath = OUT + "/f_"
t1 = time.time(); bpy.ops.render.render(animation=True); k = len(range(FIRST, n + 1, STEP)); print("CLIP %s frames %d of %d, setup %.0f s, %.2f s per frame" % (CLIP, k, n, t1 - t0, (time.time() - t1) / k))
