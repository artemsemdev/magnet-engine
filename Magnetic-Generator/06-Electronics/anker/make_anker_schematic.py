"""Draws how the MG-40 generator and the solar modules connect to the Anker SOLIX Solarbank 4 E5000 Pro (anker-schematic.svg/.png) and writes anker-netlist.csv.
The netlist is checked: every net needs at least two pins. The trip board is also calculated (trip_check)."""
import csv, math, os
from collections import defaultdict
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle
HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = [("G1", "MG-40 generator, star", "24 turns x 10 strands", {"A": "PH_A", "B": "PH_B", "C": "PH_C", "FRAME": "PE_SITE"}),
    ("D1", "Three-phase bridge module, silicon", "25 A 200 V or more, on metal plate", {"~1": "PH_A", "~2": "PH_B", "~3": "PH_C", "+": "BUS+", "-": "BUS-"})]
PARTS += [(f"C{i}", "Electrolytic capacitor", "1000 uF 100 V", {"+": "BUS+", "-": "BUS-"}) for i in (1, 2, 3, 4)]
PARTS += [("R1", "Discharge resistor", "10 kohm 1 W", {"1": "BUS+", "2": "BUS-"}),
    ("R2", "Trip resistor", "1 ohm 100 W, on metal plate", {"1": "BUS+", "2": "TRIP_A"}), ("Q2", "Thyristor", "800 V, 13 A average, gate 32 mA at 25 C, 47 mA at -10 C (BT152-800R)", {"A": "TRIP_A", "G": "GATE", "K": "BUS-"}),
    ("R3", "Resistor", "47 kohm 0.1 %", {"1": "BUS+", "2": "REF"}), ("R4", "Resistor", "2.0 kohm 0.1 %", {"1": "REF", "2": "TRIM"}), ("RV1", "Trimmer, 25 turns", "500 ohm", {"1": "TRIM", "2": "BUS-"}), ("C5", "Film capacitor", "100 nF", {"1": "REF", "2": "BUS-"}),
    ("U1", "Shunt reference", "TL431B", {"REF": "REF", "K": "Z_LOW", "A": "BUS-"}), ("D2", "Zener diode", "24 V 0.5 W", {"A": "Z_LOW", "K": "Z_HIGH"}), ("R5", "Resistor", "2.2 kohm 1 W", {"1": "Z_HIGH", "2": "BASE"}), ("R6", "Resistor", "470 ohm", {"1": "BUS+", "2": "BASE"}),
    ("Q3", "PNP transistor", "MPSA92, 300 V", {"E": "BUS+", "B": "BASE", "C": "COL"}), ("R7", "Resistor", "1.0 kohm 3 W", {"1": "COL", "2": "GATE"}), ("R8", "Resistor", "1 kohm", {"1": "GATE", "2": "BUS-"}),
    ("F1", "Solar fuse 10 x 38 mm with holder", "10 A gPV", {"1": "BUS+", "2": "GEN_F"}), ("Q1", "DC isolator, 2 poles, no polarity", "16 A, 100 V DC or more", {"1": "GEN_F", "2": "IN4+", "3": "BUS-", "4": "IN4-"}),
    ("C6", "Damper capacitor, at the Anker", "470 uF 100 V", {"+": "IN4+", "-": "DAMP"}), ("R9", "Damper resistor", "0.33 ohm 5 W", {"1": "DAMP", "2": "IN4-"}), ("SA1", "Surge arrester DC, at the Anker", "60 V class", {"+": "IN4+", "-": "IN4-", "PE": "PE"}),
    ("R10", "Resistor", "6.8 kohm 1 W 0.1 %", {"1": "BUS+", "2": "SENSE"}), ("R11", "Resistor", "1.0 kohm 0.1 %", {"1": "SENSE", "2": "BUS-"}), ("D3", "Zener diode, if R11 opens", "15 V 0.5 W", {"A": "BUS-", "K": "SENSE"}), ("U2", "Regulator for the coil sensors, with 2 x 100 nF", "78L10, 10 V", {"IN": "24V", "GND": "BUS-", "OUT": "V10"}), ("S1", "Push button at the box", "24 V, closes when pressed", {"1": "24V", "2": "BUTTON"}), ("K1", "Small controller with relays", "Siemens LOGO! 8.4 12/24RCE", {"I7 AI1": "SENSE", "I8 AI2": "TEMP1", "I1 AI3": "TEMP2", "I3": "BUTTON", "L+": "24V", "M": "BUS-", "Q1.1": "24V", "Q1.2": "VALVE", "Q2.1": "24V", "Q2.2": "LAMP"}),
    ("RT1", "NTC sensor in coil B2", "100 kohm at 25 C, B 3950 K", {"1": "V10", "2": "TEMP1"}), ("R12", "Resistor", "22 kohm 1 %", {"1": "TEMP1", "2": "BUS-"}), ("RT2", "NTC sensor in coil C2", "100 kohm at 25 C, B 3950 K", {"1": "V10", "2": "TEMP2"}), ("R13", "Resistor", "22 kohm 1 %", {"1": "TEMP2", "2": "BUS-"}),
    ("Y1", "Motorized ball valve, nozzle 1, closes without power", "24 V DC, 1 in, 5 s", {"+": "VALVE", "-": "BUS-"}), ("Y2", "Motorized ball valve, nozzle 2, closes without power", "24 V DC, 1 in, 5 s", {"+": "VALVE", "-": "BUS-"}), ("H1", "Lamp in the house, on = all is well", "24 V", {"+": "LAMP", "-": "BUS-"}), ("PS1", "Power supply with charger, in the house", "27.6 V 1.4 A, floating (Mean Well DRC-60B)", {"L N PE": "AC_BACKUP", "+": "24V", "-": "BUS-", "BAT+": "BUF+", "BAT-": "BUF-"}), ("BT1", "Buffer battery with fuse, in the house", "2 x 12 V 7 Ah AGM in series", {"+": "BUF+", "-": "BUF-"}), ("E1", "Earth rod at the generator", "local, electrician decides", {"1": "PE_SITE"}), ("E2", "Metal plate of the connection box", "", {"1": "PE_SITE"})]
PARTS += [(f"PV{i}", "Solar module", "440 W", {"+": f"IN{i}+", "-": f"IN{i}-"}) for i in (1, 2, 3)] + [("PV4", "Solar module, parallel to PV3", "440 W", {"+": "IN3+", "-": "IN3-"})]
PARTS += [("A1", "Anker SOLIX Solarbank 4 E5000 Pro", "4 inputs 16-50 V, 60 V maximum, 36 A", {**{f"PV{i}{s}": f"IN{i}{s}" for i in (1, 2, 3, 4) for s in "+-"}, "GROUND": "PE", "GRID": "AC_GRID", "BACKUP": "AC_BACKUP"}),
    ("X1", "Energy socket (Wieland), own circuit", "230 V 50 Hz", {"L N PE": "AC_GRID", "PE": "PE"}), ("M1", "Anker smart meter", "in the meter cabinet", {"L N": "AC_GRID"}), ("X2", "Loads that must stay on", "up to 2,500 W", {"L N PE": "AC_BACKUP"})]

def netlist():
    nets = defaultdict(list)
    for r, _, _, pins in PARTS:
        for p, n in pins.items(): nets[n].append(f"{r}.{p}")
    bad = {n: v for n, v in nets.items() if len(v) < 2}; assert not bad, bad; assert len({p[0] for p in PARTS}) == len(PARTS)
    with open(os.path.join(HERE, "anker-netlist.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["ref", "part", "value", "pins"]); [w.writerow([r, a, v, "; ".join(f"{p}={n}" for p, n in q.items())]) for r, a, v, q in PARTS]
    return nets

def trip_check():
    v = lambda bot, ref=2.495: ref * (1 + 47e3 / bot) + 2e-6 * 47e3
    lo, hi, t = v(2500), v(2000), 57.5; ib = (t - .7 - 24 - 2) / 2200; ig = (t - 1.) / 1000; ai = 1000 * 72e3 / 73e3; ai = 60 * ai / (6800 + ai)
    print(f"trip range {lo:.1f} to {hi:.1f} V, drift at 57.5 V with TL431B +-0.5 %: +-{t * .005:.2f} V; U1 sees at most {t - 24:.1f} V (limit 36); base {ib * 1e3:.1f} mA, gate {ig * 1e3:.0f} mA (needs 47 at -10 C); controller input at 60 V: {ai:.2f} V (limit 10), error from its own 72 kohm {100 * (1 - ai / (60 / 7.8)):.1f} %")
    par = 22e3 * 72e3 / 94e3; ntc = lambda T: 1e5 * math.exp(3950 * (1 / (T + 273.15) - 1 / 298.15)); volt = lambda R: 10 * par / (R + par)
    print("coil sensor:", {T: round(volt(ntc(T)), 2) for T in (-10, 0, 25, 35, 58, 62, 65)}, "test resistors 20 and 27 kohm:", round(volt(20e3), 2), round(volt(27e3), 2), f"sensor heat at 62 C {1e3 * (10 - volt(ntc(62))) ** 2 / ntc(62):.1f} mW; R11 open: 15 V at the input (limit 28.8)")
    assert volt(ntc(58)) < 4.2 < volt(ntc(65)) and lo < 55 < 59 < hi and t - 24 < 36 and ig > .050 and ib - .7 / 470 > ig / 15

INK, RED, BLUE, GRN, GRY, PH, ORG = "#1b1f24", "#b3261e", "#1f4e8c", "#1b6b45", "#5a6270", "#8a5a00", "#6b3fa0"
def draw():
    fig = plt.figure(figsize=(17, 11)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 170); ax.set_ylim(0, 110); ax.axis("off"); fig.patch.set_facecolor("white")
    def ln(*p, c=INK, w=2., ls="-"): ax.plot([a for a, _ in p], [b for _, b in p], color=c, lw=w, ls=ls, solid_capstyle="round", solid_joinstyle="round", zorder=2)
    def dot(x, y, c=INK): ax.add_patch(Circle((x, y), .55, color=c, zorder=4))
    def tx(x, y, s, z=10, c=INK, h="left", v="center", b=False): ax.text(x, y, s, fontsize=z, color=c, ha=h, va=v, weight="bold" if b else "normal", zorder=5, linespacing=1.35)
    def box(x, y, w, h, fc="#f6f7f9", ec=INK, l=1.6, ls="-"): ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=l, ls=ls, zorder=1.5))
    def res(x, y): ax.add_patch(Rectangle((x - 1, y - 2.2), 2, 4.4, fc="white", ec=INK, lw=1.6, zorder=3))
    def cap(x, y): ax.add_patch(Rectangle((x - 2, y - .7), 4, 1.4, fc="white", ec="none", zorder=3)); [ax.plot([x - 2, x + 2], [y + q, y + q], color=INK, lw=2.8, zorder=4) for q in (-.7, .7)]
    tx(4, 106, "Magnet generator and solar modules charge an Anker battery, the battery supplies the house", 16.5, b=True)
    tx(4, 102.6, "Anker SOLIX Solarbank 4 E5000 Pro. Every input: tracks 16 to 50 V DC, never above 60 V. Calculated and simulated, not built or tested.", 10.5, GRY)
    # solar
    for i, y in ((1, 93), (2, 83), (3, 73)):
        for q in range(2 if i == 3 else 1):
            x = 47 - 17 * q; box(x, y - 3.4, 14, 6.8, "#e9eef6", BLUE); [ax.plot([x + 3.5 * j] * 2, [y - 3.4, y + 3.4], color="#9db3d1", lw=.8, zorder=2) for j in (1, 2, 3)]; tx(x + 7, y, f"PV{i + q}", 10.5, h="center", b=True)
        ln((61, y + 1.6), (108, y + 1.6), c=RED); ln((61, y - 1.6), (108, y - 1.6), c=BLUE)
    ln((44, 74.6), (45.5, 74.6), (45.5, 78), (63.5, 78), (63.5, 74.6), c=RED); dot(63.5, 74.6, RED); ln((44, 71.4), (45.5, 71.4), (45.5, 68), (63.5, 68), (63.5, 71.4), c=BLUE); dot(63.5, 71.4, BLUE)
    tx(4, 93, "Stage 1: solar modules, 4 x 440 W\n38.7 to 40.0 V open, 44.5 V at -20 °C", 9.5); tx(4, 73, "PV3 and PV4 in parallel,\nnever in series", 9.5, RED); tx(72, 88, "4 mm², solar plugs", 9, GRY)
    # connection box
    box(27, 13, 66, 49, "#fbfaf5", GRY, 1.3, "--"); tx(28, 60, "Stage 2: connection box at the generator, steel cabinet IP66", 10.5, GRY, b=True)
    ax.add_patch(Circle((13, 45), 7, fc="#f6f7f9", ec=INK, lw=1.8, zorder=3)); tx(13, 45, "G1\n3~", 13, h="center", b=True)
    tx(4, 34.5, "MG-40 generator\n24 turns x 10 strands\n20 V at work, 41 to 50 V\nwhen it runs free;\nup to 11 m from the water\nsurface to the nozzle", 9.3, v="top")
    T, B = 55, 32
    box(30, 38, 8, 14); tx(34, 45, "D1\n~\n= ", 11, h="center", b=True)
    for y, n in ((49, "A"), (45, "B"), (41, "C")): ln((13 + (49 - (y - 45) ** 2) ** .5, y), (30, y), c=PH); tx(23, y + 1.2, n, 9, PH)
    ln((34, 52), (34, T), (76, T), c=RED); ln((34, 38), (34, B), (84, B), c=BLUE); tx(38.8, 40.8, "bridge\n25 A", 8.8)
    ln((44.5, B), (44.5, T)); cap(44.5, 48.5); dot(44.5, T, RED); dot(44.5, B, BLUE); tx(47, 50.8, "C1-C4\n4 x 1000 µF", 8.8, v="top"); tx(45.3, 36, "R1 10 kΩ\nin parallel", 8.3, GRY)
    x = 58; ln((x, T), (x, B)); res(x, 50.5); tx(x + 1.7, 50.5, "R2 1 Ω", 8.8); ax.add_patch(Polygon([(x - 1.4, 43.4), (x + 1.4, 43.4), (x, 40.9)], fc="white", ec=INK, lw=1.6, zorder=3)); ln((x - 1.5, 40.8), (x + 1.5, 40.8)); dot(x, T, RED); dot(x, B, BLUE); tx(x + 2, 43.8, "Q2", 9)
    box(63.5, 36.5, 12, 8.5, "white"); tx(69.5, 40.8, "Trip board\n57.5 V", 9.3, h="center", b=True); ln((63.5, 40), (59.6, 40), (58.4, 40.9)); ln((69.5, 45), (69.5, T)); ln((69.5, 36.5), (69.5, B)); dot(69.5, T, RED); dot(69.5, B, BLUE)
    box(76, T - 1.1, 5, 2.2, "white"); tx(78.5, T + 2.6, "F1 10 A", 9, h="center"); ln((81, T), (84, T), c=RED)
    for y, c in ((T, RED), (B, BLUE)): dot(84, y, c); ln((84, y), (87.6, y + 2.2)); dot(88.6, y, c); ln((88.6, y), (108, y), c=c)
    ln((86, B + 1.3), (86, T + 1.), ls=":", c=GRY, w=1.4); tx(86.8, 46, "Q1\nisolator", 9)
    # damper and arrester at the Anker
    ln((97, T), (97, B)); cap(97, 49); res(97, 39); dot(97, T, RED); dot(97, B, BLUE); tx(98.3, 52.2, "C6", 8.8); tx(98.4, 39, "R9", 8.8); ln((103.5, T), (103.5, 47)); ln((103.5, 40), (103.5, B)); box(102, 40, 3, 7, "white"); tx(103.5, 43.5, "SA1", 7.6, h="center"); dot(103.5, T, RED); dot(103.5, B, BLUE)
    tx(94, 62.2, "At the Anker:\nC6 470 µF, R9 0.33 Ω,\narrester SA1", 8.4, GRY); tx(94, 28.6, "to 10 m: 4 mm²\nto 50 m: 10 mm²", 8.6, GRY)
    # water stop
    box(48, 16, 22, 10, "white", ORG); tx(59, 21, "K1  small controller\nopens and closes the water", 9.3, ORG, h="center", b=True); ln((55.6, 26), (55.6, T), c=ORG, w=1.5); dot(55.6, T, ORG); tx(56.4, 28.8, "measures the voltage", 8.6, ORG)
    ln((17.5, 39.6), (25, 39.6), (25, 24.2), (48, 24.2), c=ORG, w=1.5); tx(28, 25.4, "coil temperature", 8.6, ORG)
    box(8, 16.5, 12, 7, "white", ORG); tx(14, 20, "Y1, Y2\nvalves", 9.3, ORG, h="center", b=True); ln((20, 20), (48, 20), c=ORG); tx(28, 21.6, "24 V: water open", 8.6, ORG); tx(4, 13.4, "one per nozzle, close without power", 8.8, ORG)
    ln((70, 22.6), (138, 22.6), c=ORG); ln((70, 18.6), (140, 18.6), c=BLUE, w=1.6); ln((75, 18.6), (75, B), c=BLUE, w=1.6); dot(75, B, BLUE); dot(75, 18.6, BLUE); tx(77, 24.2, "24 V from the house", 8.6, ORG); tx(77, 20.2, "common minus; lamp and button not drawn", 8.6, BLUE)
    # Anker
    box(108, 26, 25, 73, "#eef3ee", GRN, 2.2); tx(121.5, 62, "A1\nAnker SOLIX\nSolarbank 4\nE5000 Pro\n\n5,024 Wh\n4 trackers\nisolated inverter\nIP66, 50 kg", 11.5, h="center", b=True)
    for i, y in ((1, 93), (2, 83), (3, 73), (4, 45)): tx(109, y, f"Input {i}\n+ / −", 8.8)
    # house
    ln((133, 88), (141, 88), c=PH, w=2.6); box(141, 82.5, 27, 11, "#fff"); tx(142, 88, "X1  Energy socket (Wieland)\n230 V, own circuit, fitted\nby an electrician", 9.3); tx(133.6, 90, "GRID", 8.8, PH)
    ln((154, 82.5), (154, 76), c=PH, w=2.6); box(141, 65, 27, 11, "#fff"); tx(142, 70.5, "M1  Smart meter in the\nmeter cabinet: battery follows\nthe use of the house", 9.3)
    ln((133, 49), (141, 49), c=PH, w=2.6); box(141, 43.5, 27, 11, "#fff"); tx(142, 49, "X2  Loads that must stay on\nup to 2,500 W, also when\nthe mains fails", 9.3); tx(133.4, 51, "BACKUP", 8.8, PH)
    ln((154, 43.5), (154, 35), c=PH, w=2.6); box(141, 27, 27, 8, "#fff"); tx(142, 31, "PS1  Supply 24 V and\nBT1 buffer battery 7 Ah", 9.3); ln((138, 22.6), (150, 22.6), (150, 27), c=ORG); ln((140, 18.6), (158, 18.6), (158, 27), c=BLUE, w=1.6)
    # earth
    ln((120.5, 26), (120.5, 9), (160, 9), c=GRN); tx(161, 9, "PE", 10, GRN, b=True); tx(122, 11, "Anker housing to house earth, 1 mm² or thicker", 8.8, GRN)
    ln((13, 38), (13, 36.2), c=GRN); tx(14, 36.6, "PE", 8.6, GRN); ln((40, 13), (40, 9), c=GRN); [ln((40 - q, y), (40 + q, y), c=GRN) for q, y in ((2.2, 9), (1.4, 8.2), (.6, 7.4))]; tx(43.5, 9, "Generator frame and steel cabinet: earth rod on site (electrician decides). Plus and minus are never earthed.", 8.8, GRN)
    tx(4, 3.6, "RULE: use Q1 and the plugs only when the wheel stands still and the box shows less than 5 V. Start and stop with the water.     Not confirmed by Anker: a generator on a solar input. Pass tests J1 to J4 and J12 before you build stage 2.", 9.6, RED)
    for e in ("svg", "png"): fig.savefig(os.path.join(HERE, f"anker-schematic.{e}"), dpi=120)

if __name__ == "__main__": n = netlist(); trip_check(); draw(); print(len(PARTS), "parts", len(n), "nets")
