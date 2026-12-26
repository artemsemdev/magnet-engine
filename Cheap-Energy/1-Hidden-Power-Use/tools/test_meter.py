#!/usr/bin/env python3
"""Checks meter.py against results that are known beforehand.   python3 test_meter.py      about 2 seconds, nothing to install
The logged data are made up: the test builds a house from devices with known power and asks the script to find them again."""
import contextlib, http.server, io, json, os, random, tempfile, threading
from datetime import datetime, timedelta

import meter as M

HERE = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp(); R = []


def ok(name, value, want, tol=0.):
    good = abs(value - want) <= tol if isinstance(want, (int, float)) and not isinstance(want, bool) else value == want
    R.append(good); print("ok  " if good else "FAIL", name, "|", value if not isinstance(value, float) else round(value, 2), "| expected", want, f"+-{tol}" if tol else "")


def quiet(f, *a):
    with contextlib.redirect_stdout(io.StringIO()) as o: r = f(*a)
    return r, o.getvalue()


def write(name, lines): p = os.path.join(T, name); open(p, "w").write("\n".join(lines) + "\n"); return p


def house(name, constant=95., nights=6, fridge=(78., 21, 40), freezer=(112., 14, 61), seed=1, step=10, noise=1., jitter=.1):
    """seconds log of a made-up house: always on, fridge and freezer (watts, minutes on, minutes off), an evening with 400 W"""
    g = random.Random(seed); t = datetime(2026, 1, 5, 12); rows = ["time,watt"]; state = [[p, on, off, 0., False] for p, on, off in (fridge, freezer)]
    for i in range(nights * 86400 // step):
        w = constant + g.gauss(0, noise)
        for q in state:         # every run and every pause is a little longer or shorter
            if i * step / 60 >= q[3]: q[4] = not q[4]; q[3] += q[1 if q[4] else 2] * g.uniform(1 - jitter, 1 + jitter)
            w += q[0] * q[4]
        if 18 <= t.hour < 23: w += 400
        rows.append(f"{t:%Y-%m-%d %H:%M:%S},{w:.0f}"); t += timedelta(seconds=step)
    return write(name, rows)


# 1. The sample file by hand: 1.8 kWh in 8 h = 225 W, 1.4 kWh in 7 h = 200 W, 2.0 kWh in 8 h = 250 W
m = M.Meter(HERE + "/sample-readings.csv"); n = list(m.nights().values())
ok("night 1", n[0], 225., .1); ok("night 2", n[1], 200., .1); ok("night 3", n[2], 250., .1)
r, text = quiet(M.base, m, .33); ok("base load", r[0], 200., .1); ok("error of the display, 0.1 kWh in 8 h", m.night_error(), 12.5, .1); ok("200 W in a year", "1753 kWh, 579 EUR" in text, True)

# 2. A meter that shows whole kWh only: the script must refuse to trust it
r, text = quiet(M.base, M.Meter(write("whole.csv", ["time,kwh", "2026-01-05 22:45,24310", "2026-01-06 06:45,24312"])), .33); ok("whole kWh: warns", "TOO ROUGH" in text, True)

# 3. Decimal commas and semicolons, thousands with a point
r, _ = quiet(M.base, M.Meter(write("comma.csv", ["time;kwh", "2026-01-05 22:45;24.310,6", "2026-01-06 06:45;24.312,4"])), .33); ok("decimal comma", r[0], 225., .1)

# 4. The made-up house: 95 W always, fridge 78 W for 21 of 61 min, freezer 112 W for 14 of 75 min
p = house("house.csv"); m = M.Meter(p); (runs, floor, rest), true = m.switching(), 95 + 78 * 21 / 61 + 112 * 14 / 75
r, text = quiet(M.base, m, .33); ok("middle night of the made-up house", r[1], true, 4.); ok("never stops", floor, 95., 3.); ok("devices found", len(runs), 2)
f = {round(q[0]): q for q in runs}; fr = min(runs, key=lambda q: abs(q[0] - 78)); ge = min(runs, key=lambda q: abs(q[0] - 112))
ok("fridge, watts", fr[0], 78., 3.); ok("fridge, minutes a run", fr[2], 21., 1.); ok("fridge, mean watts", fr[3], 78 * 21 / 61, 1.); ok("freezer, watts", ge[0], 112., 3.); ok("freezer, mean watts", ge[3], 112 * 14 / 75, 1.)
ok("evening of the daily curve", r[2][20], true + 400, 6.); quiet(M.picture, r[2], T + "/day.svg", "Mean day"); ok("picture has 24 bars", open(T + "/day.svg").read().count("<title>"), 24)

ok("the rest is nearly nothing", abs(rest) < 5, True)
wild = house("wild.csv", jitter=.95, seed=4); (runs, floor, rest), mid = M.Meter(wild).switching(), M.st.median(M.Meter(wild).nights().values())
ok("no rhythm: names no device that adds up to more than the meter", floor + sum(q[3] for q in runs) <= 1.1 * mid, True); ok("no rhythm: parts add up to the night", floor + sum(q[3] for q in runs) + rest, mid, .01)

# 5. Before and after: 40 W less must be found, 0 W less must not be claimed
(x, y, e), text = quiet(M.compare, m, M.Meter(house("after.csv", 55., seed=2)), .33); ok("40 W less", x - y, 40., 2.); ok("proven", "NOT PROVEN" in text, False)
_, text = quiet(M.compare, m, M.Meter(house("same.csv", seed=3)), .33); ok("no change is not claimed", "NOT PROVEN" in text, True)

# 6. Two hours without values at night: this night does not count
lines = open(p).read().split("\n"); gap = [l for l in lines if not "2026-01-07 02:00" <= l[:16] < "2026-01-07 04:00"]; ok("a night with a gap is left out", len(M.Meter(write("gap.csv", gap)).nights()), len(m.nights()) - 1)

# 7. The list of devices by hand: old pump 65 W x 13.7 h, new 12 W: (65 - 12) x 13.7 / 24 = 30.25 W = 265 kWh = 87.5 EUR, 350 EUR pay back in 4.0 years
(out, total), _ = quiet(M.devices, HERE + "/sample-devices.csv", .33); pump = next(q for q in out if "pump" in q[0]); ok("pump, EUR a year", pump[3], 87.5, .1); ok("pump, years", pump[5], 4.0, .01); ok("first in the list", out[0][0], "Printer in standby")

# 8. Logging: a small server answers like Tasmota
class Tasmota(http.server.BaseHTTPRequestHandler):
    def do_GET(s): s.send_response(200); s.end_headers(); s.wfile.write(json.dumps({"StatusSNS": {"Time": "2026-01-05T22:45:00", "SML": {"Total_in": 24310.6123, "Total_out": 0, "Power_curr": 214}}} if s.path == "/cm?cmnd=Status%2010" else {}).encode())
    def log_message(s, *a): pass


srv = http.server.HTTPServer(("127.0.0.1", 0), Tasmota); threading.Thread(target=srv.serve_forever, daemon=True).start()
quiet(M.log, f"http://127.0.0.1:{srv.server_port}", T + "/log.csv", .05, 3); L = open(T + "/log.csv").read().split("\n"); ok("log: header and three lines", (L[0], len(L) - 2), ("time,kwh,watt", 3)); ok("log: values", L[1].split(",")[1:], ["24310.6123", "214"])
quiet(M.log, f"http://127.0.0.1:{srv.server_port}", T + "/log.csv", .05, 1); ok("log: goes on in the same file", open(T + "/log.csv").read().count("time"), 1)

print(f"\n{sum(R)} of {len(R)} checks passed"); raise SystemExit(sum(R) != len(R))
