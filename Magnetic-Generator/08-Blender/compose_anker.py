"""Labels, insets and the energy panel for the pictures 12 to 17.
.venv/bin/python 08-Blender/compose_anker.py [raw dir] [out dir]      Default: 08-Blender/data/anker -> 10-Renders

The raw pictures and the label positions come from render_anker.py. Every number comes from data/anker_scene.json (prepare_anker.py),
so after a change of the simulation run prepare_anker.py and this file. No new rendering is needed."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(HERE + "/data/anker_scene.json")); N, PARTS = D["numbers"], D["parts"]; W, H = 1920, 1200; Q = 2                    # Q: labels are drawn twice as large and scaled down
FT = "/System/Library/Fonts/Helvetica.ttc"; font = lambda s, b=False: ImageFont.truetype(FT, round(s * Q), index=1 if b else 0); INK, MUTE = (20, 25, 30), (70, 80, 88)
SUN, WATER, HOUSE, MAINS, NONE = "#e0911a", "#2f86dc", "#2fa35a", "#7d5bb8", "#5b6770"; k = lambda v: f"{v:,.0f}"
NOTE = "Concept picture. Nothing has been built or tested."; DROP = f"The drop is not to scale: {N['drop_m']:.0f} m in reality."

class Canvas:
    def __init__(s, raw, anchors): s.im = Image.open(raw).convert("RGB").resize((W, H), Image.LANCZOS); s.ov = Image.new("RGBA", (W * Q, H * Q), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.ov); s.a = {n: (v[0] * W, (1 - v[1]) * H) for n, v in json.load(open(anchors)).items()}
    def box(s, x, y, w, h, r=10, fill=(255, 255, 255, 236)): s.d.rounded_rectangle([x * Q, y * Q, (x + w) * Q, (y + h) * Q], r * Q, fill=fill)
    def text(s, x, y, t, size, bold=False, fill=INK, anchor="la"): s.d.text((x * Q, y * Q), t, font=font(size, bold), fill=fill, anchor=anchor)
    def width(s, t, size, bold=False): return s.d.textlength(t, font=font(size, bold)) / Q
    def line(s, pts, w=2.4):
        P = [(x * Q, y * Q) for x, y in pts]; s.d.line(P, fill=(20, 25, 30, 235), width=round((w + 2.4) * Q), joint="curve"); s.d.line(P, fill=(255, 255, 255, 255), width=round(w * Q), joint="curve")
    def dot(s, x, y, c="#ffffff", r=6.5): s.d.ellipse([(x - r) * Q, (y - r) * Q, (x + r) * Q, (y + r) * Q], fill=c, outline=(20, 25, 30, 255), width=round(1.6 * Q))
    def label(s, x, y, head, sub="", to=None, color=None, size=25):
        """Box with its upper left corner at x, y; `to` = point or anchor names the leader lines go to."""
        subs = sub.split("\n") if sub else []; w = max([s.width(head, size, True)] + [s.width(q, size * .80) for q in subs]) + 28 + (12 if color else 0); h = size * 1.24 + len(subs) * size * 1.04 + 18
        for t in ([to] if isinstance(to, (str, tuple)) else to or []):
            tx, ty = s.a[t] if isinstance(t, str) else t; x0, y0 = min(max(tx, x + 16), x + w - 16), min(max(ty, y + 10), y + h - 10); x0, y0 = (x0, y if ty < y else y + h) if ty < y or ty > y + h else ((x if tx < x else x + w), y0); s.line([(x0, y0), (tx, ty)]); s.dot(tx, ty, color or "#ffffff")
        s.box(x, y, w, h)
        if color: s.d.rounded_rectangle([(x + 9) * Q, (y + 11) * Q, (x + 14.5) * Q, (y + h - 11) * Q], 2.5 * Q, fill=color)
        x += 26 if color else 14; s.text(x, y + 9, head, size, True); [s.text(x, y + 11 + size * 1.22 + i * size * 1.04, q, size * .80, fill=MUTE) for i, q in enumerate(subs)]; return w, h
    def foot(s, t=NOTE): w = s.width(t, 19) + 28; s.box(20, H - 54, w, 34, 8, (255, 255, 255, 214)); s.text(34, H - 47, t, 19, fill=MUTE)
    def inset(s, im, x, y, w, to, title):
        """Close-up picture with a white frame and a line to its place in the scene."""
        h = round(w * im.height / im.width); tx, ty = s.a[to] if isinstance(to, str) else to; x0 = min(max(tx, x + 30), x + w - 30); s.line([(x0, y - 6), (tx, ty)], 3); s.dot(tx, ty); s.flush(); s.im.paste(Image.new("RGB", (w + 12, h + 12), "white"), (x - 6, y - 6)); s.im.paste(im.resize((w, h), Image.LANCZOS), (x, y)); s.label(x + 10, y + h - 50, title, size=21)
    def flush(s): o = s.ov.resize((W, H), Image.LANCZOS); s.im = Image.alpha_composite(s.im.convert("RGBA"), o).convert("RGB"); s.ov = Image.new("RGBA", (W * Q, H * Q), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.ov)
    def save(s, f): s.flush(); s.im.save(f, optimize=True)

def energy_panel(c, x, y, w):
    """One year of the house as a bar: what the battery system delivers and what the mains adds."""
    c.box(x, y, w, 238, 14); c.text(x + 26, y + 20, f"One year in the simulation: the house uses {k(N['house_kwh'])} kWh", 28, True); t = f"{N['share_pct']:.0f} % from sun and water"; c.text(x + w - 26, y + 20, t, 28, True, HOUSE, "ra"); L = w - 52; x0 = x + 26
    for v, col, a, b in ((N["solar_alone_kwh"], SUN, k(N["solar_alone_kwh"]) + " kWh", "four solar modules"), (N["generator_adds_kwh"], WATER, k(N["generator_adds_kwh"]) + " kWh", "generator adds"), (N["mains_kwh"], MAINS, k(N["mains_kwh"]) + " kWh", "still from the mains")):
        q = L * v / N["house_kwh"]; c.d.rectangle([x0 * Q, (y + 74) * Q, (x0 + q - 3) * Q, (y + 118) * Q], fill=col); c.text(x0, y + 128, a, 25, True); c.text(x0, y + 158, b, 20, fill=MUTE); x0 += q
    c.text(x + 26, y + 198, f"{N['case']}. By place {k(N['lowest'])} to {k(N['highest'])} kWh from sun and water. Hourly simulation with 20 years of weather data, not a test.", 18.5, fill=MUTE)

def system(c, raw):
    c.inset(raw("generator").crop((330, 560, 1310, 1172)), 560, 800, 528, "generator_top", "Generator at the stream"); c.inset(raw("battery").crop((240, 150, 1720, 1075)), 1180, 800, 528, "battery_front", "Battery in the house, not in the sun")
    c.label(1330, 12, "House", "cut open for the view", size=22); c.label(560, 380, "Four solar modules", "facing south, 35 degrees", (870, 520)); c.label(400, 215, "Water intake", DROP.replace(": ", ":\n"), "intake"); c.foot()
def battery(c, raw):
    c.inset(raw("battery_right").crop((330, 180, 1560, 1010)), 1150, 756, 640, (1494, 610), "Right side"); X, Y, s_ = 1150, 756, 640 / 1230; at = lambda n: (lambda p: (X + (p[0] - 330) * s_, Y + (p[1] - 180) * s_))(c.right[n])
    c.label(1560, 860, "To the energy socket", "and the meter", at("grid_terminal"), size=20); c.label(1560, 1010, "Backup circuit", "stays on in a power cut", at("backup_terminal"), size=20)
    c.label(610, 160, "1, 2, 3: solar modules", "modules 3 and 4 share input 3", "input_1", SUN); c.label(620, 760, "4: magnet generator", "", "input_4", WATER); c.label(80, 170, "Surge arrester and damper", "in the line of the generator", "arrester"); c.label(900, 860, "Earth screw", "", "earth_screw", size=21); c.label(1480, 420, f"Battery with inverter, {k(N['battery_Wh'])} Wh", "light bar shows the charge", "battery_front"); c.foot()
def connection_box(c, raw):
    c.label(330, 96, "Trip resistor", "1 ohm, 100 W", "resistor"); c.label(590, 96, "Thyristor", "", "thyristor"); c.label(790, 96, "4 capacitors", "1,000 µF each", "bus_plus"); c.label(1010, 96, "Fuse", PARTS["F1"].split(" g")[0], (c.a["fuse"][0], c.a["fuse"][1] - 105)); c.label(1140, 96, "Isolator", "2 poles", (c.a["isolator"][0], c.a["isolator"][1] - 100)); c.label(1310, 96, "Controller", "opens and closes the water", (c.a["controller"][0], c.a["controller"][1] - 110))
    c.label(20, 560, "Bridge rectifier", "three-phase, on\nthe metal plate", "bridge"); c.label(700, 1022, "Trip board", "limits the voltage", (c.a["trip_board"][0], c.a["trip_board"][1] + 60))
    y = 1022; c.label(330, y, "Generator", "three wires", (c.a["gland_generator"][0], 985), WATER); c.label(540, y, "Earth rod", "", (c.a["gland_earth"][0], 985)); c.label(900, y, "To the battery", "input 4", [(c.a["gland_plus"][0], 985), (c.a["gland_minus"][0], 985)], HOUSE); c.label(1150, y, "To the house", "24 V, lamp", (c.a["gland_supply"][0], 985)); c.label(1350, y, "Two water valves", "close without 24 V", (c.a["gland_valve"][0], 985), WATER); c.label(1612, y, "Two coil sensors", "too hot: water off", (c.a["gland_sensors"][0], 985)); c.foot("Concept picture, cover removed. Nothing has been built or tested.")
def energy_flow(c, raw):
    c.label(560, 250, "Sun", f"{N['modules']} modules of {k(N['module_W'])} W", (905, 430), SUN); c.label(330, 105, "Water", f"{N['water_L_s']:.1f} L/s, {N['drop_m']:.0f} m drop", "intake", WATER); c.label(40, 880, "Magnet generator", f"{k(N['generator_W'])} W, also at night\nstops in hard frost", "generator_top", WATER); c.label(1120, 40, "Battery", f"{k(N['battery_Wh'])} Wh", "battery_top", HOUSE); c.label(1600, 150, "House", f"up to {k(N['output_W'])} W\nfrom the battery", "house_socket", HOUSE); c.label(1345, 640, "Backup circuit", "table lamp, router, refrigerator", "backup_flow", HOUSE); c.label(1010, 300, "Mains", "adds the rest", "mains_flow", MAINS)
    energy_panel(c, 560, 850, 1320); c.foot(NOTE)
def generator(c, raw):
    c.label(1000, 60, "Pipe is shortened here", f"{N['drop_m']:.0f} m drop in reality", (c.a["break_symbol"][0] + 60, c.a["break_symbol"][1] - 6), WATER); c.label(70, 600, "Two motorized valves", "close without power", ["motor_valve_B", "motor_valve_A"]); c.label(60, 800, "Hand valve", "one for each nozzle", "hand_valve"); c.label(920, 1040, "Magnet generator", f"{k(N['generator_W'])} W at {k(N['generator_rpm'])} rpm", "generator", WATER); c.label(1600, 560, "Connection box", "rectifier, protection, controller", "box"); c.label(1120, 880, "Earth rod", "", "earth_rod", size=21); c.foot(NOTE + " " + DROP)
def backup(c, raw):
    c.label(1010, 32, "Mains off", "meter and other sockets are dead", "meter_front", MAINS); c.label(60, 560, "The battery takes over by itself", f"full battery, 100 W: about {int(N['outage_h']['100'])} h without sun and water\nonly the 30 % reserve left: about {N['outage_h_reserve_30']['100']:.0f} h, estimate", "battery_front", HOUSE); y = 1010; c.label(860, y, "On the backup circuit", "table lamp, router, refrigerator\nand the 24 V supply of the water valves", ["backup_strip"], HOUSE); c.label(676, 545, "24 V supply", "with buffer battery", (c.a["supply"][0] - 8, c.a["supply"][1] + 12), size=21); c.label(1056, 304, "Lamp", "on = all is well", (c.a["fault_lamp"][0] + 17, c.a["fault_lamp"][1] + 3), size=21); c.label(1560, 560, "No power", "", "house_socket", MAINS, 21); c.foot(NOTE + " Hours are calculated.")
JOBS = {"system": (system, "12_anker_system"), "battery": (battery, "13_anker_battery"), "box": (connection_box, "14_connection_box"), "flow": (energy_flow, "15_energy_flow"), "generator": (generator, "16_generator_at_stream"), "backup": (backup, "17_night_or_power_cut")}

if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else HERE + "/data/anker"; out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "../10-Renders"); os.makedirs(out, exist_ok=True)
    name = {**{m: f for m, (_, f) in JOBS.items()}, "battery_right": "13_anker_battery_right"}; raw = lambda m: Image.open(f"{src}/{name[m]}_raw.jpg").convert("RGB").resize((W, H), Image.LANCZOS)
    for m, (fn, f) in JOBS.items():
        c = Canvas(f"{src}/{f}_raw.jpg", f"{src}/{f}_anchors.json"); c.right = {n: (v[0] * W, (1 - v[1]) * H) for n, v in json.load(open(f"{src}/{name['battery_right']}_anchors.json")).items()}; fn(c, raw); c.save(f"{out}/{f}.png"); print("PICTURE", f)
