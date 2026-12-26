#!/usr/bin/env python3
"""Draws the pictures of this folder in English and German: three meters and the 74 measured houses.   python3 draw.py      nothing to install"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); INK, SOFT, LINE = "#1d2123", "#5d6664", "#c9ccc6"
WORDS = dict(
    en=dict(turns="75 turns per kWh", disc=("Read all figures. The red one", "comes after the decimal point."), locked=("Only whole kWh, second line empty.", "Ask for the PIN. Usually free."), open=("After the PIN: P is the power", "of the whole house, now."),
            t_disc="Old meter with a turning disc: five black figures and one red figure after the decimal point", t_locked="Digital meter before the PIN is entered: whole kilowatt-hours, the second line is empty", t_open="Digital meter after the PIN is entered with a flashlight: the second line shows the power in watts",
            head="Power in a quiet night, 74 measured houses in Germany", sub="How many houses take how much, in steps of 25 W. Measured in 2010.", more="400 W and more", mid="middle house {} W", half="Half of the houses take {p25} to {p75} W. One in ten needs less than {p10} W, one in ten more than {p90} W.",
            data="Data: Tjaden et al., HTW Berlin, CC BY-NC 4.0. Evaluated for this project.", t_homes="Bar chart: power of 74 German houses in a quiet night"),
    de=dict(turns="75 U/kWh", disc=("Alle Ziffern ablesen. Die rote", "steht hinter dem Komma."), locked=("Nur ganze kWh, zweite Zeile leer.", "PIN anfordern, meist kostenlos."), open=("Nach der PIN: P ist die Leistung", "des ganzen Hauses, jetzt."),
            t_disc="Alter Zähler mit Drehscheibe: fünf schwarze Ziffern und eine rote Ziffer hinter dem Komma", t_locked="Digitaler Zähler vor der Eingabe der PIN: ganze Kilowattstunden, die zweite Zeile ist leer", t_open="Digitaler Zähler nach der Eingabe der PIN mit der Taschenlampe: Die zweite Zeile zeigt die Leistung in Watt",
            head="Leistung in einer ruhigen Nacht, 74 gemessene Häuser in Deutschland", sub="Wie viele Häuser brauchen wie viel, in Stufen von 25 W. Gemessen im Jahr 2010.", more="400 W und mehr", mid="mittleres Haus {} W", half="Die Hälfte der Häuser braucht {p25} bis {p75} W. Eines von zehn braucht unter {p10} W, eines von zehn über {p90} W.",
            data="Daten: Tjaden u. a., HTW Berlin, CC BY-NC 4.0. Für dieses Projekt ausgewertet.", t_homes="Balkendiagramm: Leistung von 74 deutschen Häusern in einer ruhigen Nacht"))
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "P": "abefg", " ": "", "-": "g"}


def digits(text, x, y, h, on="#20261f", off="#c3cbb8"):
    """seven-segment figures like on a display"""
    w = h * .52; t = h * .12; out = []; g = t * .18
    H = lambda x0, y0: f"M{x0 + t / 2 + g:.1f},{y0:.1f}l{t / 2:.1f},{-t / 2:.1f}h{w - 2 * t - 2 * g:.1f}l{t / 2:.1f},{t / 2:.1f}l{-t / 2:.1f},{t / 2:.1f}h{-(w - 2 * t - 2 * g):.1f}z"
    V = lambda x0, y0: f"M{x0:.1f},{y0 + t / 2 + g:.1f}l{t / 2:.1f},{t / 2:.1f}v{h / 2 - 2 * t - 2 * g:.1f}l{-t / 2:.1f},{t / 2:.1f}l{-t / 2:.1f},{-t / 2:.1f}v{-(h / 2 - 2 * t - 2 * g):.1f}z"
    for c in text:
        if c == ".": out.append(f'<circle cx="{x - h * .1:.1f}" cy="{y + h:.1f}" r="{t * .6:.1f}" fill="{on}"/>'); continue
        L, R, T, M, B = x + t / 2, x + w - t / 2, y + t / 2, y + h / 2, y + h - t / 2
        for k, d in dict(a=H(x, T), g=H(x, M), d=H(x, B), f=V(L, T), b=V(R, T), e=V(L, M), c=V(R, M)).items(): out.append(f'<path d="{d}" fill="{on if k in SEG[c] else off}"/>')
        x += w + h * .2
    return "".join(out)


def svg(name, w, h, body, title):
    open(f"{HERE}/{name}.svg", "w", encoding="utf-8").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" font-family="system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif"><title>{title}</title><rect width="{w}" height="{h}" rx="8" fill="#f4f3ee"/>{body}</svg>\n')


T = lambda x, y, s, size=15, fill=INK, more="": f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {more}>{s}</text>'
CASE = f'<rect x="50" y="22" width="220" height="196" rx="10" fill="#dcded8" stroke="#a9ada6"/><rect x="50" y="22" width="220" height="196" rx="10" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="2"/>'
POINT = lambda x1, y1, x2, y2: f'<path d="M{x1},{y1}L{x2},{y2}" stroke="#b26c00" stroke-width="2"/><circle cx="{x2}" cy="{y2}" r="4" fill="#b26c00"/>'

# old meter with a disc
roll = "".join(f'<rect x="{84 + i * 27}" y="52" width="24" height="36" rx="2" fill="{"#a3231c" if i == 5 else "#23282a"}"/><text x="{96 + i * 27}" y="78" font-size="23" font-weight="600" fill="#fff" text-anchor="middle">{d}</text>' for i, d in enumerate("243106"))
two = lambda w: T(160, 264, w[0], 15, INK, 'text-anchor="middle"') + T(160, 284, w[1], 15, INK, 'text-anchor="middle"')
def disc(w): return CASE + roll + f'<rect x="82" y="112" width="156" height="22" rx="3" fill="#fbfbf8" stroke="#a9ada6"/><rect x="86" y="120" width="148" height="6" rx="1" fill="#9aa19e"/><rect x="150" y="120" width="16" height="6" fill="#c5281e"/><path d="M190,148h34m-9,-6l9,6l-9,6" fill="none" stroke="{SOFT}" stroke-width="2"/>' + T(150, 178, w["turns"], 13, SOFT, 'text-anchor="middle"') + POINT(231, 246, 231, 94) + two(w["disc"])


def digital(second, word):
    lcd = '<rect x="70" y="66" width="180" height="92" rx="4" fill="#cfd6c4" stroke="#8d9488"/>' + digits("024310", 80, 76, 30, off="#c6cdba") + T(217, 105, "kWh", 13, "#20261f")
    if second: lcd += digits("P", 80, 122, 24, off="#c6cdba") + digits(second, 128, 122, 24, off="#c6cdba") + T(217, 145, word, 13, "#20261f")
    return CASE + '<circle cx="232" cy="44" r="8" fill="#2d3335"/><circle cx="232" cy="44" r="3.5" fill="#76807d"/>' + T(70, 50, "1.8.0", 12, SOFT) + lcd + '<rect x="70" y="172" width="70" height="8" rx="2" fill="#b7bbb4"/><rect x="70" y="186" width="110" height="8" rx="2" fill="#b7bbb4"/>'


torch = '<path d="M242,40L300,12L306,42L246,50z" fill="#f0a21c" fill-opacity=".35"/><rect x="292" y="8" width="26" height="36" rx="4" fill="#2f3d7a" transform="rotate(-8 305 26)"/>'

# 74 measured houses
def homes(w):
    d = json.load(open(HERE + "/../calculations/measured_homes.json")); q, H = d["quiet_night_W"], d["quiet_night_histogram"]; x = lambda v: 60 + (v - 25) * 1.6; y = lambda n: 250 - n * 11
    out = [T(30, 36, w["head"], 18, INK, 'font-weight="600"') + T(30, 58, w["sub"], 14, SOFT)]
    for n in (0, 5, 10): out.append(f'<line x1="60" x2="700" y1="{y(n)}" y2="{y(n)}" stroke="{LINE if n else SOFT}" stroke-width="1"/>' + T(50, y(n) + 5, n, 13, SOFT, 'text-anchor="end"'))
    for i, n in enumerate(H["homes"]):
        a = H["from_W"] + i * H["step_W"]
        if n: out.append(f'<path d="M{x(a) + 1:.0f},{y(0)}V{y(n) + 4}q0,-4 4,-4H{x(a + 25) - 5:.0f}q4,0 4,4V{y(0)}z" fill="#2a78d6"/>' + T(x(a + 12.5), y(n) - 6, n, 13, INK, 'text-anchor="middle"'))
    for v in range(50, 401, 50): out.append(T(x(v), 270, f"{v} W" if v < 400 else w["more"], 13, SOFT, 'text-anchor="middle"'))
    out.append(f'<line x1="{x(q["p50"])}" x2="{x(q["p50"])}" y1="78" y2="{y(10) - 20}" stroke="#b26c00" stroke-width="2"/>' + T(x(q["p50"]) + 8, 88, w["mid"].format(q["p50"]), 14, "#8a5300", 'font-weight="600"'))
    return "".join(out) + T(30, 300, w["half"].format(**q), 14, INK) + T(30, 320, w["data"], 12, SOFT)


for lang, w in WORDS.items():
    svg(f"meter-disc-{lang}", 320, 300, disc(w), w["t_disc"]); svg(f"meter-digital-locked-{lang}", 320, 300, digital("", "") + POINT(160, 246, 160, 140) + two(w["locked"]), w["t_locked"])
    svg(f"meter-digital-open-{lang}", 320, 300, digital("161", "W") + torch + POINT(160, 246, 160, 154) + two(w["open"]), w["t_open"]); svg(f"homes-{lang}", 740, 334, homes(w), w["t_homes"])
print("four pictures in two languages drawn")
