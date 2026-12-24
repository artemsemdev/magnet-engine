"""Raw pictures and label positions of the Anker scene.
Blender -b anker_system.blend -P render_anker.py -- <out dir> <width> <samples> <modes, comma separated or all>
Writes <file>_raw.jpg and <file>_anchors.json; compose_anker.py adds labels and writes the pictures to 10-Renders/."""
import bpy, json, os, sys, time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as project
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import anker_lib as A
out, width, samples, modes = sys.argv[sys.argv.index("--") + 1:][:4]; S = bpy.context.scene; R = S.render; modes = list(A.FILES) if modes == "all" else modes.split(","); os.makedirs(out, exist_ok=True)
R.resolution_x = int(width); R.resolution_y = int(int(width) * .625); R.image_settings.file_format = "JPEG"; R.image_settings.quality = 96; R.use_stamp_filename = False; A.gpu(int(samples))
for m in modes:
    t = time.time(); A.set_mode(m); A.camera(m); S.frame_set(9); bpy.context.view_layer.update(); f = os.path.join(os.path.abspath(out), A.FILES[m]); R.filepath = f + "_raw.jpg"; bpy.ops.render.render(write_still=True)
    json.dump({k: [round(q, 5) for q in project(S, S.camera, Vector(v))] for k, v in json.loads(S["anchors"]).items()}, open(f + "_anchors.json", "w")); print("RENDER", m, "%.1f s" % (time.time() - t))
