"""Shots of the whole system for the film.
Blender -b ../../08-Blender/anker_system.blend -P shots_system.py -- <shot> <out dir> <width> <samples> <first> <last> <step>
Every shot is a function of its frame, so any part can be rendered alone. Illustration, not a test."""
import bpy, math, os, sys, time
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../../08-Blender"); import mg40_lib as K, anker_lib as A
a = sys.argv[sys.argv.index("--") + 1:]; shot, out, width, samples, first, last, step = a[0], os.path.abspath(a[1]), *map(int, a[2:7])
S = bpy.context.scene; R = S.render; R.resolution_x = width; R.resolution_y = width * 9 // 16
LENGTH = dict(falls=186, night=96, morning=75, battery=78, outage=156, wide=1); CUT, DARK = 48, 14             # outage: frame in which the mains fails, frames of darkness for the eye
ease = lambda x: (lambda t: t * t * (3 - 2 * t))(max(0., min(1., x))); mix = lambda p, q, x: p + (q - p) * x
def cam(p, q, x): K.aim(S.camera, tuple(mix(u, v, x) for u, v in zip(p[0], q[0])), mix(p[1], q[1], x), mix(p[2], q[2], x), math.exp(mix(math.log(p[3]), math.log(q[3]), x)), mix(p[4], q[4], x))
def arrows(tags): [A.show(o, o["tag"] in tags) for o in A.group("Energy flow") if o.type != "CURVE"]
MODE = dict(falls=("generator", ()), night=("generator", ("water",)), morning=("system", ()), battery=("battery", ()), outage=("backup", ()), wide=("system", ()))
def state(f):
    n = LENGTH[shot]; u = f / n
    if shot == "falls": A.daylight(34, -38, 1.); cam(((-7.45, 1.2, 1.75), -106, 4, 2.9, 30), ((-6.84, .60, .58), -114, 5, 1.55, 34), ease(u))          # down along the waterfall to the generator
    if shot == "night": A.daylight(-4.2, 60, .3); A.lights(60., 6.5); cam(((-4.9, .9, .75), -118, 9, 7.6, 34), ((-5.2, .9, .72), -112, 8, 6.4, 34), ease(u))      # the stream at three in the morning
    if shot == "morning": A.daylight(mix(-2.5, 40, ease(u)), mix(-78, -14, ease(u)), 1.); cam(((-3.7, .3, .35), -128, 9, 5.2, 34), ((-3.4, .5, .45), -112, 13, 6.4, 34), ease(u))
    if shot == "battery": cam(((.62, 3.0, .32), -122, 26, 2.5, 46), ((.58, 3.0, .32), -106, 20, 1.75, 46), ease(u))
    if shot == "outage":
        on, black = f < CUT, CUT <= f < CUT + DARK; A.daylight(-5, 60, .3); A.lights(30. if on else 0. if black else 2.6, 0. if black else 6.5); [A.glow(k, 1. if on else 0.) for k in ("meter_display", "smart_meter_light")]
        cam(((1.80, 2.6, .98), -100, 7, 4.5, 40), ((3.12, 2.75, 1.08), -110, 5, 2.55, 42), ease((f - CUT - DARK) / (n - CUT - DARK)))
    if shot == "wide": A.daylight(26, -46, 1.); cam(((-2.35, .9, .55), -110, 14, 14.6, 36), ((-2.35, .9, .55), -110, 14, 14.6, 36), 0)
A.set_mode(MODE[shot][0]); arrows(MODE[shot][1]); [A.show(o, False) for o in bpy.data.objects if shot in ("falls", "night") and o.name.startswith("generator_roof")];      # without the small roof one sees the machine
A.camera(MODE[shot][0]); A.gpu(samples); R.image_settings.file_format = "JPEG"; R.image_settings.quality = 94; R.use_persistent_data = True; R.use_stamp_filename = False; S.cycles.use_animated_seed = False; os.makedirs(out, exist_ok=True); t0 = time.time()
for f in range(first, last + 1, step): state(f); S.frame_set(f); bpy.context.view_layer.update(); R.filepath = f"{out}/f_{f:04d}.jpg"; bpy.ops.render.render(write_still=True); print("FRAME", f, "%.1f s" % (time.time() - t0), flush=True)
