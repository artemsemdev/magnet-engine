#!/usr/bin/env python3
"""Opens Magnetic-Generator.html from file:// in Chrome, uses every control and compares the results with the project files.
    .venv/bin/python 12-Interactive-HTML/tests/browser_test.py [page.html]
Result: tests/browser_test_result.json, screenshots only when the variable SHOTS names a folder. Exit code 1 when a check fails."""
import io, json, os, re, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); ROOT = os.path.dirname(APP); SHOTS = os.environ.get("SHOTS")      # a folder for screenshots, none are made without it
PAGE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(APP, "Magnetic-Generator.html")
SIZES = [(1440, 900), (1280, 720), (820, 1180), (390, 844)]
load = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
USE_ALL = """async () => { const wait = ms => new Promise(r => setTimeout(r, ms)); let b = 0, s = 0; document.querySelectorAll('details').forEach(d => d.open = true);
  for (const x of document.querySelectorAll('main button, header button')) { if (x.disabled || !x.offsetParent) continue; x.click(); b++; if (b % 10 === 0) await wait(20); }
  for (const x of document.querySelectorAll('input[type=range]')) for (const v of [x.min, x.max, (+x.min + +x.max) / 2]) { x.value = v; x.dispatchEvent(new Event('input', { bubbles: true })); s++; await wait(5); }
  for (const x of document.querySelectorAll('input[type=checkbox]')) { x.click(); x.click(); } await wait(200); return [b, s]; }"""
WIDE = """() => [...document.querySelectorAll('main *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.right > innerWidth + 1 && !e.closest('.gl, .scroll, .paper, .stage-bar, svg'); }).slice(0, 5).map(e => e.tagName + '.' + e.className)"""

def open_page(p, w, h):
    b = p.chromium.launch(channel="chrome", args=["--use-angle=metal", "--enable-gpu"]); c = b.new_context(viewport=dict(width=w, height=h), device_scale_factor=1, has_touch=w < 500); g = c.new_page(); log, net = [], []
    g.on("console", lambda m: log.append(f"{m.type}: {m.text[:300]}")); g.on("pageerror", lambda e: log.append("exception: " + str(e)[:300])); g.on("request", lambda r: net.append(r.url[:120]) if not r.url.startswith(("data:", "blob:")) and r.url != g.url and not r.url.endswith(os.path.basename(PAGE)) else None)
    t = time.time(); g.goto("file://" + PAGE); g.wait_for_selector("html[data-ready]", state="attached", timeout=30000); return b, g, log, net, round(time.time() - t, 2)

def layout(size):
    """Every control at one window size: no error, no request, nothing wider than the window."""
    from playwright.sync_api import sync_playwright
    w, h = size; R = []; ok = lambda n, v, info="": R.append((f"{w}x{h}: {n}", bool(v), str(info)))
    with sync_playwright() as p:
        b, g, log, net, t = open_page(p, w, h); g.add_style_tag(content="html{scroll-behavior:auto!important}"); ok("page is ready", t < 10, f"{t} s"); ok("both 3D views run", g.evaluate("!!MG40.SV && !!MG40.V && document.querySelectorAll('canvas').length === 2"))
        for i, s in enumerate(("answer", "system", "generator", "calculator", "outage", "schematic")):
            g.evaluate("i => document.getElementById(i).scrollIntoView()", s); g.wait_for_timeout(900 if i in (1, 2) else 250)
            if SHOTS and w in (1440, 390): g.screenshot(path=os.path.join(SHOTS, f"{w}-{i + 1}-{s}.png"))
        fits = "() => { const c = i => { const h = document.getElementById(i), k = h.querySelector('canvas'); return Math.abs(k.width / k.height - h.clientWidth / h.clientHeight) < .01; }, p = document.querySelector('.plot'); return [c('sys-gl'), c('gen-gl'), Math.abs(p.querySelector('svg').getBoundingClientRect().width - p.clientWidth) < 2]; }"; g.set_viewport_size(dict(width=int(w * .8), height=int(h * .9)))
        for s in ("system", "generator", "calculator"): g.evaluate("i => document.getElementById(i).scrollIntoView()", s); g.wait_for_timeout(300)
        ok("3D views and chart follow the window", all(g.evaluate(fits)), g.evaluate(fits)); g.set_viewport_size(dict(width=w, height=h)); g.wait_for_timeout(300)
        used = g.evaluate(USE_ALL); ok("all buttons and sliders were used", used[0] > (50 if w < 500 else 70) and used[1] == 24, f"{used[0]} buttons, {used[1]} slider positions"); g.wait_for_timeout(500)
        ok("nothing is wider than the window", g.evaluate("document.documentElement.scrollWidth <= innerWidth") and not g.evaluate(WIDE), g.evaluate(WIDE)); ok("no console message", not log, log[:5]); ok("no network request", not net, net[:5]); b.close()
    return R

def content(_):
    """What the page says and does, compared with the project files."""
    from playwright.sync_api import sync_playwright
    from PIL import Image, ImageChops
    R = []; ok = lambda n, v, info="": R.append((n, bool(v), str(info))); H, SM, B, P = load("05-Simulations/anker_house.json"), load("05-Simulations/stream_map.json"), load("13-Bill-of-Materials/bom-anker.json"), load("03-Engineering/design_params.json"); K = H["cases"]; n = lambda v: f"{round(v):,}"
    with sync_playwright() as p:
        b, g, log, net, _t = open_page(p, 1440, 900); g.add_style_tag(content="html{scroll-behavior:auto!important}"); js = g.evaluate; body = js("document.body.innerText").replace("\u00a0", " "); ans = js("document.getElementById('answer').innerText").replace("\u00a0", " "); top = SM["operating"][-1]
        ok("answer: price, energy, payback of both stages", all(x in ans for x in (n(B["stage1"]) + " EUR", n(B["stage2"]) + " EUR", n(K["sun_sb4"]["to_house_kwh"]) + " kWh", f"+{B['added_kwh']} kWh", B["payback_stage1"], B["payback_stage2"], f"{K['sun_sb4']['share_pct']} %", f"{K['sun_gen_100']['share_pct']} %")), ans[:80])
        ok("answer: not built, magnets give no energy", "Nothing has been built or tested" in ans and "Magnets alone give no energy" in ans)
        # calculator against the simulation
        for key, gens in (("sun_sb4", 0), ("sun_gen_100", 1), ("sun_gens_2", 2), ("sun_gens_3", 3)):
            r = js("([g, w]) => MG40.yearly({ ...MG40.X, modules: 4, gens: g, drop: 11, water: w * Math.max(1, g), kwh: 3500, price: .33 }, MG40.D.year)", [gens, top["water_l_s"]]); c = K[key]
            ok(f"calculator equals the simulation: {key}", abs(r["kwh"] - c["to_house_kwh"]) <= 1 and max(abs(a - b) for a, b in zip(r["mon"], c["monthly_kwh"])) <= 1 and abs(r["save"] - c["saving_eur"]) <= 1, f"{r['kwh']:.1f} and {c['to_house_kwh']} kWh")
        C = js("MG40.D.control.map(c => [Calc.lookup(MG40.D.year.grid, c.modules, c.gens, c.w, c.kwh).kwh, c.sim])"); ok("calculator between the simulated points", len(C) == 6 and max(abs(a - b) for a, b in C) < 15, [f"{a:.0f}/{b:.0f}" for a, b in C])
        dry = js("MG40.yearly({ ...MG40.X, gens: 1, water: 0 }, MG40.D.year)"); ok("calculator: no water, no gain", dry["add"] == 0 and dry["site"]["w"] == 0 and dry["back2"] == float("inf"), dry["back2"])
        low = js("[4, 5, 6, 7.5, 8, 9.5, 10, 11].map(d => MG40.yearly({ ...MG40.X, gens: 1, water: 7, drop: d }, MG40.D.year).site.max)"); ok("calculator: more drop gives more power, never above the operating point", all(a < b for a, b in zip(low, low[1:])) and low[-1] <= top["dc_w"], [round(x) for x in low]); ok("calculator: power at a drop from the table", abs(low[0] - SM["sites"][0]["max_dc_w"]) < .6, low[0])
        # what flows now
        E = lambda **k: js("s => { const e = MG40.energy(s, MG40.D.energy); return { ...e, hours: e.hours }; }", dict(dict(sun=False, water=False, cut=False, level=60, need=400), **k)); cut = H["outage_hours"]
        e = E(water=True, level=100, need=0); ok("full battery, no demand: valves close, no power", not e["open"] and e["gen"] == 0 and e["why"] == "full")
        e = E(water=True, level=99, need=0); ok("battery not full: valves open and the battery charges", e["open"] and e["batt"] > 80)
        e = E(water=False); ok("no water: generator gives nothing", e["gen"] == 0 and not e["open"] and e["why"] == "dry" and e["batt"] < 0)
        e = E(sun=True, water=True, cut=True, need=2000, level=80); ok("power cut: only the backup loads run, mains 0", e["ac"] == 100 and e["mains"] == 0 and e["off"] == 1900 and e["rest"] == 0)
        for level, want in ((100, cut["SB4"]["100"]), (30, cut["SB4_reserve"]["30"]["100"]), (50, cut["SB4_reserve"]["50"]["100"])): e = E(cut=True, need=100, level=level); ok(f"power cut from {level} %: {want} h at 100 W", abs(e["hours"] - want) < .15, round(e["hours"], 2))
        e = E(cut=True, level=3); ok("power cut, empty, no sun, no water: Anker off", not e["awake"] and e["ac"] == 0 and e["backup"] == 0)
        e = E(cut=True, level=3, water=True); ok("power cut, empty, water: valves open on the buffer battery, battery charges first", e["awake"] and e["flat"] and e["open"] and e["batt"] > 80 and e["ac"] == 0)
        e = E(level=30, need=400); ok("with mains the battery stops at its reserve", e["batt"] == 0 and e["ac"] == 0 and e["mains"] == 400)
        bad = js("""() => { const m = MG40.D.energy, B = []; for (const sun of [false, true]) for (const water of [false, true]) for (const cut of [false, true]) for (let level = 0; level <= 100; level += 5) for (let need = 0; need <= 3000; need += 100) { const e = MG40.energy({ sun, water, cut, level, need }, m), out = e.ac > 0 ? m.inv * e.ac + m.on_w : 0, gen = e.gen * m.tracker, k = [sun, water, cut, level, need].join();
          if (e.solar < -1e-6 || e.ac < 0 || e.mains < 0 || e.solar > m.sun_w + 1e-6 || (!sun && e.solar) || (!water && e.gen) || (cut && e.mains)) B.push('range ' + k); if (Math.abs((cut ? e.ac + e.off : e.ac + e.mains) - need) > 1e-6) B.push('demand ' + k); if (e.batt > 0 && level >= 100) B.push('overfull ' + k); if (e.solar + gen - e.batt - out > 25 + 1e-6 || e.solar + gen - e.batt - out < -1e-6) B.push(`balance ${(e.solar + gen - e.batt - out).toFixed(1)} ` + k); } return B; }"""); ok("energy balance in 5,208 states", not bad, bad[:4])
        # 3D: the system
        g.evaluate("document.getElementById('system').scrollIntoView()"); turn = "async s => { Object.assign(MG40.S, s); MG40.draw(); await new Promise(r => setTimeout(r, 300)); const a = MG40.SV.pivot.rotation.y; await new Promise(r => setTimeout(r, 500)); return [MG40.SV.pivot.rotation.y !== a, Object.entries(MG40.SV.flow).filter(([, f]) => f.g.visible).map(([k]) => k)]; }"
        day = js(turn, dict(sun=True, water=True, cut=False, level=60, need=400)); ok("system: sun and water flow, wheel turns", day[0] and any(k.startswith("sun") for k in day[1]) and "generator_line" in day[1] and "mains" not in day[1], day[1])
        off = js(turn, dict(sun=False, water=True, cut=False, level=100, need=0)); ok("system: full battery, wheel stands still, nothing flows from it", not off[0] and not any(re.match("water|generator", k) for k in off[1]), off[1])
        out = js(turn, dict(sun=False, water=False, cut=True, level=60, need=300)); ok("system: power cut, only backup lines", not out[0] and any(k.startswith("backup") for k in out[1]) and not any(re.match("mains|house|socket|water|generator|sun", k) for k in out[1]), out[1]); ok("system: label says power cut", js("document.querySelector('.tags [data-dev=meter]').textContent") == "Mains: power cut")
        ok("system: click on a name explains the part", all(js("d => { document.querySelector(`.tags [data-dev=${d}]`).click(); return document.querySelector('#sys-part h3').textContent === MG40.D.dev[d][0]; }", d) for d in ("modules", "generator", "box", "anker", "backup", "house", "meter")))
        # 3D: the generator
        shot = lambda: Image.open(io.BytesIO(g.locator("#gen-gl canvas").screenshot())).convert("RGB"); moved = lambda: sum(ImageChops.difference(*[(shot(), g.wait_for_timeout(250))[0] for _ in range(2)]).convert("L").histogram()[12:]); g.evaluate("document.getElementById('generator').scrollIntoView()"); water = lambda i: g.locator("#gen-water button").nth(i).click(); water(3); g.wait_for_timeout(1500); a = moved(); r = js("document.getElementById('gen-reads').innerText")
        ok("generator: turns with water, values of the simulation", a > 300 and f"{top['dc_w']} W" in r and f"{top['rpm']} rpm" in r and f"{top['volts']} V" in r, f"{a} pixels changed"); water(0); g.wait_for_timeout(3500); a = moved(); r = js("document.getElementById('gen-reads').innerText"); ok("generator: stands still without water, 0 W, 0 V", a == 0 and js("MG40.GEN.w") == 0 and "0 W" in r and "0 V" in r and "stands still" in js("document.getElementById('gen-note').textContent"), f"{a} pixels changed"); water(3)
        ph = js("() => { const V = MG40.V, t = V.theta, A = []; for (let i = 0; i < 90; i++) { V.theta = t + i / 90 * 2 * Math.PI / 8; A.push(V.phases()); } V.theta = t; return A; }"); peak = [max(range(90), key=lambda i: ph[i][k]) for k in range(3)]; ok("generator: three phases, 120 degrees apart, sum zero", all(abs(sum(q)) < .02 for q in ph) and sorted((peak[k] - peak[0]) % 90 for k in range(3)) in ([0, x, y] for x in (29, 30, 31) for y in (59, 60, 61)) and min(max(q[k] for q in ph) for k in range(3)) > .9, peak)
        G = js("MG40.D.geo.parts.map(p => [p.base, p.qty])"); cnt = lambda s: sum(q for b_, q in G if b_ == s); ok("generator: 32 magnets, 12 coils", cnt("magnet") == P["magnets"]["count_total"] and cnt("coil") == P["stator"]["coils"], [cnt("magnet"), cnt("coil")]); ok("generator: no gear, pedal, dump load, USB part", not re.search(r"gear|pedal|dump|usb|crank", " ".join(b_ for b_, _q in G), re.I))
        # power cut, tables, checklist, schematic
        t = js("document.getElementById('outage').innerText"); ok("power cut: full battery and reserve side by side", all(str(v) in t for v in list(cut["SB4"].values()) + list(cut["SB4_reserve"]["30"].values())) and "full battery" in t and "only the reserve" in t and "ESTIMATE" in t and "Not confirmed" in t); lost = K["sun_sb4"]["to_house_kwh"] - K["reserve_30"]["to_house_kwh"]; ok("power cut: price of the reserve", f"{lost} kWh" in t and f"{K['sun_sb4']['hours_at_reserve_pct']} %" in t.replace("\u00a0", " "), lost); ok("power cut: no promise without mains", "not a system for a house without mains" in t)
        sort = "i => { const t = document.querySelector('.bom'); t.querySelectorAll('[data-sort]')[i].click(); return [...t.tBodies].map(b => [...b.rows].slice(1).map(r => +r.children[i].dataset.v)); }"; up, down = js(sort, 4), js(sort, 4); ok("parts: sorting by price", all(x == sorted(x) for x in up) and all(x == sorted(x, reverse=True) for x in down) and len(up) == 3); ok("parts: blocks add up", all(abs(sum(x) - B[k]) < 1 for x, k in zip(up, ("stage1", "bench", "stage2"))), [round(sum(x), 2) for x in up])
        ids = re.findall(r"^\| (J\d+) \|", open(os.path.join(ROOT, "15-Testing/anker-tests.md"), encoding="utf-8").read(), re.M); ok("tests: complete and unchecked", js("[...document.querySelectorAll('[data-test]')].map(e => e.dataset.test)") == ids and not js("document.querySelectorAll('[data-test]:checked').length"), len(ids)); js("document.querySelector('[data-test=J1]').click()"); one = js("document.querySelector('[data-gate]').innerText"); g.reload(); g.wait_for_selector("html[data-ready]", state="attached"); ok("tests: a mark survives a reload", "1 of 5" in one and js("document.querySelector('[data-test=J1]').checked"), one.replace("\n", " "))
        vb = "[...document.querySelectorAll('.paper svg')][0].getAttribute('viewBox').split(' ').map(Number)[2]"; a = js(vb); js("[...document.querySelectorAll('#schematic .seg button')][0].click()"); z = js(vb); js("[...document.querySelectorAll('#schematic .seg button')][2].click()"); ok("schematic: zoom and back", z < a * .75 and js(vb) == a, [a, z])
        js("document.querySelectorAll('details').forEach(d => d.open = true)"); full = js("[...document.querySelectorAll('main > section:not(#ideas)')].map(s => s.innerText).join(' ')").replace("\u00a0", " "); old = [x for x in ("USB", "power bank", "pedal", "24 V hub", "36 V", "14 V", "1,857", "magnetic gear", "water tank", "undefined", "NaN", "{{", "Infinity") if x.lower() in full.lower()]; ok("no words or numbers of the old versions", not old, old)
        ok("no console message, no request", not log and not net, (log + net)[:4]); b.close()
    return R

def rebuild(_):
    """The build must not read files of the dropped versions."""
    code = "import sys, os\nF = set()\nsys.addaudithook(lambda e, a: F.add(str(a[0])) if e == 'open' and isinstance(a[0], (str, bytes)) else None)\nsys.path.insert(0, sys.argv[1]); sys.argv = ['build.py']\nimport build; build.main(); print('READ', *sorted(os.path.relpath(f, build.C.path('')) for f in F if os.path.abspath(f).startswith(os.path.abspath(build.C.path(''))) and '/.venv/' not in f and '/.python/' not in f and os.path.isfile(f)), sep='\\n')"
    with tempfile.TemporaryDirectory() as d: r = subprocess.run([sys.executable, "-B", "-c", code, APP], capture_output=True, text=True, env=dict(os.environ, MG40_OUT=os.path.join(d, "page.html"))); same = r.returncode == 0 and open(os.path.join(d, "page.html"), "rb").read() == open(PAGE, "rb").read()
    files = r.stdout.split("READ\n")[-1].split("\n") if r.returncode == 0 else []; bad = [f for f in files if re.search(r"hub-24v|autonomy|magnetic_gear|home_system|bom-system|candidates|energy_sources|efficiency_model", f)]
    return [("build: runs", r.returncode == 0, r.stderr[-300:]), ("build: reads nothing of the dropped versions", files and not bad, bad or f"{len(files)} project files"), ("build: the page is up to date with the project files", same, r.stdout.split("READ")[0].strip().split("\n")[2:])], files

if __name__ == "__main__":
    if SHOTS: os.makedirs(SHOTS, exist_ok=True)
    t0 = time.time()
    with ProcessPoolExecutor(6) as X: L = [X.submit(layout, s) for s in SIZES]; c, r = X.submit(content, 0), X.submit(rebuild, 0); extra, files = r.result(); R = c.result() + [q for x in L for q in x.result()] + extra
    bad = [x for x in R if not x[1]]; json.dump(dict(page=os.path.basename(PAGE), date=time.strftime("%Y-%m-%d %H:%M"), browser="Chrome", passed=len(R) - len(bad), failed=len(bad), checks=[dict(name=a, passed=bool(b), info=i if isinstance(i, str) else str(i)) for a, b, i in R], files_read_by_the_build=files), open(os.path.join(HERE, "browser_test_result.json"), "w"), indent=1)
    for a, b_, i in bad: print("FAILED", a, "|", i)
    print(f"{len(R) - len(bad)} of {len(R)} checks passed in {time.time() - t0:.0f} s"); sys.exit(bool(bad))
