"""Text for clip 11 and the MP4 file.
.venv/bin/python 08-Blender/compose_anker_clip.py [frames dir]        Output: 11-Animations/11_anker_energy_flow.mp4

With a frames directory (from animate_anker.py) the frames are first stored without text as data/anker/clip_base.mp4. Without it the stored
clip is used, so a changed number needs prepare_anker.py and this file only. The three scenes show the principle, they are not a simulation run."""
import json, os, shutil, subprocess, sys
from PIL import Image, ImageDraw
from compose_anker import HERE, N, SUN, WATER, HOUSE, MAINS, INK, MUTE, FT, k
from PIL import ImageFont
BASE = HERE + "/data/anker/clip_base"; OUT = os.path.join(HERE, "../11-Animations/11_anker_energy_flow.mp4"); W, H = 1280, 720; font = lambda s, b=False: ImageFont.truetype(FT, s, index=1 if b else 0); FF = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
if len(sys.argv) > 1:
    d = sys.argv[1]; M = json.load(open(d + "/meta.json")); n = len([f for f in os.listdir(d) if f.startswith("f_") and f.endswith(".jpg")]); assert n == M["frames"], f"{n} of {M['frames']} frames"
    subprocess.run([FF, "-y", "-loglevel", "error", "-framerate", str(M["fps"]), "-i", d + "/f_%04d.jpg", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "13", "-preset", "slow", BASE + ".mp4"], check=True); json.dump(M, open(BASE + ".json", "w"))
M = json.load(open(BASE + ".json")); night = M["dusk"][0] + 25
SCENES = [(1, "Day", "Sun and water charge the battery. The battery supplies the house."), (night, "Night", "The water keeps charging the battery. The mains adds what is missing."), (M["cut"], "Power cut", "The battery takes over by itself. The backup circuit stays on.")]
def layer(i, on):
    """Text of one state as a transparent picture."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); _, a, b = SCENES[i]; w = max(d.textlength(a, font=font(30, True)), d.textlength(b, font=font(20))) + 36; d.rounded_rectangle([24, 22, 24 + w, 108], 12, fill=(255, 255, 255, 236)); d.text((42, 32), a, font=font(30, True), fill=INK); d.text((42, 72), b, font=font(20), fill=MUTE)
    t = "Animation, not a test"; d.rounded_rectangle([24, H - 58, 24 + d.textlength(t, font=font(21, True)) + 32, H - 20], 9, fill=(255, 255, 255, 236)); d.text((40, H - 50), t, font=font(21, True), fill=INK)
    rows = [("day", SUN, "Sun", f"{N['modules']} modules of {k(N['module_W'])} W"), ("water", WATER, "Water", f"magnet generator, {k(N['generator_W'])} W"), ("grid", HOUSE, "Battery to the house", f"up to {k(N['output_W'])} W") if on["grid"] else ("backup", HOUSE, "Battery to the backup", f"up to {k(N['backup_W'])} W"), ("mains", MAINS, "Mains", "" if on["mains"] else "off" if not on["grid"] else "not needed now")]
    pw, ph = 392, 4 * 29 + 20; x, y = W - pw - 24, H - ph - 20; d.rounded_rectangle([x, y, x + pw, y + ph], 12, fill=(255, 255, 255, 232))
    for q, (key, c, a, b) in enumerate(rows): v = on[key]; yy = y + 11 + q * 29; g = (160, 166, 171); d.ellipse([x + 16, yy + 6, x + 29, yy + 19], fill=c if v else None, outline=c if v else g, width=2); d.text((x + 41, yy + 3), a, font=font(18, True), fill=INK if v else g); d.text((x + pw - 16, yy + 4), b, font=font(16), fill=MUTE if v else g, anchor="ra")
    return im
rd = subprocess.Popen([FF, "-loglevel", "error", "-i", BASE + ".mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); wr = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(M["fps"]), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE); cache = {}; f = 0
while len(b := rd.stdout.read(W * H * 3)) == W * H * 3:
    f += 1; i = max(q for q, s in enumerate(SCENES) if f >= s[0]); on = M["active"][f - 1]; key = (i, *on.values()); cache.setdefault(key, layer(i, on)); fr = Image.frombytes("RGB", (W, H), b).convert("RGBA"); fr.alpha_composite(cache[key]); wr.stdin.write(fr.convert("RGB").tobytes())
wr.stdin.close(); wr.wait(); rd.wait(); print("CLIP", os.path.basename(OUT), f, "frames,", round(f / M["fps"], 1), "s,", round(os.path.getsize(OUT) / 1e6, 2), "MB")
