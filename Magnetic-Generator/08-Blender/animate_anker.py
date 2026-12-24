"""Clip 11: day, night and a power cut in the house with battery, solar modules and magnet generator. Animation, not a test and not a simulation run.
Blender -b anker_system.blend -P animate_anker.py -- <frames dir> <width> <samples> <first> <last> [step]
Writes f_0001.jpg ... without text. compose_anker_clip.py adds the text and the numbers and encodes 11-Animations/11_anker_energy_flow.mp4."""
import bpy, json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mg40_lib as K, anker_lib as A
a = sys.argv[sys.argv.index("--") + 1:]; out, width, samples, first, last = a[0], *map(int, a[1:5]); step = int(a[5]) if len(a) > 5 else 1
FPS, FRAMES = 30, 420; DUSK = (118, 168); MOVE = (222, 286); CUT = 306                                     # frames: the sun goes down, the camera goes into the room, the mains fails
S = bpy.context.scene; R = S.render; A.set_mode("flow"); A.gpu(samples); R.resolution_x = width; R.resolution_y = width * 9 // 16; R.image_settings.file_format = "JPEG"; R.image_settings.quality = 96; R.use_persistent_data = True; S.cycles.use_animated_seed = False
ease = lambda x: (lambda t: t * t * (3 - 2 * t))(max(0., min(1., x))); mix = lambda p, q, x: p + (q - p) * x
WIDE, NEAR, ROOM = ((-2.35, .9, .36), -110, 17, 14.9, 38), ((-2.35, .9, .36), -110, 17, 14.3, 38), ((1.80, 2.6, .98), -100, 7, 4.5, 40); flows = [o for o in A.group("Energy flow") if o.type != "CURVE"]
night_ = lambda f: ease((f - DUSK[0]) / (DUSK[1] - DUSK[0])); active = lambda f: {"day": night_(f) < .60, "water": True, "grid": f < CUT, "backup": True, "mains": night_(f) > .72 and f < CUT}        # which arrows are shown
def state(f):
    night = night_(f); on = active(f); A.daylight(mix(43, -3.6, night), mix(-22, 60, night), mix(1., .35, night)); cut = f >= CUT; dark = night > .72
    [A.show(o, on[o["tag"]]) for o in flows]; A.lights(3. if cut else mix(60., 26., night), 6.5 if dark else 0.); [A.glow(n, 0. if cut else 1.) for n in ("meter_display", "smart_meter_light")]
    x = ease((f - MOVE[0]) / (MOVE[1] - MOVE[0])); p, q = (WIDE, NEAR) if x == 0 else (NEAR, ROOM); w = ease(f / MOVE[0]) if x == 0 else x; K.aim(S.camera, tuple(mix(u, v, w) for u, v in zip(p[0], q[0])), mix(p[1], q[1], w), mix(p[2], q[2], w), math.exp(mix(math.log(p[3]), math.log(q[3]), w)), mix(p[4], q[4], w))
os.makedirs(out, exist_ok=True); json.dump(dict(frames=FRAMES, fps=FPS, dusk=DUSK, move=MOVE, cut=CUT, active=[active(f) for f in range(1, FRAMES + 1)]), open(out + "/meta.json", "w")); t0 = time.time()
for f in range(first, min(last, FRAMES) + 1, step): state(f); S.frame_set(f); bpy.context.view_layer.update(); R.filepath = os.path.join(os.path.abspath(out), "f_%04d.jpg" % f); bpy.ops.render.render(write_still=True); print("FRAME", f, "%.1f s" % (time.time() - t0), flush=True)
