"""Add titles, live charts and the honesty line to the rendered frames and encode MP4 files.
.venv/bin/python compose_videos.py <frames root> [clip ...]     Output: 11-Animations/*.mp4.  All curves come from 05-Simulations through data/scene.json."""
import glob, json, math, os, subprocess, sys; sys.dont_write_bytecode = True
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "../11-Animations"); os.makedirs(OUT, exist_ok=True); D = json.load(open(HERE + "/data/scene.json")); W = D["waves"]; TH = np.array(W["th"]); E = np.array(W["E"]); I = np.array(W["I"]); TQ = np.array(W["T"]); PT = D["series"]["point"]
plt.rcParams.update({"font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e3e6e8", "axes.axisbelow": True})
FT = "/System/Library/Fonts/Helvetica.ttc"; font = lambda s, b=False: ImageFont.truetype(FT, s, index=1 if b else 0); INK = (20, 25, 30); MUTE = (70, 80, 88)
A, B, C = "#e39a1b", "#1b9e8f", "#8457c4"; PX, PY, PW = 862, 150, 384
HONEST = "Illustration from CAD and simulation, not a test. Water turns the machine. The magnets are not an energy source."
wave = lambda y, th: np.interp(np.mod(th, 2 * math.pi), np.r_[TH, 2 * math.pi], np.r_[y, y[:1]])
class Chart:
    """Static chart image plus the pixel position of data points, so that the marker can move without redrawing."""
    def __init__(s, h, xlim, ylims, curves, xlabel, ylabels, vlines=()):
        f, ax = plt.subplots(len(ylims), 1, figsize=(PW / 100, h / 100), dpi=100, sharex=True, squeeze=False); s.ax = ax[:, 0]; f.patch.set_alpha(0)
        for k, a in enumerate(s.ax):
            a.set_xlim(*xlim); a.set_ylim(*ylims[k]); a.set_ylabel(ylabels[k]); a.patch.set_alpha(0)
            for q in curves:
                if q["ax"] == k: a.plot(q["x"], q["y"], color=q["c"], lw=1.8, label=q.get("label"))
            if any(q.get("label") for q in curves if q["ax"] == k): a.legend(frameon=False, fontsize=8, loc="upper right", ncols=3, bbox_to_anchor=(1.02, 1.2))
            for y, t in [v[1:] for v in vlines if v[0] == k]: a.axhline(y, color="#888", lw=1, ls="--"); a.text(xlim[0] if t[0] == "<" else xlim[1], y - (.035 * (ylims[k][1] - ylims[k][0]) if t[0] == "_" else 0), " " + t.strip("<_") + " ", ha="left" if t[0] == "<" else "right", va="bottom" if t[0] != "_" else "top", fontsize=8, color="#555")
        s.ax[-1].set_xlabel(xlabel); f.tight_layout(pad=.7); f.canvas.draw(); s.h = h; s.im = Image.fromarray(np.asarray(f.canvas.buffer_rgba()).copy()); s.tr = [a.transData.frozen() for a in s.ax]; s.box = [a.get_window_extent().frozen() for a in s.ax]; plt.close(f)
    def draw(s, im, d, y0, x, dots):
        im.alpha_composite(s.im, (PX, y0))
        for k, b in enumerate(s.box): px = PX + s.tr[k].transform((x, 0))[0]; d.line([(px, y0 + s.h - b.y1), (px, y0 + s.h - b.y0)], fill=(30, 35, 40, 200), width=1)
        for k, y, c in dots: p = s.tr[k].transform((x, y)); q = (PX + p[0], y0 + s.h - p[1]); d.ellipse([q[0] - 4.5, q[1] - 4.5, q[0] + 4.5, q[1] + 4.5], fill=c, outline="white")
def panel(d, h): d.rounded_rectangle([PX - 14, PY - 14, PX + PW + 12, PY + h], 14, fill=(255, 255, 255, 232))
def lines(d, y, rows, size=17):
    for a, b in rows: d.text((PX + 4, y), a, font=font(size), fill=MUTE); d.text((PX + PW - 6, y), b, font=font(size, True), fill=INK, anchor="ra"); y += int(size * 1.6)
    return y
two = np.linspace(0, 4 * math.pi, 400); deg = two / 8 * 180 / math.pi
def c_start(m):
    r = PT["rpm"]; c = Chart(230, (0, 2), [(0, 1000)], [dict(ax=0, x=m["t"], y=m["rpm"], c="#1f6f8b")], "time, s", ["speed, rpm"], [(0, r, "_working speed %d rpm" % r)])
    def f(im, d, i): panel(d, 330); c.draw(im, d, PY, m["t"][i], [(0, m["rpm"][i], "#1f6f8b")]); lines(d, PY + 245, [("Time", "%.2f s" % m["t"][i]), ("Speed, rounded", "%d rpm" % (5 * round(m["rpm"][i] / 5)))])
    return f
OUTPUT = ("After the rectifier", "%d W, %.1f V, %.1f A" % (PT["dc_w"], PT["volts"], PT["amps"]))
def c_rotation(m):
    def f(im, d, i): panel(d, 262); lines(d, PY + 8, [("Speed", "%d rpm" % PT["rpm"]), ("Shaft power", "%.0f W" % PT["shaft_w"]), ("Shaft torque", "%.2f N·m" % PT["torque_Nm"]), ("After the rectifier", "%d W" % PT["dc_w"]), ("Voltage, current", "%.1f V, %.1f A" % (PT["volts"], PT["amps"])), ("Water", "%.1f L/s, %.0f m drop" % (PT["water_l_s"], PT["static_drop_m"])), ("Rotor in reality", "20 times faster")], 18)
    return f
def chart3(y, unit, lab): return Chart(250, (0, 90), [(-1.15 * np.abs(y).max(), 1.15 * np.abs(y).max())], [dict(ax=0, x=deg, y=wave(y[:, k], two), c=q, label="phase " + "ABC"[k]) for k, q in enumerate((A, B, C))], "rotor angle, degrees", [lab])
ang = lambda m, i: (m["phi"][i] * 180 / math.pi) % 90
def c_magnets(m):
    c = chart3(E, "V", "phase voltage, V")
    def f(im, d, i): panel(d, 370); c.draw(im, d, PY, ang(m, i), [(0, wave(E[:, k], 8 * m["phi"][i]), q) for k, q in enumerate((A, B, C))]); lines(d, PY + 262, [("Magnets per rotor", "16"), ("Coils", "12, each %d turns" % PT["turns"]), ("Gap opened for the view", "16 mm")])
    return f
def c_field(m):
    va = E[:, 0] / 4; lam = np.cos(two); c = Chart(330, (0, 90), [(-1.2, 1.2), (-1.2 * np.abs(va).max(), 1.2 * np.abs(va).max())], [dict(ax=0, x=deg, y=lam, c="#c0392b"), dict(ax=1, x=deg, y=wave(va, two), c=A)], "rotor angle, degrees", ["flux, share of peak", "coil voltage, V"])
    def f(im, d, i): th = 8 * m["phi"][i]; panel(d, 432); c.draw(im, d, PY, ang(m, i), [(0, math.cos(th), "#c0392b"), (1, wave(va, th), A)]); lines(d, PY + 344, [("Peak field in the gap", "%.2f T" % D["field"]["peak"]), ("Red up, blue down", ""), ("Voltage follows the change", "")], 16)
    return f
def c_current(m):
    c = chart3(I, "A", "phase current, A")
    def f(im, d, i): panel(d, 370); c.draw(im, d, PY, ang(m, i), [(0, wave(I[:, k], 8 * m["phi"][i]), q) for k, q in enumerate((A, B, C))]); lines(d, PY + 262, [("Orange", "counterclockwise"), ("Blue", "clockwise"), OUTPUT])
    return f
def c_slow(m):
    c = Chart(330, (0, 90), [(-1.15 * np.abs(I).max(), 1.15 * np.abs(I).max()), (0, 1.1 * TQ.max())], [dict(ax=0, x=deg, y=wave(I[:, k], two), c=q, label="phase " + "ABC"[k]) for k, q in enumerate((A, B, C))] + [dict(ax=1, x=deg, y=wave(TQ, two), c="#1f6f8b")], "rotor angle, degrees", ["current, A", "torque, N·m"])
    def f(im, d, i): th = 8 * m["phi"][i]; panel(d, 420); c.draw(im, d, PY, ang(m, i), [(0, wave(I[:, k], th), q) for k, q in enumerate((A, B, C))] + [(1, wave(TQ, th), "#1f6f8b")]); lines(d, PY + 344, [("The current brakes the rotor.", ""), ("Water has to supply this torque.", "")], 16)
    return f
def c_load(m):
    q = D["series"]["load"]; c = Chart(330, (0, q["end_s"]), [(700, 1800), (0, 68)], [dict(ax=0, x=m["t"], y=m["rpm"], c="#1f6f8b"), dict(ax=1, x=m["t"], y=m["v_dc"], c="#2f9e5b")], "time, s", ["speed, rpm", "DC voltage, V"], [(1, PT["input_max_V"], "<%.0f V, limit of the battery input" % PT["input_max_V"])])
    def f(im, d, i): panel(d, 440); c.draw(im, d, PY, m["t"][i], [(0, m["rpm"][i], "#1f6f8b"), (1, m["v_dc"][i], "#2f9e5b")]); lines(d, PY + 344, [("Speed, rounded", "%d rpm" % (5 * round(m["rpm"][i] / 5))), ("DC voltage", "%.0f V" % m["v_dc"][i]), ("Battery takes power", "no" if q["off_s"] <= m["t"][i] < q["on_s"] else "yes")], 17)
    return f
def c_assembly(m, rev=False):
    def f(im, d, i):
        k = max(q["step"] for q in m["steps"] if q["frame"] <= i + 1); y = 128
        for q in m["steps"]:
            on = q["step"] == k; done = q["step"] < k; d.text((40, y), str(q["step"]), font=font(17, on), fill=INK if on or done else (120, 130, 137)); d.text((72, y), q["title"], font=font(17, on), fill=INK if on else MUTE if done else (120, 130, 137)); y += 29
    return f
CLIPS = {"assembly": ("01_assembly", "Assembly", "Order of the assembly steps, parts from the CAD model", c_assembly), "disassembly": ("02_disassembly", "Disassembly", "The same steps in reverse order", c_assembly), "start": ("03_start", "Start", "Water on at 0 s, battery connected. Shown 5 times slower", c_start),
    "rotation": ("04_rotation", "Running at %d W" % PT["dc_w"], "Housing hidden. Shown 20 times slower", c_rotation), "magnets_coils": ("05_magnets_and_coils", "Magnets pass the coils", "Upper rotor hidden. Shown 100 times slower", c_magnets), "field": ("06_field_change", "The field through one coil changes", "Field in the middle of the gap. Shown 200 times slower", c_field),
    "current": ("07_current", "Current in the coils", "Three phases at %d W. Shown 200 times slower" % PT["dc_w"], c_current), "load": ("09_speed_under_load", "Speed with and without load", "Water constant. The battery takes no power from %.0f to %.0f s. Rotor shown 30 times slower" % (D["series"]["load"]["off_s"], D["series"]["load"]["on_s"]), c_load), "slow_motion": ("10_slow_motion", "Slow motion", "Upper magnets lifted 16 mm. Shown 400 times slower", c_slow)}
def make(root, clip):
    src = os.path.join(root, "assembly" if clip == "disassembly" else clip); fs = sorted(glob.glob(src + "/f_*.jpg")); m = json.load(open(src + "/meta.json")); assert len(fs) == m["frames"], (clip, len(fs), m["frames"]); name, title, sub, fn = CLIPS[clip]; draw = fn(m); order = list(range(len(fs))); order = order[::-1] if clip == "disassembly" else order; w, h = Image.open(fs[0]).size
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(m["fps"]), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium", "-movflags", "+faststart", os.path.join(OUT, name + ".mp4")], stdin=subprocess.PIPE)
    for i in order:
        im = Image.open(fs[i]).convert("RGBA"); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); d.rounded_rectangle([26, 24, 54 + max(d.textlength(title, font=font(34, True)), d.textlength(sub, font=font(18))), 110], 12, fill=(255, 255, 255, 205)); d.text((40, 34), title, font=font(34, True), fill=INK); d.text((40, 78), sub, font=font(18), fill=(40, 48, 54)); draw(ov, d, i); d.text((40, h - 38), HONEST, font=font(15), fill=(35, 42, 48)); im = Image.alpha_composite(im, ov).convert("RGB"); p.stdin.write(im.tobytes())
        if i == len(fs) // 2: im.save(os.path.join(root, clip + "_mid.png"))
    p.stdin.close(); assert p.wait() == 0; print(name, len(fs), "frames, %.1f MB" % (os.path.getsize(os.path.join(OUT, name + ".mp4")) / 1e6))
if __name__ == "__main__":
    for c in sys.argv[2:] or CLIPS: make(sys.argv[1], c)
