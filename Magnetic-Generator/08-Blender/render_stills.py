"""Still renders of the display modes.  Blender -b MG-40.blend -P render_stills.py -- <out dir> <width> <samples> <engine: cycles|eevee> <modes, comma separated or all>"""
import bpy, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mg40_lib as K
out, width, samples, engine, modes = sys.argv[sys.argv.index("--") + 1:][:5]; S = bpy.context.scene; modes = K.MODES if modes == "all" else modes.split(","); R = S.render
R.resolution_x = int(width); R.resolution_y = int(int(width) * .625); R.image_settings.file_format = "PNG"; R.use_stamp_filename = False      # no private path in the pictures
if engine == "cycles":
    R.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices(); [setattr(d, "use", d.type != "CPU") for d in p.devices]; S.cycles.device = "GPU"; S.cycles.samples = int(samples); S.cycles.use_denoising = True; S.cycles.transparent_max_bounces = 48; S.cycles.max_bounces = 10
else: R.engine = "BLENDER_EEVEE"; S.eevee.taa_render_samples = int(samples)
for m in modes:
    t = time.time(); K.set_mode(m); K.aim(S.camera, *K.VIEWS[m]); fl = bpy.data.objects["Floor"]; fl.hide_render = m not in ("assembled", "transparent", "section", "electrical", "printed", "water"); bpy.context.view_layer.update()
    R.filepath = os.path.join(os.path.abspath(out), "%02d_%s.png" % (K.MODES.index(m) + 1, m)); bpy.ops.render.render(write_still=True); print("RENDER", m, "%.1f s" % (time.time() - t))
