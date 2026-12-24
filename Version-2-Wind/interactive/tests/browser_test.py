#!/usr/bin/env python3
"""Opens Wind-Generator.html and start.html from file:// in Chrome, uses every control and compares the results with the project files.
    ../../../Magnetic-Generator/.venv/bin/python browser_test.py [page.html]      about 1 minute; build.py --check does the same after a build
Result: browser_test_result.json. Screenshots only when the variable SHOTS names a folder. Exit code 1 when a check fails."""
import csv, io, json, os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); ROOT = os.path.dirname(APP); REPO = os.path.dirname(ROOT); SHOTS = os.environ.get("SHOTS")
PAGE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(APP, "Wind-Generator.html")
SIZES = [(1440, 900), (1024, 768), (390, 844)]
load = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8")); read = lambda p: open(os.path.join(ROOT, p), encoding="utf-8").read()
USE_ALL = """async () => { const wait = ms => new Promise(r => setTimeout(r, ms)); let b = 0, s = 0; document.querySelectorAll('details').forEach(d => d.open = true);
  for (const x of document.querySelectorAll('main button, header button')) { if (x.disabled || !x.offsetParent) continue; x.click(); b++; if (b % 10 === 0) await wait(20); }
  for (const x of document.querySelectorAll('input[type=range]')) for (const v of [x.min, x.max, (+x.min + +x.max) / 2]) { x.value = v; x.dispatchEvent(new Event('input', { bubbles: true })); s++; await wait(5); }
  for (const x of document.querySelectorAll('input[type=checkbox]')) { x.click(); x.click(); } const r = document.getElementById('region'); for (const o of r.options) if (o.value) { r.value = o.value; r.onchange(); } await wait(200); return [b, s, r.options.length - 1]; }"""
WIDE = """() => [...document.querySelectorAll('main *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.right > innerWidth + 1 && !e.closest('.gl, .scroll, .paper, .stage-bar, svg, pre'); }).slice(0, 5).map(e => e.tagName + '.' + e.className)"""


def chrome(p): return p.chromium.launch(channel="chrome", args=["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"])


def open_page(p, w, h):
    b = chrome(p); c = b.new_context(viewport=dict(width=w, height=h), device_scale_factor=1, has_touch=w < 500); g = c.new_page(); log, net = [], []
    g.on("console", lambda m: log.append(f"{m.type}: {m.text[:300]}")); g.on("pageerror", lambda e: log.append("exception: " + str(e)[:300]))
    g.on("request", lambda r: net.append(r.url[:120]) if not r.url.startswith(("data:", "blob:")) and not r.url.endswith(os.path.basename(PAGE)) else None)
    t = time.time(); g.goto("file://" + PAGE); g.wait_for_selector("html[data-ready]", state="attached", timeout=30000); g.add_style_tag(content="html{scroll-behavior:auto!important}"); return b, g, log, net, round(time.time() - t, 2)


def layout(size):
    """Every control at one window size: no error, no request, nothing wider than the window."""
    from playwright.sync_api import sync_playwright
    w, h = size; R = []; ok = lambda n, v, info="": R.append((f"{w}x{h}: {n}", bool(v), str(info)))
    with sync_playwright() as p:
        b, g, log, net, t = open_page(p, w, h); ok("page is ready", t < 10, f"{t} s"); ok("both 3D views run", g.evaluate("!!WG24.SV && !!WG24.V && !!WG24.MV && document.querySelectorAll('.gl canvas').length === 2"))
        for i, s in enumerate(g.evaluate("[...document.querySelectorAll('[data-nav]')].map(s => s.id)")):
            g.evaluate("i => document.getElementById(i).scrollIntoView()", s); g.wait_for_timeout(1000 if s in ("system", "generator") else 150)
            if SHOTS: g.screenshot(path=os.path.join(SHOTS, f"{w}-{i + 1:02d}-{s}.png"))
        fits = "() => { const c = i => { const h = document.getElementById(i), k = h.querySelector('canvas'); return Math.abs(k.width / k.height - h.clientWidth / h.clientHeight) < .01; }; return [c('sys-gl'), c('gen-gl')]; }"
        g.set_viewport_size(dict(width=int(w * .85), height=int(h * .9)))
        for s in ("system", "generator", "where", "calculator"): g.evaluate("i => document.getElementById(i).scrollIntoView()", s); g.wait_for_timeout(300)
        ok("3D views follow the window", all(g.evaluate(fits)), g.evaluate(fits)); g.set_viewport_size(dict(width=w, height=h)); g.wait_for_timeout(300); ok("nothing is wider than the window at the start", g.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        used = g.evaluate(USE_ALL); ok("all buttons, sliders and regions were used", used[0] > 55 and used[1] == 21 and used[2] > 20, f"{used[0]} buttons, {used[1]} slider positions, {used[2]} regions"); g.wait_for_timeout(500)
        ok("nothing is wider than the window with everything open", g.evaluate("document.documentElement.scrollWidth <= innerWidth") and not g.evaluate(WIDE), g.evaluate(WIDE)); ok("no console message", not log, log[:5]); ok("no network request", not net, net[:5]); b.close()
    return R


def content(_):
    """What the page says and does, compared with the project files."""
    from playwright.sync_api import sync_playwright
    from PIL import Image, ImageChops
    R = []; ok = lambda n, v, info="": R.append((n, bool(v), str(info))); H, B, G, CU, ST, P = load("calculations/wind_house.json"), load("parts/parts.json"), load("where/summary.json"), load("calculations/power_curve.json")["curve"], load("calculations/structure.json"), load("design_params.json"); n = lambda v: f"{v + 1e-9:,.0f}"; at = lambda v: next(c for c in CU if c["wind"] == v)
    with sync_playwright() as p:
        b, g, log, net, _t = open_page(p, 1440, 900); js = g.evaluate; words = lambda i: js("i => document.getElementById(i).innerText", i).replace(" ", " "); ans = words("answer")
        ok("answer: cost, gain, payback of the data files", all(x in ans for x in (n(B["total_eur"]) + " EUR", f"{H['by_mean_wind']['3.0']['wind_adds']} to {H['by_mean_wind']['5.0']['wind_adds']} kWh", f"{H['by_mean_wind']['4.5']['wind_adds']} kWh", f"{G['ten_best'][0]['payback_years']} years")), ans[:80])
        ok("answer: not built, magnets give no energy, solar first", all(x in ans for x in ("Nothing has been built or tested", "Magnets alone give no energy", "Buy solar modules first", "As an investment this machine is weak"))); ok("answer: link to version 1 leads to a file", os.path.exists(os.path.join(APP, js("document.querySelector('.nav-other a').getAttribute('href')"))))
        film = os.path.exists(os.path.join(ROOT, "film/wind-film.mp4")); ok("film: player when the file exists, a short text when not", js("document.getElementById('film-v').hidden") != film and (film or "not finished" in words("film")), "film is there" if film else "PLACEHOLDER, the film is missing")
        # calculator against the simulation of the house
        X = "x => { const r = WG24.yearly({ ground: 'open field', price: WG24.D.year.price, cost: WG24.D.year.cost, ...x }, WG24.D.year); return { ...r, back: r.back === Infinity ? null : r.back }; }"
        for w, q in H["by_mean_wind"].items(): r = js(X, dict(wind=float(w))); ok(f"calculator equals the simulation at {w} m/s", abs(r["gain"] - q["wind_adds"]) <= .51, f"{r['gain']:.1f} and {q['wind_adds']} kWh"); r["back"] and w in B["payback_years"] and ok(f"calculator: payback at {w} m/s as in the parts list", abs(r["back"] - B["payback_years"][w]) < max(.6, .02 * B["payback_years"][w]), f"{r['back']:.1f} and {B['payback_years'][w]} years")
        G2 = [js(X, dict(wind=4.5, ground=k))["gain"] for k in ("open field", "farm with hedges", "village")]; ok("calculator: hedges and houses take energy", G2[0] > G2[1] > G2[2], [round(x) for x in G2]); r = js(X, dict(wind=2)); ok("calculator: little wind never pays back", r["back"] is None or r["back"] > 200, r["back"])
        js("() => { const r = document.getElementById('r-mean'); r.value = 5; r.dispatchEvent(new Event('input')); }"); ok("calculator: slider changes the text", f"{H['by_mean_wind']['5.0']['wind_adds']} kWh a year" in words("calculator"))
        # what flows now
        E = lambda **k: js("s => WG24.energy(s, WG24.D.now)", dict(dict(wind=0, need=400, full=False, cut=False, brake=False), **k)); A = H["assumptions"]
        for v in (3., 4., 5., 6., 7., 8., 10., 15., 20., 25.): e, c = E(wind=v), at(v); ok(f"power, speed and push at {v:g} m/s as in the power curve", abs(e["gen"] - c["dc_W"]) < .1 and abs(e["rpm"] - c["rpm"]) < .1 and abs(e["thrust"] - c["thrust_N"]) < .1, f"{e['gen']:.1f} W, {e['rpm']:.0f} rpm")
        F = ST["furling_curves"]["expected"]["charging"]; D = [abs(E(wind=v)["yaw"] - y) for v, y in zip(F["wind_m_s"], F["yaw_deg"]) if v <= 25]; ok("rotor turned away as in the storm curve", max(D) < .1, f"{len(D)} winds, largest difference {max(D):.3f} degrees")
        e = E(wind=0); ok("no wind: nothing from the generator, the battery supplies the house", e["gen"] == 0 and e["conv"] == 0 and e["batt"] < 0 and e["ac"] == 400); e = E(wind=8, full=True, need=0); ok("batteries full, no demand: all goes to the dump load", e["conv"] == 0 and abs(e["dump"] - e["gen"]) < 1e-6 and e["dump"] > 200, round(e["dump"]))
        e = E(wind=8, brake=True); ok("brake closed: no power, the rotor creeps", e["gen"] == 0 and 0 < e["rpm"] < 60, round(e["rpm"])); e = E(wind=6, cut=True, need=2000); ok("power cut: only the backup socket, mains 0", e["mains"] == 0 and e["ac"] == 100 and e["off"] == 1900)
        bad = js("""() => { const m = WG24.D.now, B = []; for (let wind = 0; wind <= 25; wind += .5) for (const full of [false, true]) for (const cut of [false, true]) for (const brake of [false, true]) for (let need = 0; need <= 3000; need += 150) { const e = WG24.energy({ wind, full, cut, brake, need }, m), k = [wind, full, cut, brake, need].join(), draw = e.ac > 0 ? m.inv * e.ac + m.on_w : 0;
          if (![e.gen, e.conv, e.dump, e.ac, e.mains, e.off].every(v => v >= 0 && isFinite(v))) B.push('range ' + k); if (Math.abs(e.ac + e.mains + e.off - need) > 1e-6) B.push('demand ' + k); if (full && e.batt > 1e-6) B.push('overfull ' + k); if (!full && e.dump) B.push('dump ' + k); if (e.conv > m.limit + 1e-6) B.push('limit ' + k);
          if (Math.abs(e.conv - draw - e.batt) > 1e-6) B.push('anker ' + k); if (e.conv + e.dump > e.gen + 1e-6) B.push('more out than in ' + k); if (brake && e.gen) B.push('brake ' + k); if (cut && e.mains) B.push('mains ' + k); } return B; }"""); ok("energy balance in 8,568 states", not bad, bad[:4])
        # 3D: the system
        js("document.getElementById('system').scrollIntoView()"); case = "async i => { document.querySelectorAll('#sys-cases button')[i].click(); await new Promise(r => setTimeout(r, 2600)); const s = WG24.SV, a = s.theta; await new Promise(r => setTimeout(r, 400)); return dict = { turns: s.theta !== a, yaw: s.yaw, tail: s.tail, e: WG24.e, flow: Object.entries(s.flow).filter(([, f]) => f.g.visible).map(([k]) => k), text: document.getElementById('sys-state').textContent, reads: document.getElementById('sys-reads').innerText }; }".replace("return dict = ", "return ")
        L, GO, S, FU, CT = [js(case, i) for i in range(5)]; ok("system: light and good wind, energy flows to the Anker, rotor turns", all(q["turns"] and {"generator", "converter", "input"} <= set(q["flow"]) and "dump" not in q["flow"] for q in (L, GO)) and GO["e"]["gen"] > L["e"]["gen"], GO["flow"])
        ok("system: storm turns rotor and tail to the calculated angles", abs(S["yaw"] - S["e"]["yaw"]) < .5 and abs(S["tail"] - S["e"]["tail"]) < .5 and S["yaw"] > 50 and "Storm" in S["text"], f"{S['yaw']:.0f} and {S['tail']:.0f} degrees"); ok("system: full batteries send the energy to the heater", "dump" in FU["flow"] and "converter" not in FU["flow"] and "heat" in FU["text"], FU["flow"])
        ok("system: power cut, backup only", "backup" in CT["flow"] and not {"mains", "to_meter", "house_circuits"} & set(CT["flow"]) and "power cut" in CT["reads"].lower() and js("document.querySelector('.tags [data-dev=meter]').textContent") == "Mains: power cut", CT["flow"])
        still = js("async () => { Object.assign(WG24.S, { wind: 0, cut: false, full: false, brake: false }); WG24.draw(); await new Promise(r => setTimeout(r, 300)); const s = WG24.SV, a = s.theta; await new Promise(r => setTimeout(r, 400)); return [s.theta === a, s.gust.visible, document.getElementById('sys-state').textContent]; }"); ok("system: no wind, the rotor stands still", still[0] and not still[1] and "stands still" in still[2], still[2][:60])
        names = js("[...document.querySelectorAll('.tags button')].map(x => { x.click(); return [x.textContent, document.querySelector('#sys-part h3')?.textContent, WG24.D.dev[x.dataset.dev][0]]; })"); ok("system: click on a name explains the part", len(names) > 5 and all(a[1] == a[2] for a in names), len(names))
        # 3D: the wind generator
        shot = lambda: Image.open(io.BytesIO(g.locator("#gen-gl canvas").screenshot())).convert("RGB"); moved = lambda: sum(ImageChops.difference(*[(shot(), g.wait_for_timeout(250))[0] for _ in range(2)]).convert("L").histogram()[12:]); js("document.getElementById('generator').scrollIntoView()"); wind = lambda i: g.locator("#gen-wind button").nth(i).click()
        wind(3); g.wait_for_timeout(1500); a = moved(); r = words("gen-reads"); c = at(8.); ok("generator: turns at 8 m/s, values of the power curve", a > 300 and f"{n(c['dc_W'])} W" in r and f"{n(c['rpm'])} rpm" in r and f"{n(c['thrust_N'])} N" in r, f"{a} pixels changed"); wind(0); g.wait_for_timeout(4500); a = moved(); r = words("gen-reads"); ok("generator: stands still without wind, 0 W", a == 0 and js("WG24.GEN.w") == 0 and "0 W" in r and "0 rpm" in r, f"{a} pixels changed")
        view = lambda k: js("async k => { document.querySelectorAll('#gen-views button')[k].click(); await new Promise(r => setTimeout(r, 2600)); return { ...WG24.V.state, yaw: WG24.V.yaw, tail: WG24.V.tail }; }", k); q = view(1); ok("generator: exploded view", q["explode"] > .5, q["explode"]); q = view(5); i = F["wind_m_s"].index(25.); ok("generator: storm view has the calculated angle", q["storm"] and abs(q["yaw"] - F["yaw_deg"][i]) < 1, f"{q['yaw']:.0f} degrees, tail {q['tail']:.0f}"); view(0)
        M = load("cad/parts_manifest.json")["parts"]; Q = js("WG24.D.geo.parts.map(q => [q.id, q.qty])"); have = {i for i, _q in Q}; cnt = lambda s: sum(q for i, q in Q if i == s); ok("generator: 32 magnets, 12 coils, 3 blades", cnt("magnet") == P["generator"]["magnets_total"] and cnt("coil") == 12 and cnt("blade_segment_1") == 3, [cnt("magnet"), cnt("coil"), cnt("blade_segment_1")]); ok("generator: every part that the CAD puts on the machine is in the model", {q["id"] for q in M if q["instances"]} <= have, sorted({q["id"] for q in M if q["instances"]} - have)[:5] or len(have))
        B_ = g.locator("#gen-gl canvas").bounding_box(); g.wait_for_timeout(600); hit = ""
        for x, y in ((.5, .5), (.5, .42), (.5, .6), (.45, .5), (.55, .5), (.5, .7)):
            g.mouse.click(B_["x"] + B_["width"] * x, B_["y"] + B_["height"] * y); g.wait_for_timeout(120); hit = js("document.querySelector('#gen-part h3')?.textContent || ''")
            if hit: break
        ok("generator: click on a part shows name, material, weight", hit and all(k in words("gen-part") for k in ("Material", "Weight", "Pieces")), hit); a = js("WG24.V.cam.position.toArray()"); g.mouse.move(B_["x"] + 200, B_["y"] + 200); g.mouse.down(); g.mouse.move(B_["x"] + 330, B_["y"] + 230, steps=5); g.mouse.up(); g.wait_for_timeout(300); ok("generator: the mouse turns the view", js("WG24.V.cam.position.toArray()") != a)
        # map
        T = list(csv.DictReader(open(os.path.join(ROOT, "where/regions.csv"), encoding="utf-8"))); V = js("WG24.D.map.regions"); K = {(q["name"], q["state"]): q for q in V}; bad = [t["region"] for t in T if (t["region"], t["state"]) not in K or abs(K[t["region"], t["state"]]["wind"] - float(t["wind"])) > .051 or abs(K[t["region"], t["state"]]["gain"] - float(t["gain_kwh"])) > .5]; ok("map: all regions equal regions.csv", not bad and len(V) == len(T), bad[:4] or f"{len(T)} regions")
        js("() => { const s = document.getElementById('region'); s.value = '0'; s.onchange(); }"); t = words("place"); q = G["ten_best"][0]; ok("map: best region with wind, gain, payback, verdict", all(str(x) in t for x in (q["region"], q["wind"], q["gain_kwh"], q["payback_years"] + " ", "strong enough")), t[:90].replace("\n", " "))
        js("document.getElementById('where').scrollIntoView()"); g.fill("#town", "Husum"); g.keyboard.press("Enter"); g.wait_for_timeout(150); t = words("place"); ok("map: town search", t.startswith("Husum") and "kWh" in t and js("WG24.place.wind") > 3, t[:80].replace("\n", " ")); ok("map: wind rose of the nearest station", js("document.querySelectorAll('#rose svg path').length") >= 12 and "km away" in words("rose-text"), words("rose-name"))
        mb = g.locator("#map canvas").bounding_box(); g.mouse.click(mb["x"] + mb["width"] * .45, mb["y"] + mb["height"] * .45); g.wait_for_timeout(150); t = words("place"); ok("map: click on the map", "square kilometer" in t, t[:80].replace("\n", " ")); w = js("WG24.place.wind"); g.click("#place-calc"); ok("map: the wind goes to the calculator", abs(js("WG24.X.wind") - max(2, w)) < .051, js("WG24.X.wind"))
        # proof, schematic, parts, tests
        ids = re.findall(r"^## (\d+)\.", read("EVIDENCE.md"), re.M); shown = js("[...document.querySelectorAll('.proof')].map(e => e.id.slice(6))"); ok("proof: every numbered proof is there", shown == ids, shown); ok("proof: charts are drawn", js("[...document.querySelectorAll('[data-proof]')].filter(h => h.querySelector('svg, img')).length") >= 5)
        vb = "document.querySelector('.paper svg').getAttribute('viewBox').split(' ').map(Number)[2]"; seg = "i => document.querySelectorAll('#schematic .seg button')[i].click()"; a = js(vb); js(seg, 0); z = js(vb); js(seg, 2); ok("schematic: zoom and back", z < a * .75 and js(vb) == a, [a, z])
        sort = "i => { const t = document.querySelector('.bom'); t.querySelector(`[data-sort='${i}']`).click(); return [...t.tBodies].map(b => [...b.rows].slice(1).map(r => +r.children[i].dataset.v)); }"; up, down = js(sort, 5), js(sort, 5); ok("parts: sorting by price", all(x == sorted(x) for x in up) and all(x == sorted(x, reverse=True) for x in down) and len(up) == len(B["groups"])); ok("parts: groups and total add up", all(abs(sum(x) - v) < 1 for x, v in zip(up, B["groups"].values())) and abs(sum(map(sum, up)) - B["total_eur"]) < 1, round(sum(map(sum, up)), 2))
        ids = re.findall(r"^\| (W\d+) \|", read("tests.md"), re.M); ok("tests: complete and unchecked", js("[...document.querySelectorAll('[data-test]')].map(e => e.dataset.test)") == ids and not js("document.querySelectorAll('[data-test]:checked').length"), len(ids)); js("document.querySelector('[data-test=W1]').click()"); one = js("document.querySelector('[data-gate]').innerText"); g.reload(); g.wait_for_selector("html[data-ready]", state="attached"); ok("tests: a mark survives a reload", "1 of" in one and js("document.querySelector('[data-test=W1]').checked"), one.replace("\n", " "))
        # words
        js("document.querySelectorAll('details').forEach(d => d.open = true)"); full = js("document.body.innerText").replace(" ", " "); lic = js("document.querySelector('#licenses pre').innerText"); page = full.replace(lic, ""); bad = [x for x in ("undefined", "NaN", "{{", "Infinity", "[object", "—", "TODO", "PLACEHOLDER") if x in page]; ok("no broken words, no em dash", not bad, bad); ok("no promise that it pays off", not re.search(r"pays off|worth it|good investment", page, re.I), re.findall(r".{30}(?:pays off|worth it|good investment).{20}", page, re.I)[:3]); ok("[TEST] is never used as evidence", "[TEST]" not in page)
        ok("no private path in the page", not re.search(r"/Users/|/home/", open(PAGE, encoding="utf-8").read())); ok("page is below 15 MB", os.path.getsize(PAGE) < 15e6, f"{os.path.getsize(PAGE) / 1e6:.2f} MB"); ok("no console message, no request", not log and not net, (log + net)[:4]); b.close()
    return R


def start(_):
    """The start page, at its first place and as index.html in the root of a copy of the project: cards, links, old links."""
    from playwright.sync_api import sync_playwright
    R = []; ok = lambda n, v, info="": R.append(("start page: " + n, bool(v), str(info))); P1 = json.load(open(os.path.join(REPO, "Magnetic-Generator/05-Simulations/stream_map.json"), encoding="utf-8")); CU = load("calculations/power_curve.json")["curve"]; first = os.path.join(APP, "start.html")
    with tempfile.TemporaryDirectory() as d, sync_playwright() as p:
        d = os.path.realpath(d); shutil.copy(first, os.path.join(d, "index.html"))
        for q in ("Magnetic-Generator", "Version-2-Wind"): os.symlink(os.path.join(REPO, q), os.path.join(d, q))
        b = chrome(p)
        for name, url in (("first place", "file://" + first), ("root", "file://" + os.path.join(d, "index.html"))):
            for w, h in SIZES:
                g = b.new_context(viewport=dict(width=w, height=h)).new_page(); log = []; g.on("console", lambda m: log.append(m.text[:160])); g.on("pageerror", lambda e: log.append(str(e)[:160])); g.goto(url); g.wait_for_load_state(); js = g.evaluate
                cards = js("[...document.querySelectorAll('article')].map(a => { const r = a.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; })"); side = abs(cards[0][1] - cards[1][1]) < 1
                ok(f"{name}, {w}: two cards, nothing too wide, pictures there", len(cards) == 2 and side == (w > 720) and js("document.documentElement.scrollWidth <= innerWidth && [...document.images].every(i => i.naturalWidth > 0)")); w > 720 and ok(f"{name}, {w}: fits on one screen", js("document.documentElement.scrollHeight <= innerHeight + 1"), js("document.documentElement.scrollHeight"))
                name == "root" and ok(f"{name}, {w}: no console message", not log, log[:3])
                if SHOTS and name == "root": g.screenshot(path=os.path.join(SHOTS, f"{w}-start.png"), full_page=True)
                g.close()
            g = b.new_page(); g.goto(url); L = g.evaluate("[...document.querySelectorAll('main a')].map(a => a.href)"); T = g.evaluate("document.body.innerText"); lost = [x for x in L if not os.path.exists(x.split("#")[0][7:])]; ok(f"{name}: links lead to files", not lost and len(L) == 6, lost)
            for tag, want in (("#film", "Magnetic-Generator.html#film"), ("#system", "Magnetic-Generator.html#system"), ("#generator", "Magnetic-Generator.html#generator"), ("#calculator", "Magnetic-Generator.html#calculator"), ("#wind", "Wind-Generator.html#generator"), ("#wind-film", "Wind-Generator.html#film"), ("#wind-where", "Wind-Generator.html#where"), ("#other", "#other")):
                g = b.new_page(); g.goto(url + tag, wait_until="commit"); g.wait_for_timeout(700); ok(f"{name}: {tag} leads to {want}", g.url.endswith(want) and (tag == "#other" or g.evaluate("i => !!document.getElementById(i)", want.split("#")[1])), g.url.split("/")[-1]); g.close()
        top = P1["operating"][-1]; six = next(c["dc_W"] for c in CU if c["wind"] == 6.); ok("numbers of both cards equal the data files", f"{top['dc_w']:.0f} W, day and night" in T and f"{six:.0f} W at 6 m/s" in T, [top["dc_w"], six]); ok("says that nothing is built", "Nothing has been built or tested" in T and T.count("Not built, not tested") == 2); b.close()
    return R


def rebuild(_):
    """A second build must give the same page, byte for byte: the page is up to date with the project files."""
    with tempfile.TemporaryDirectory() as d: out = os.path.join(d, "page.html"); r = subprocess.run([sys.executable, "-B", os.path.join(APP, "build.py")], capture_output=True, text=True, env=dict(os.environ, WG24_OUT=out)); same = r.returncode == 0 and open(out, "rb").read() == open(PAGE, "rb").read()
    return [("build: runs", r.returncode == 0, r.stderr[-300:]), ("build: the page is up to date with the project files", same, "")]


if __name__ == "__main__":
    if SHOTS: os.makedirs(SHOTS, exist_ok=True)
    t0 = time.time()
    with ProcessPoolExecutor(5) as X: jobs = [X.submit(content, 0), *[X.submit(layout, s) for s in SIZES], X.submit(start, 0), X.submit(rebuild, 0)]; R = [q for j in jobs for q in j.result()]
    bad = [x for x in R if not x[1]]; json.dump(dict(page=os.path.basename(PAGE), date=time.strftime("%Y-%m-%d %H:%M"), browser="Chrome", passed=len(R) - len(bad), failed=len(bad), checks=[dict(name=a, passed=bool(b), info=i) for a, b, i in R]), open(os.path.join(HERE, "browser_test_result.json"), "w"), indent=1)
    for a, _b, i in bad: print("FAILED", a, "|", i)
    print(f"{len(R) - len(bad)} of {len(R)} checks passed in {time.time() - t0:.0f} s"); sys.exit(bool(bad))
