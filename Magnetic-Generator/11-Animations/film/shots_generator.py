"""Shots of the generator for the film, on a dark stage.
Blender -b ../../08-Blender/MG-40.blend -P shots_generator.py -- <shot> <out dir> <width> <samples> <first> <last> <step>
Speeds are slowed down for the eye. Illustration, not a test: water turns the machine."""
import bpy, json, math, os, sys, time
sys.dont_write_bytecode = True; import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../../08-Blender"); import mg40_lib as K
a = sys.argv[sys.argv.index("--") + 1:]; shot, out, width, samples, first, last, step = a[0], os.path.abspath(a[1]), *map(int, a[2:7])
S = bpy.context.scene; R = S.render; O = bpy.data.objects; ROT = O["Rotor axis"]; D = json.load(open(HERE + "/../../08-Blender/data/scene.json")); WV = D["waves"]; TH, IW = np.array(WV["th"]), np.array(WV["I"]); COILS = [o for o in K.parts() if o["part"] == "coil"]
LENGTH = dict(loop=45, hero=144, wheel=45, magnets=87, current=60, exploded=225, assemble=300)
ease = lambda x: (lambda t: t * t * (3 - 2 * t))(max(0., min(1., x))); mix = lambda p, q, x: p + (q - p) * x
def cam(p, q, x, lens=85, shift=(0, 0)): K.aim(S.camera, tuple(mix(u, v, x) for u, v in zip(p[0], q[0])), mix(p[1], q[1], x), mix(p[2], q[2], x), math.exp(mix(math.log(p[3]), math.log(q[3]), x)), lens, 0, shift)
def stage(key, fill, rim, back=(.0105, .0150, .0215), tint=(.62, .80, 1.)):
    """dark background, warm key light, cool light from behind"""
    for n in S.world.node_tree.nodes:
        if n.type == "BACKGROUND": [S.world.node_tree.links.remove(l) for s in n.inputs for l in list(s.links)]; n.inputs["Color"].default_value = (*back, 1); n.inputs["Strength"].default_value = 1.
    O["Key light"].data.energy = 27.2e6 * 3.6 * key; O["Fill light"].data.energy = 7.04e6 * 3.6 * fill; O["Rim light"].data.energy = 25.6e6 * 3.6 * rim; O["Rim light"].data.color = tint; O["Key light"].data.color = (1., .93, .84); O["Floor"].hide_render = True
def poles():
    for o in K.parts():
        if o["part"] == "magnet": K.mat(o, "Magnet poles")
def prepare():
    if shot == "loop":
        K.set_mode("magnets"); [K.show(o, False) for o in K.group("Field")]; [K.show(o, o["part"] == "magnet" or o.name in ("disc_lower", "shaft")) for o in K.parts()]
    elif shot in ("hero", "assemble", "exploded"): K.set_mode("assembled"); [K.show(o, False) for o in K.group("Cable")]
    elif shot == "wheel": K.set_mode("no_housing"); [K.show(o, True) for o in K.group("Water")]
    else:
        K.set_mode("stator"); [K.show(o, False) for o in K.group("Leads")]
        for o in K.parts():
            up, low = o.name.startswith("magnet_upper"), o.name.startswith("magnet_lower")
            if o["part"] == "stator_carrier": K.show(o, False)
            if low or up or o.name in ("disc_lower", "shaft"): K.show(o, True)
            if low or up or o.name == "disc_lower": o.driver_remove("delta_location"); o.delta_location.z = 17 if up else -15                      # gap opened for the view
            if o["part"] == "coil": K.mat(o, "Copper wire, live current")
        poles()
def live(phi, gain):
    for o in COILS: k = "ABC".index(o["phase"]); i = np.interp((8 * phi) % (2 * math.pi), np.r_[TH, 2 * math.pi], np.r_[IW[:, k], IW[:1, k]]) / np.abs(IW).max() * gain; o["cur"] = float(i); o["run"] = float(phi * 1.5 * np.sign(i) * abs(i)); o.update_tag()
def explode(e): O["MG-40"]["explode"] = float(e); O["MG-40"].update_tag()
def state(f):
    u = f / LENGTH[shot]
    if shot == "loop": stage(.30, .4, .55); ROT.rotation_euler.z = -math.radians(45) * (f - 1) / LENGTH[shot] * 2; cam(((0, 0, -4), -66, 30, 860), ((0, 0, -4), -66, 30, 860), 0)          # two pole pairs: a seamless loop
    if shot == "hero": stage(.42 * ease((u - .12) / .5), .30 * ease((u - .2) / .5), .75 * ease(u / .28)); cam(((0, 0, -42), -88, 7, 1360), ((0, 0, -42), -58, 14, 1560), ease(u))
    if shot == "wheel": stage(.36, .4, .75); ROT.rotation_euler.z = -math.radians(540) * u ** 1.6; cam(((40, -40, -78), -78, 10, 900), ((0, 0, -50), -62, 18, 1180), ease(u))
    if shot == "magnets": stage(.34, .4, .60); ROT.rotation_euler.z = -math.radians(150) * u; live(0, 0); cam(((58, -30, 2), -30, 18, 560), ((0, 0, 0), -64, 32, 1000), ease(u))
    if shot == "current": stage(.12, .12, .34); phi = math.radians(60) * u; ROT.rotation_euler.z = -phi; live(phi, 1.); cam(((0, 0, 0), -64, 32, 1000), ((40, -26, 4), -52, 26, 700), ease(u))
    if shot == "exploded": stage(.26, .3, .55); explode(1.); cam(((0, 0, -89), -64, 10, 2900), ((0, 0, -89), -40, 14, 2700), u); S.camera.rotation_quaternion = S.camera.rotation_quaternion @ __import__("mathutils").Quaternion((0, 0, 1), math.pi / 2)
    if shot == "assemble": stage(.42, .32, .70); explode(1 - ease((f - 40) / 120)); cam(((0, 0, -95), -70, 10, 4300), ((0, 0, -42), -56, 14, 1640), ease((f - 30) / 170)); S.camera.data.shift_x = mix(0, -.17, ease((f - 170) / 40))
prepare(); R.engine = "BLENDER_EEVEE"; S.eevee.taa_render_samples = samples; R.resolution_x, R.resolution_y = width, width * 9 // 16; R.image_settings.file_format = "JPEG"; R.image_settings.quality = 94; R.use_stamp_filename = False; os.makedirs(out, exist_ok=True); t0 = time.time()
for f in range(first, last + 1, step): state(f); S.frame_set(f); state(f); bpy.context.view_layer.update(); R.filepath = f"{out}/f_{f:04d}.jpg"; bpy.ops.render.render(write_still=True); print("FRAME", f, "%.1f s" % (time.time() - t0), flush=True)
