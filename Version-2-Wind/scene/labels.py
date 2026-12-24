"""Text for the six pictures in images/. The raw pictures and the places of the labels come from pictures.py.
python labels.py <raw dir>      Needs Pillow. Every size comes from design_params.json."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); V2 = os.path.dirname(HERE); RAW = sys.argv[1]; OUT = os.path.join(V2, "images"); P = json.load(open(V2 + "/design_params.json")); G, T, E, R = P["generator"], P["tower"], P["electrical"], P["rotor"]
W, H, Q = 1920, 1080, 2; NOTE = "Concept picture. Nothing has been built or tested."                          # Q: text is drawn twice as large and scaled down
FT = next(f for f in ("/System/Library/Fonts/Helvetica.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") if os.path.exists(f)); font = lambda s, b=False: ImageFont.truetype(FT, round(s * Q), index=1 if b and FT.endswith(".ttc") else 0)
m = lambda mm, d=1: f"{mm / 1000:.{d}f} m"; n = lambda v: f"{v:,.0f}"

class Picture:
    def __init__(s, name, dark): s.im = Image.open(f"{RAW}/{name}.jpg").convert("RGB").resize((W, H), Image.LANCZOS); s.a = {k: (v[0] * W, (1 - v[1]) * H) for k, v in json.load(open(f"{RAW}/{name}.json")).items()}; s.dark = dark; s.new()
    def new(s): s.ov = Image.new("RGBA", (W * Q, H * Q), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.ov)
    def flush(s): s.im = Image.alpha_composite(s.im.convert("RGBA"), s.ov.resize((W, H), Image.LANCZOS)).convert("RGB"); s.new()
    def width(s, t, size, bold=False): return s.d.textlength(t, font=font(size, bold)) / Q
    def line(s, a, b):
        L = [(x * Q, y * Q) for x, y in (a, b)]
        if not s.dark: s.d.line(L, fill=(20, 25, 30, 200), width=round(4.6 * Q))
        s.d.line(L, fill=(255, 255, 255, 150 if s.dark else 255), width=round((1.6 if s.dark else 2.4) * Q))
    def dot(s, x, y, r=5.5): s.d.ellipse([(x - r) * Q, (y - r) * Q, (x + r) * Q, (y + r) * Q], fill="#ffffff", outline=(20, 25, 30, 255), width=round(1.4 * Q))
    def label(s, x, y, head, sub="", to=None, size=25, mid=False):
        """Head line and small lines below. x, y: upper left corner, or upper middle with mid. `to`: point or name of a place in the picture."""
        L = sub.split("\n") if sub else []; w = max([s.width(head, size, True)] + [s.width(q, size * .80) for q in L]) + 28; h = size * 1.24 + len(L) * size * 1.04 + 18; x = x - w / 2 if mid else x
        if to is not None: tx, ty = s.a[to] if isinstance(to, str) else to; x0 = min(max(tx, x + 16), x + w - 16); y0 = min(max(ty, y + 10), y + h - 10); p = (x0, y if ty < y else y + h) if ty < y or ty > y + h else (x if tx < x else x + w, y0); s.line(p, (tx, ty)); s.dot(tx, ty)
        s.d.rounded_rectangle([x * Q, y * Q, (x + w) * Q, (y + h) * Q], 10 * Q, fill=(16, 26, 37, 235) if s.dark else (255, 255, 255, 236), outline=(90, 110, 128, 255) if s.dark else None, width=round(1.2 * Q)); ink, soft = ((244, 247, 249), (176, 190, 201)) if s.dark else ((20, 25, 30), (70, 80, 88)); s.d.text(((x + 14) * Q, (y + 9) * Q), head, font=font(size, True), fill=ink); [s.d.text(((x + 14) * Q, (y + 11 + size * 1.22 + i * size * 1.04) * Q), q, font=font(size * .80), fill=soft) for i, q in enumerate(L)]
    def inset(s, name, crop, x, y, w, to, title):
        """Close-up with a white frame and a line to its place."""
        im = Image.open(f"{RAW}/{name}.jpg").convert("RGB"); k = im.width / W; im = im.crop([round(c * k) for c in crop]); h = round(w * im.height / im.width); tx, ty = s.a[to]; s.line((min(max(tx, x - 6), x + w + 6), min(max(ty, y - 6), y + h + 6)), (tx, ty)); s.dot(tx, ty); s.flush(); s.im.paste(Image.new("RGB", (w + 12, h + 12), "white"), (x - 6, y - 6)); s.im.paste(im.resize((w, h), Image.LANCZOS), (x, y)); s.label(x + 10, y + h - 50, title, size=21); return lambda px, py: (x + (px - crop[0]) * w / (crop[2] - crop[0]), y + (py - crop[1]) * w / (crop[2] - crop[0]))
    def save(s, name):
        w = s.width(NOTE, 18) + 28; s.d.rounded_rectangle([20 * Q, (H - 52) * Q, (20 + w) * Q, (H - 20) * Q], 8 * Q, fill=(16, 26, 37, 215) if s.dark else (255, 255, 255, 214)); s.d.text((34 * Q, (H - 46) * Q), NOTE, font=font(18), fill=(176, 190, 201) if s.dark else (70, 80, 88)); s.flush(); s.im.save(f"{OUT}/{name}.png", optimize=True); print("PICTURE", name, f"{os.path.getsize(f'{OUT}/{name}.png') / 1e6:.1f} MB")

Picture("field", False).save("01_wind_generator"); Picture("rotor", True).save("02_rotor_and_generator"); Picture("storm", True).save("05_storm")

c = Picture("exploded", True); half = G["magnets_total"] // 2; top, low = 96, 846
for k, y, head, sub in (("wheel_hub", low, "Wheel hub", "from a car trailer"), ("rotor_disc_rear", top, "Steel disc", f"{G['disc_od']:.0f} mm, turns"), ("magnet_rear", low, f"{half} magnets", "46 x 30 x 10 mm"), ("holder_rear", top, "Magnet holder", "3D printed"), ("coil", low, "12 copper coils", "stand still, cast in resin"), ("stator_carrier", top, "Coil ring", "3D printed"), ("holder_front", low, "Magnet holder", "3D printed"), ("magnet_front", top, f"{half} magnets", "north red, south blue"), ("rotor_disc_front", low, "Steel disc", f"{G['disc_od']:.0f} mm, turns")):
    a = c.a[f"{k}_{'top' if y == top else 'bottom'}"]; c.label(min(max(a[0], 140), W - 130), y, head, sub, a, 24, True)
c.save("03_generator_exploded")

c = Picture("blade", True); cuts = R["segment_cuts"]; y = max(c.a[f"piece_{i}"][1] for i in range(1, 6)) + 16
for i in range(1, 6): c.label(c.a[f"piece_{i}"][0], y, f"Piece {i}", f"{cuts[i] - cuts[i - 1]:.0f} mm long", None, 21, True)
c.label(1592, 60, "One blade", f"{m(cuts[-1] - cuts[0], 2)} long, 3 blades in all"); c.label(1390, 790, "Core of carbon tubes", "carries the load, pieces slide on"); c.save("04_blade_segments")

c = Picture("system", False); h = c.inset("head", (330, 150, 1470, 1070), 560, 40, 470, "generator", "Close-up"); b = c.inset("battery", (420, 200, 1600, 960), 1360, 40, 520, "battery", "Close-up")
c.label(1056, 40, "Wind generator", f"rotor {m(R['diameter'])},\naxis {m(T['hub_height'])} high", h(1060, 520), 23); c.label(232, 60, "Tail", "turns the rotor into the wind,\nin a storm out of it", h(480, 560), 23)
c.label(1206, 168, "Converter", "", b(640, 330), 21); c.label(1392, 396, "Buffer battery", "", b(760, 850), 21); c.label(1590, 396, "Anker battery", "", b(1280, 720), 21)
c.label(30, 470, "Mast", "4 ropes, tilts down", "mast", 23); c.label(30, 640, "Box", "rectifier, controller,\nheater for surplus", "box", 23); c.label(560, 1012, "Four solar modules", "", (c.a["modules"][0] - 60, 960), 23); c.label(1420, 996, "House", "cut open for the view", (1560, 930), 23); c.save("06_system")
