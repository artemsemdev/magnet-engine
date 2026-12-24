"""Reference logic of the water valve controller K1 and a test of it against the faults that can happen at the stream.   [SIM]
The rules are the ones in 14-Assembly-Guide/anker-installation.md, section 7. Time step 10 s. Run it after every change of a rule.
The lamp is on when all is well. A dark lamp means: look for the fault. So it also reports a loss of its own supply."""
H, D, DT = 3600, 86400, 10

class Controller:
    HIGH, LOW, HOT, BROKEN = 32., 12., 4.2, .2                       # V at the box, V at the box, V at AI2/AI3, V at AI2/AI3
    def __init__(s): s.fails = s.idle = 0; s.pressed = False; s.power_on()                  # failures and idle time are retentive
    def power_on(s): s.pause = s.service = s.high = s.low = s.ok = s.hots = s.since_hot = s.turning = 0; s.broken = [0, 0]; s.dead = [False, False]; s.stuck = s.open = False; s.lamp = True
    def step(s, volts, sensors, button=False):
        if button and not s.pressed: s.fails = s.hots = s.idle = s.pause = 0; s.service = 30 * 60; s.broken = [0, 0]; s.dead = [False, False]; s.stuck = False      # only the press counts, not a button that stays closed
        s.pressed = button; s.pause, s.service = max(0, s.pause - DT), max(0, s.service - DT)
        s.high = s.high + DT if volts > s.HIGH else 0; s.low = s.low + DT if s.open and volts < s.LOW and not s.service else 0; s.turning = s.turning + DT if not s.open and volts > s.LOW else 0
        s.ok = s.ok + DT if s.open and s.LOW <= volts <= s.HIGH else 0; s.idle += DT; s.since_hot += DT
        if s.ok >= 600: s.fails = s.idle = 0
        if s.high >= 300: s.pause = max(s.pause, H); s.high = 0
        if s.low >= 60: s.fails += 1; s.low = 0; s.pause = H if s.fails < 3 else D
        if s.open and max(sensors) > s.HOT: s.hots += 1; s.since_hot = 0; s.pause = max(s.pause, H)
        if s.since_hot >= D: s.hots = 0
        if s.turning >= 300: s.stuck = True
        s.broken = [b + DT if s.open and x < s.BROKEN else 0 for b, x in zip(s.broken, sensors)]; s.dead = [d or b >= H for d, b in zip(s.dead, s.broken)]
        s.open = not s.pause and s.fails < 10 and not all(s.dead); s.lamp = not (s.fails >= 3 or s.hots >= 3 or s.idle >= 2 * D or any(s.dead) or s.stuck)

def site(days, water=lambda t: True, takes=lambda t: True, trip=lambda t: False, heat=1.0, sensors=lambda t: (True, True), button=lambda t: False, power=lambda t: True, slow=lambda t: False, valve_stuck=lambda t: False, c=None):
    """A simple stream, generator and battery around the controller: share of time with the valves open and charging, first time the lamp goes dark, state at the end."""
    c = c or Controller(); coil, fired, opened, energy, dark, longest, run, was = 20., False, 0, 0, None, 0, 0, True
    for t in range(0, int(days * D), DT):
        on = power(t)
        if on and not was: c.power_on()
        if not on: c.open = c.lamp = False
        was = on; flow = (c.open or valve_stuck(t)) and water(t); fired = (fired or trip(t)) and flow
        v = 0. if not flow else 9. if fired else 7.4 if slow(t) else 20. if takes(t) else 47.
        goal = 20. + (heat * 38. if 12 <= v <= 32 else 55. if fired else 22. if flow else 0.); coil += (goal - coil) * DT / 1500
        r = 1e5 * 2.718281828 ** (3950 * (1 / (coil + 273.15) - 1 / 298.15)); u = 10 * 16.85e3 / (r + 16.85e3)
        if on: c.step(v, [u if good else 0. for good in sensors(t)], button(t))
        opened += c.open; energy += 12 <= v <= 32; run = run + DT if v > 32 else 0; longest = max(longest, run); dark = t / D if dark is None and not c.lamp else dark
    n = days * D / DT; return dict(open=round(opened / n, 3), charging=round(energy / n, 3), dark_after_days=None if dark is None else round(dark, 2), lamp=c.lamp, valves="open" if c.open else "closed", fails=c.fails, free_run_min=longest / 60, c=c)

if __name__ == "__main__":
    T = {}; always, never = (lambda t: True), (lambda t: False)
    def case(name, ok, *a, **k): r = T[name] = site(*a, **k); assert ok(r), (name, r); return r
    good = lambda r: r["lamp"] and r["valves"] == "open"; dark = lambda r: not r["lamp"]; shut = lambda r: dark(r) and r["valves"] == "closed"
    case("normal work", lambda r: good(r) and r["charging"] > .999, 10)
    case("battery full 10 hours a day", lambda r: good(r) and r["dark_after_days"] is None and r["free_run_min"] <= 5.5 and r["charging"] > .54, 10, takes=lambda t: t % D > 10 * H)
    case("no water for 3 days, then water again", lambda r: good(r) and r["dark_after_days"], 6, water=lambda t: not D < t < 4 * D)
    r = case("no water for 20 days", lambda r: shut(r) and r["fails"] == 10, 20, water=never); case("  then water and the button", good, 1, button=lambda t: t == 60, c=r["c"])
    case("trip board fires once", lambda r: good(r) and r["charging"] > .97, 2, trip=lambda t: t == H); case("trip board fires every time", lambda r: shut(r) and r["open"] < .002, 12, trip=always)
    case("fuse blown or plug loose", lambda r: dark(r) and r["free_run_min"] <= 5.5, 5, takes=never); case("cooling much too weak", dark, 3, heat=1.45)
    case("one coil sensor broken", lambda r: dark(r) and r["valves"] == "open", 2, sensors=lambda t: (True, False))
    r = case("both coil sensors broken", shut, 2, sensors=lambda t: (False, False)); case("  then repaired and the button", good, 1, button=lambda t: t == 60, c=r["c"])
    case("first run at 300 rpm, without the button", lambda r: r["valves"] == "closed", .02, slow=always); case("first run at 300 rpm, button pressed", lambda r: r["valves"] == "open", .02, slow=always, button=lambda t: t == 30)
    case("24 V missing for an hour", lambda r: good(r) and r["open"] < .96, 1, power=lambda t: not 5 * H < t < 6 * H); case("24 V missing for good", shut, 3, power=lambda t: t < D)
    case("button stuck closed, no water", dark, 10, button=always, water=never); case("button stuck closed, trip board fires", dark, 5, button=always, trip=always); case("button stuck closed, fuse blown", dark, 5, button=always, takes=never)
    case("one valve stuck open, battery full", dark, 1, takes=never, valve_stuck=always)
    for k, r in T.items(): print(f"{k:42s}", {a: b for a, b in r.items() if a != "c"})
    print(len(T), "cases passed")
