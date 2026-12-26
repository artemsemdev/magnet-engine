#!/usr/bin/env python3
"""Turns the readings of an electricity meter into the base load, the daily curve and a list of savings.

    python3 meter.py base readings.csv                      base load, daily curve, devices that switch by themselves
    python3 meter.py base readings.csv --picture day.svg    the same, and the daily curve as a picture
    python3 meter.py compare before.csv after.csv           what did the changes bring?
    python3 meter.py devices devices.csv                    which change pays back first?
    python3 meter.py log http://192.168.1.50 -o my.csv      write down a Tasmota reading head in the home network

Python 3.8 or newer, nothing to install. It works without the internet. Only "log" uses the network, and only the address you type.

readings.csv has a column "time" (2026-01-05 22:45) and a column "kwh" (meter reading), a column "watt" (power now), or both.
devices.csv has the columns device, watts, hours, watts_after, hours_after, cost.
Decimal commas are fine when the columns are separated by semicolons.
"""
import argparse, csv, json, statistics as st, sys, time, urllib.parse, urllib.request
from bisect import bisect_right
from datetime import datetime, timedelta

HOURS = 8766                    # hours in a mean year
NIGHT = (1, 5)                  # the night is measured from 1 to 5 am, as in the study of the 74 houses
MAX_GAP = 600                   # seconds without a watt value that we still bridge
MAX_INTERVAL = 14               # hours between two kWh readings that we still use for a night
HOMES = [93, 121, 161, 203, 236]    # W in a quiet night: 10, 25, 50, 75, 90 % of 74 measured houses take less, see measured_homes.json


def year(watts, price): return watts * HOURS / 1000, watts * HOURS / 1000 * price


def table(path):
    """rows of a CSV file as dictionaries, with , or ; between the columns"""
    with open(path, encoding="utf-8-sig", newline="") as f: text = f.read()
    sep = ";" if ";" in text.split("\n")[0] else ","
    rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items() if k is not None} for r in csv.DictReader(text.splitlines(), delimiter=sep)]
    if not rows: sys.exit(f"{path}: no rows found")
    return rows, (lambda s: float(s.replace(".", "").replace(",", ".") if sep == ";" and "," in s else s)), sep


class Meter:
    """Energy over time. `mean(a, b)` is the mean power in watts between two times, or None when readings are missing."""

    def __init__(self, path):
        rows, num, sep = table(path); self.path = path; both = "kwh" in rows[0] and "watt" in rows[0]
        if "time" not in rows[0] or not ("kwh" in rows[0] or "watt" in rows[0]): sys.exit(f"{path}: needs a column time and a column kwh or watt")
        digits = max((len(r["kwh"].replace(",", ".").partition(".")[2]) for r in rows if r.get("kwh")), default=0)
        self.kind = "watt" if "watt" in rows[0] and not (both and digits >= 2) else "kwh"; self.step = 10. ** -digits if self.kind == "kwh" else 0.
        clock = lambda s: datetime.fromisoformat(s.replace("Z", "").replace("T", " ")[:19]); data = {}
        for n, r in enumerate(rows, 2):
            if not r.get(self.kind): continue
            try: data[clock(r["time"])] = num(r[self.kind])
            except ValueError: sys.exit(f"{path}, line {n}: cannot read {r['time']!r} or {r[self.kind]!r}")
        self.t = sorted(data); v = [data[t] for t in self.t]
        if len(self.t) < 2: sys.exit(f"{path}: needs at least two readings")
        self.s = [(t - self.t[0]).total_seconds() for t in self.t]; self.watt = v if self.kind == "watt" else None
        if self.kind == "kwh":
            if any(b < a for a, b in zip(v, v[1:])): sys.exit(f"{path}: the meter runs backwards. Was a digit mistyped, or was the meter exchanged?")
            self.e = [(x - v[0]) * 3.6e6 for x in v]; self.gap = MAX_INTERVAL * 3600
        else:                   # a value counts until the next one
            self.e = [0.]; self.gap = MAX_GAP
            for i in range(1, len(v)): self.e.append(self.e[-1] + v[i - 1] * (self.s[i] - self.s[i - 1]))

    def energy(self, x):
        i = min(bisect_right(self.s, x), len(self.s) - 1); a, b = self.s[i - 1], self.s[i]
        return self.e[i - 1] + (self.e[i] - self.e[i - 1]) * (x - a) / (b - a)

    def mean(self, a, b):
        x, y = ((q - self.t[0]).total_seconds() for q in (a, b))
        if x < 0 or y > self.s[-1]: return None
        i, j = bisect_right(self.s, x) - 1, min(bisect_right(self.s, y), len(self.s) - 1)
        if any(self.s[k + 1] - self.s[k] > self.gap for k in range(i, j)): return None
        return (self.energy(y) - self.energy(x)) / (y - x)

    def days(self): return [self.t[0].replace(hour=0, minute=0, second=0) + timedelta(days=d) for d in range((self.t[-1] - self.t[0]).days + 2)]

    def nights(self):
        """{date: watts}. When somebody only wrote down evening and morning, the mean between these two readings counts."""
        out = {d.date(): self.mean(d + timedelta(hours=NIGHT[0]), d + timedelta(hours=NIGHT[1])) for d in self.days()}
        return {d: w for d, w in out.items() if w is not None}

    def night_error(self):
        """watts that one night can be wrong because of the last digit of the display"""
        if not self.step: return 0.
        around = []
        for d in self.nights():
            a, b = ((datetime(d.year, d.month, d.day) + timedelta(hours=h) - self.t[0]).total_seconds() for h in NIGHT)
            i, j = bisect_right(self.s, a) - 1, min(bisect_right(self.s, b - 1e-6), len(self.s) - 1); around.append((self.s[j] - self.s[i]) / 3600)
        return self.step * 1000 / st.median(around)

    def curve(self):
        """mean watts for every hour of the day"""
        by = {h: [] for h in range(24)}
        for d in self.days():
            for h in range(24):
                w = self.mean(d + timedelta(hours=h), d + timedelta(hours=h + 1))
                if w is not None: by[h].append(w)
        return [st.mean(by[h]) if by[h] else None for h in range(24)]

    def switching(self, smallest=15.):
        """The night in parts: devices that switch on and off in a rhythm (watts, runs a day, minutes a run, mean watts), the watts that never stop, and the rest."""
        if self.watt is None or st.median(b - a for a, b in zip(self.s, self.s[1:])) > 90: return None
        runs, floor, seconds = [], [], 0.
        for d in self.nights():
            a, b = (datetime(d.year, d.month, d.day, h) for h in NIGHT); k = [i for i, t in enumerate(self.t) if a <= t < b]; w = [self.watt[i] for i in k]
            seconds += (b - a).total_seconds(); floor.append(sorted(w)[len(w) // 20]); on, i = [], 1
            while i < len(w):
                j, jump = i, w[i] - w[i - 1]        # a step can take two or three values to finish
                while j + 1 < len(w) and j - i < 2 and jump * (w[j + 1] - w[j]) > 0 and abs(w[j + 1] - w[j]) >= 5: j += 1; jump = w[j] - w[i - 1]
                if jump >= smallest: on.append((self.s[k[i]], jump))
                elif jump <= -smallest and on:
                    q = min(on, key=lambda o: abs(o[1] + jump))
                    if abs(q[1] + jump) <= max(10., .2 * q[1]): on.remove(q); runs.append(((q[1] - jump) / 2, self.s[k[i]] - q[0], q[0]))
                i = j + 1
        groups = []
        for run in sorted(runs):
            if groups and run[0] <= 1.2 * st.mean(r[0] for r in groups[-1]): groups[-1].append(run)
            else: groups.append([run])
        steady = lambda v: len(v) >= 4 and st.median(abs(x - st.median(v)) for x in v) <= .2 * st.median(v); found = []
        for g in groups:        # only devices that keep a rhythm: the same length of a run and the same time from start to start
            length, start = [r[1] for r in g], sorted(r[2] for r in g); apart = [b - a for a, b in zip(start, start[1:]) if b - a < 4 * 3600]
            if steady(length) and steady(apart): size, run, period = st.median(r[0] for r in g), st.median(length), st.median(apart); found.append((size, 86400 / period, run / 60, size * run / period))
        floor = st.median(floor) if floor else 0.; mean = st.median(self.nights().values()) if seconds else 0.
        if floor + sum(f[3] for f in found) > 1.1 * mean: found = []        # more than the meter counted: the runs were not told apart
        return sorted(found, key=lambda f: -f[3]), floor, mean - floor - sum(f[3] for f in found)


def base(m, price):
    n = m.nights()
    if not n: sys.exit(f"{m.path}: no complete night from {NIGHT[0]} to {NIGHT[1]} am. Read the meter in the evening and in the morning.")
    w = sorted(n.values()); quiet = min(n, key=n.get); typical = st.median(w); higher = sum(w[0] > h for h in HOMES)
    print(f"{len(n)} night{'s' if len(n) > 1 else ''} from {min(n)} to {max(n)}, column {m.kind}")
    print(f"Lowest night      {w[0]:6.0f} W   ({quiet})   this is your base load")
    print(f"Middle night      {typical:6.0f} W")
    err = m.night_error()
    if err: print(f"Display step      {m.step:g} kWh, so one night can be wrong by up to {err:.0f} W")
    if err > .35 * w[0]: print("                  TOO ROUGH. Read over a longer time, or use a finer display (see technical.md).")
    k, eur = year(w[0], price); print(f"In a year         {k:6.0f} kWh, {eur:.0f} EUR at {price:g} EUR/kWh, when the lowest night runs all year")
    print("74 real houses    " + ("your lowest night is lower than in 9 of 10 of them" if not higher else "your lowest night is higher than in 9 of 10 of them" if higher == 5 else
          f"your lowest night is between {HOMES[higher - 1]} and {HOMES[higher]} W; half of the houses take {HOMES[1]} to {HOMES[3]} W"))
    c = m.curve(); top = max([x for x in c if x is not None], default=0)
    if any(c) and m.kind == "watt" or len(m.t) > 24 * max(1, len(n)):
        print("\nMean day, watts by hour")
        for h, x in enumerate(c): print(f"  {h:02d}  " + ("   no readings" if x is None else f"{x:6.0f}  " + "#" * round(40 * x / top)))
    s = m.switching()
    if s:
        line = lambda size, per_day, minutes, mean, text: print(f"  {size:>5s}{per_day:>12s}{minutes:>15s}{mean:8.0f}{year(mean, price)[0]:12.0f}{year(mean, price)[1]:12.0f}   {text}")
        print("\nThe middle night in parts\n  watts  runs a day  minutes a run  mean W  kWh a year  EUR a year")
        line(f"{s[1]:.0f}", "", "never stops", s[1], "always on: look for it with the list of devices")
        for size, per_day, minutes, mean in s[0]: line(f"{size:.0f}", f"{per_day:.1f}", f"{minutes:.0f}", mean, "keeps a rhythm: a fridge, a freezer or a pump?")
        line("", "", "", s[2], "comes and goes without a rhythm")
    return w[0], typical, c


def compare(a, b, price):
    n, m = list(a.nights().values()), list(b.nights().values())
    if min(len(n), len(m)) < 3: sys.exit("Needs at least three nights before and three nights after.")
    x, y = st.median(n), st.median(m); err = 1.96 * 1.25 * (st.variance(n) / len(n) + st.variance(m) / len(m)) ** .5; k, eur = year(x - y, price)
    print(f"Before  {x:6.0f} W   middle of {len(n)} nights\nAfter   {y:6.0f} W   middle of {len(m)} nights")
    print(f"Less    {x - y:6.0f} W   give or take {err:.0f} W\nA year  {k:6.0f} kWh, {eur:.0f} EUR at {price:g} EUR/kWh")
    print("The saving is larger than the spread of the nights." if x - y > err else "NOT PROVEN: the difference is not larger than the spread of the nights. Measure more nights.")
    print("Compare only nights with similar weather: a heating pump runs longer in the cold, a fridge in the heat.")
    return x, y, err


def devices(path, price):
    rows, num, _ = table(path); out = []; v = lambda r, k, d: num(r[k]) if r.get(k) else d
    for r in rows:
        w, h = v(r, "watts", 0.), v(r, "hours", 24.); w2, h2 = v(r, "watts_after", w), v(r, "hours_after", h); cost = v(r, "cost", 0.)
        now, less = w * h / 24, w * h / 24 - w2 * h2 / 24; eur = year(less, price)[1]; out.append((r["device"], now, less, eur, cost, cost / eur if eur > 0 else None))
    out.sort(key=lambda q: (q[5] is None, q[5] or 0, -q[3]))
    print(f"{'device':32s}{'mean W':>8s}{'kWh/year':>10s}{'EUR/year':>10s}{'saves EUR':>11s}{'costs EUR':>11s}  paid back after")
    for name, now, less, eur, cost, back in out:
        print(f"{name[:31]:32s}{now:8.1f}{year(now, price)[0]:10.0f}{year(now, price)[1]:10.0f}{eur:11.0f}{cost:11.0f}  " + ("no change" if back is None else "at once" if not back else f"{back * 12:.0f} months" if back < 2 else f"{back:.1f} years"))
    total = [sum(q[i] for q in out) for i in (1, 2, 3, 4)]
    print(f"{'together':32s}{total[0]:8.1f}{year(total[0], price)[0]:10.0f}{year(total[0], price)[1]:10.0f}{total[2]:11.0f}{total[3]:11.0f}  {total[1]:.0f} W less")
    return out, total


def picture(curve, path, title):
    """the daily curve as an SVG file, 24 bars"""
    top = max(x for x in curve if x is not None); step = next(s for s in (50, 100, 200, 500, 1000, 2000, 5000) if top / s <= 5); high = step * -(-top // step); y = lambda w: 250 - 200 * w / high
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 300" font-family="system-ui,sans-serif" font-size="13" fill="#52514e"><rect width="720" height="300" fill="#fcfcfb"/>', f'<text x="50" y="26" font-size="16" font-weight="600" fill="#0b0b0b">{title}</text>']
    for i in range(int(high // step) + 1): p.append(f'<line x1="50" x2="700" y1="{y(i * step):.0f}" y2="{y(i * step):.0f}" stroke="#e4e3df"/><text x="42" y="{y(i * step) + 4:.0f}" text-anchor="end">{i * step}{" W" if i * step == high else ""}</text>')
    for h, w in enumerate(curve):
        if w is not None: p.append(f'<rect x="{52 + h * 27}" y="{y(w):.1f}" width="24" height="{250 - y(w):.1f}" rx="2" fill="#2a78d6"><title>{h}:00 to {h + 1}:00, {w:.0f} W</title></rect>')
        if h % 3 == 0: p.append(f'<text x="{52 + h * 27}" y="270">{h}:00</text>')
    open(path, "w", encoding="utf-8").write("\n".join(p) + "\n</svg>\n"); print("\nPicture:", path)


def find(tree, names):
    """first number in a nested answer whose key is one of `names`"""
    if isinstance(tree, dict):
        for k, v in tree.items():
            if k.lower() in names and isinstance(v, (int, float)): return v
        for v in tree.values():
            f = find(v, names)
            if f is not None: return f


def log(address, path, every, count=0):
    """asks a Tasmota device for its sensors (command Status 10) and adds one line per answer"""
    url = address.rstrip("/") + "/cm?cmnd=" + urllib.parse.quote("Status 10"); new = True; n = 0
    try: new = not open(path, encoding="utf-8").readline()
    except FileNotFoundError: pass
    with open(path, "a", encoding="utf-8") as f:
        if new: f.write("time,kwh,watt\n")
        print("Writing to", path, "- stop with Ctrl+C")
        while not count or n < count:
            began = time.time(); n += 1
            try:
                with urllib.request.urlopen(url, timeout=5) as r: d = json.load(r)
                e, w = find(d, ("total_in",)), find(d, ("power_curr", "power"))
                if e is None and w is None: print("The answer has no Total_in and no Power_curr. Check the names in the Tasmota script.")
                else: f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S},{'' if e is None else e},{'' if w is None else w}\n"); f.flush()
            except (OSError, ValueError) as x: print(f"{datetime.now():%H:%M:%S} no answer: {x}")
            if not count or n < count: time.sleep(max(0., every - (time.time() - began)))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="do", required=True)
    for name, files in (("base", ["readings"]), ("compare", ["before", "after"]), ("devices", ["list"]), ("log", ["address"])):
        q = s.add_parser(name)
        for f in files: q.add_argument(f)
        if name != "log": q.add_argument("--price", type=float, default=.33, help="EUR per kWh, default 0.33")
        if name == "base": q.add_argument("--picture", metavar="FILE.svg")
        if name == "log": q.add_argument("-o", "--out", default="readings.csv"); q.add_argument("--every", type=float, default=10., help="seconds, default 10")
    a = p.parse_args()
    if a.do == "base":
        c = base(Meter(a.readings), a.price)[2]
        if a.picture: picture(c, a.picture, "Mean day") if any(c) else print("\nNo picture: too few readings for a daily curve.")
    elif a.do == "compare": compare(Meter(a.before), Meter(a.after), a.price)
    elif a.do == "devices": devices(a.list, a.price)
    else:
        try: log(a.address, a.out, a.every)
        except KeyboardInterrupt: print()


if __name__ == "__main__": main()
