#!/usr/bin/env python3
"""Builds Magnetic-Generator.html: one file, works offline, every number comes from the project files.
    .venv/bin/python 12-Interactive-HTML/build.py            build
    .venv/bin/python 12-Interactive-HTML/build.py --check    build, then run the browser test in Chrome
Needs once per change: Python packages of .venv; Blender for the routes of the energy flow (cached in src/cache). MG40_OUT=<file> writes to another place."""
import base64, gzip, html, json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, "src"); sys.path.insert(0, SRC); sys.dont_write_bytecode = True
import collect as C
from collect import fail, load, need, rnd, text
import mdhtml
from mdhtml import inline, rows, section, table
esc = html.escape; rd = lambda f: open(os.path.join(SRC, f), encoding="utf-8").read(); b64 = lambda b: base64.b64encode(b).decode()
def f(v, d=0): s = f"{float(v) + 1e-9:,.{d}f}"; return s.replace("-", "−")
def g(v): return f"{float(v):g}"
def rx(pattern, s, what):
    m = re.search(pattern, s)
    if not m: fail(f"could not read {what}; pattern {pattern!r}")
    return m.group(1) if len(m.groups()) == 1 else m.groups()

SYS_MD, IDEAS_MD, TEST_MD, INST_MD = "03-Engineering/anker-system.md", "02-Concepts/energy-hypotheses.md", "15-Testing/anker-tests.md", "14-Assembly-Guide/anker-installation.md"

def system_section(P, H, SM, chk, V):
    """Clickable devices of the 3D view (id, pattern on 'group|part|name', title, text) and labels (anchor, text, device)."""
    D = [("modules", r"^Solar\||module_\d|solar_plug|conduit_modules|sleeve_modules", "4 solar modules", f"In the simulation 440 W each, south, 35°. Modules 1 and 2 have their own input at the Anker. Modules 3 and 4 share input 3, so that input 4 is free for the generator."),
         ("valves", r"motor_valve", "Two water valves with motor", f"One per nozzle. They open only while they get 24 V. Without power they close by themselves within {V['close']} seconds."),
         ("generator", r"^Generator\|", "Magnet generator MG-40", f"{P['magnets']['count_total']} neodymium magnets on two discs turn past {P['stator']['coils']} copper coils. Water turns the discs. Without water it stands still and gives nothing."),
         ("box", r"^Connection box\||generator_cable$", "Connection box", f"Turns the alternating current of the generator into direct current. Holds the fuse, the isolator, the trip board for {V['trip']} V and the controller of the water valves. Two sensors in the coils tell it to close the water above about {V['hot']} °C. The lamp is in the house."),
         ("damper", r"arrester", "Small box at the Anker", "Surge arrester and damper. They catch voltage peaks in the long cable before they reach the battery."),
         ("stream", r"^Stream\|", "Stream, intake and pipe", f"The pipe brings the water from the intake down to the generator. {g(SM['static_drop_m'])} m of drop is the maximum. The picture shows only {f(chk['drop_drawn_m'], 1)} m."),
         ("anker", r"^Battery\||earth_wire$|battery_input|backup_connector|grid_connector", "Anker SOLIX Solarbank 4 E5000 Pro", f"Battery with {f(H['model']['devices']['SB4']['cap'])} Wh and inverter. It works with solar inputs from 16 to 50 V. More than {g(P['limits']['main_winding_input_absolute_max_V'])} V destroys an input."),
         ("supply", r"supply_|valve_cable", "24 V supply for the water valves", f"Hangs on the backup socket of the Anker. A small buffer battery keeps the valves working for about {V['buffer']} day without mains and without Anker."),
         ("backup", r"^Loads\||backup_cable|lamp_|router_|refrigerator_", "Loads on the backup socket", f"Refrigerator, router and light. In a power cut they change over to the battery within {V['ms']} ms (maker's value)."),
         ("socket", r"energy_socket|energy_plug|grid_cable", "Energy socket", f"Here the Anker feeds the house with up to {V['pac']} W at 230 V. An electrician fits it with its own circuit."),
         ("house", r"house_socket|breaker|house_wiring", "Other sockets of the house", "Battery and mains supply them together. In a power cut they are dead."),
         ("meter", r"meter|service_cable", "Meter and smart meter", "The smart meter tells the Anker how much the house needs right now.")]
    L = [("modules", "Solar modules", "modules"), ("generator_roof", "Magnet generator", "generator"), ("box_top", "Connection box", "box"), ("intake", "Stream", "stream"), ("battery_top", "Anker", "anker"), ("refrigerator_top", "Backup socket", "backup"), ("meter", "Mains", "meter"), ("house_socket", "Other sockets", "house")]
    return D, L

def differ(K, B):
    """Numbers in the documents that differ from the data files. The page copies some tables from the documents, so rebuild after they are corrected."""
    n = lambda v: f"{v:,}"; k = lambda c: n(K[c]["to_house_kwh"]); h = lambda c: n(K[c]["hours_with_mains"]); base = [k("sun_sb4"), k("sun_gen_100"), k("sun_gens_2"), n(B["stage1"]), n(B["stage2"])]
    want = {SYS_MD: base + [k("sun_gens_3"), k("east_west"), n(B["bench"])], "../README.md": base[:1] + base[3:], "17-Final-Report/final-report.md": base, IDEAS_MD: base[:3] + [k("sun_gens_3"), k("east_west"), h("island_100_4"), h("island_100_11")]}
    return [f"{p}: {v} not found" for p, q in want.items() for v in q if v not in text(p)]

def main():
    T0 = time.time(); H, SM, MP, P = load("05-Simulations/anker_house.json"), load("05-Simulations/stream_map.json"), load("05-Simulations/anker_mppt.json"), load("03-Engineering/design_params.json"); sysmd = text(SYS_MD); chk = load("08-Blender/anker_check.json"); K = H["cases"]; M = H["model"]
    GRID, PATHS, PARTS = C.house_grid(), C.flow_paths(), C.parts(); COST = C.costs(PARTS); B = COST["B"]; import fields, geometry; GEO, FIELD = geometry.build(P), fields.lines(P); W = P["stator"]["winding_variants"]["anker60"]; op = SM["operating"]; top = op[-1]
    if [W["turns"], W["strands"]] != SM["winding"]: fail("design_params.json and stream_map.json describe different windings")
    V = dict(trip=rx(r"\*\*Trip board, ([\d.]+) V", sysmd, "the trip voltage"), pac=int(rx(r"\| (\d+) W on a normal plug", sysmd, "the power at the plug")), work1=rx(r"Your work in a year \| about (\d+) hour", text("../README.md"), "the work for stage 1"), work2=rx(r"\| (\d+ to \d+) hours more", text("../README.md"), "the work for stage 2"))
    V |= dict(ms=rx(r"changes over to the battery within (\d+) ms", sysmd, "the time of the backup socket"), stop=rx(r"shows more than (\d+) V", text(TEST_MD), "the voltage for a stop"), buffer=rx(r"[Aa]bout (\d+) day", next(r["note"] for r in PARTS if r["ref"] == "BT1"), "the time of the buffer battery"), day=rx(r"Prices of (\d{4}-\d\d-\d\d)", text("13-Bill-of-Materials/bom-anker.md"), "the date of the prices"), rec=len(load("05-Simulations/weather/stations.json")), close=rx(r"closes without power \(1 inch, 24 V, (\d+) s\)", sysmd, "the closing time of the valves"), hot=rx(r"a coil hotter than about (\d+) °C", sysmd, "the temperature limit of the coils"))
    lim = rx(r"above (\d+) V for (\d+) minutes \|[^|]*\| closes, tries again after (\d+) hour", sysmd, "the upper limit of the valve controller"); CTL = dict(zip(("load_lost_v", "load_lost_min", "retry_h"), map(int, lim))) | dict(reserve_pct=int(rx(r"## Power cuts: set a reserve of (\d+) %", sysmd, "the reserve")), empty_pct=int(rx(r"backup socket works down to (\d+) % of charge", sysmd, "the lowest charge")))
    full = K["sun_sb4"]; one, two = K["sun_gen_100"], K["sun_gens_2"]; add, share = B["added_kwh"], one["share_pct"]
    if one["to_house_kwh"] - full["to_house_kwh"] != add: fail("bom-anker.json is older than anker_house.json. Run 13-Bill-of-Materials/build_bom_anker.py again.")
    # power of one generator at each drop; at the highest drop the exact operating point is used instead of the rounded table
    sites = [dict(drop=s["static_drop_m"], max_w=s["max_dc_w"], w_per_ls=s["max_dc_w"] / s["water_l_s"], turns=s["turns"], strands=s["strands"], open_v=s["worst_open_v"]) for s in SM["sites"]]; sites[-1]["w_per_ls"] = top["dc_w"] / top["water_l_s"]
    if sites[-1]["drop"] != SM["static_drop_m"]: fail("stream_map.json: the operating points do not belong to the highest drop")
    def interp(mod, gens, w, kwh):
        k = max(i for i in range(len(C.KWH) - 1) if C.KWH[i] <= kwh); u = (kwh - C.KWH[k]) / (C.KWH[k + 1] - C.KWH[k]); at = lambda q: sum(a * GRID["cases"][f"{mod}-{gens}-{q}-{C.KWH[k + j]}"]["kwh"] for j, a in ((0, 1 - u), (1, u)))
        if not gens: return at(0)
        i = max(i for i in range(len(C.WATT) - 1) if C.WATT[i] <= w); t = (w - C.WATT[i]) / (C.WATT[i + 1] - C.WATT[i]); return at(C.WATT[i]) * (1 - t) + at(C.WATT[i + 1]) * t
    CTRL = [dict(modules=a, gens=b, w=w, kwh=k, sim=GRID["cases"][f"{a}-{b}-{w}-{k}"]["kwh"], table=interp(a, b, w, k)) for a, b, w, k in C.CONTROL]; ERR = max(abs(c["sim"] - c["table"]) for c in CTRL)
    DEV, LAB = system_section(P, H, SM, chk, V); J, _ = C.glb_json("08-Blender/anker_system.glb"); names = {n["name"] for n in J["nodes"]}; anchors = json.loads(J["scenes"][0]["extras"]["anchors"])
    for q in ("generator_rotor", "stream_water", "Terrain", "motor_valve_A_indicator", "battery_light_bar", "connection_box_lid", "lamp_shade"):
        if q not in names: fail(f"anker_system.glb has no object {q}")
    for a, *_ in LAB:
        if a not in anchors: fail(f"anker_system.glb has no anchor {a}")
    if set(PATHS) != {n[5:] for n in names if n.startswith("flow_")}: fail("routes of the energy flow and anker_system.glb do not match. Save the Blender scene again.")
    data = rnd(dict(energy=dict(cap=M["devices"]["SB4"]["cap"], pch=M["devices"]["SB4"]["pch"], inv=M["inverter_factor"], on_w=M["inverter_on_w"], eta=M["battery_one_way"], reserve=CTL["reserve_pct"] / 100, empty=CTL["empty_pct"] / 100, tracker=M["tracker"], sun_w=round(GRID["sun_w"], -1), gen_w=top["dc_w"], pac=V["pac"], backup_w=100), ctl=CTL, buffer=V["buffer"],
        year=dict(grid=dict(cases={k: v for k, v in GRID["cases"].items() if k not in {"-".join(map(str, c)) for c in C.CONTROL}}, need=GRID["need"], kwh=C.KWH, watt=C.WATT), sites=sites, gen_max=top["dc_w"], cost={k: COST[k] for k in ("stage1", "gens", "spare")}), control=CTRL, price=M["price"], house=H["house_kwh"], cut=dict(full=H["outage_hours"]["SB4"], reserve=H["outage_hours"]["SB4_reserve"], cost={p: dict(kwh=full["to_house_kwh"] - K[k]["to_house_kwh"], eur=full["saving_eur"] - K[k]["saving_eur"]) for p, k in (("10", "sun_sb4"), ("20", "reserve_20"), ("30", "reserve_30"), ("50", "reserve_50"))}), op=[{k: o[k] for k in ("dc_w", "volts", "amps", "rpm", "coil_35c", "water_l_s")} for o in op],
        dev={d[0]: d[2:] for d in DEV}, sys=dict(devices=[[d[0], d[1]] for d in DEV], labels=LAB, paths=PATHS)), 7); blob = GEO.pop("blob"); data["geo"], data["field"] = GEO, FIELD

    # ---------------------------------------------------------------- pieces of the page
    def verdict(r): v = r[-1].lower(); return "yes" if r[0].startswith("**") else "no" if re.match(r"impossible|would destroy|dropped|far too small|too (small|weak|little)|not (worth|enough)|no gain|real physics|needs a person", v) else ""
    ideas = ""
    for i, h in enumerate(re.findall(r"^## (.+)$", text(IDEAS_MD), re.M)):
        t = re.sub(r"^[A-Z]\. | `\[\w+\]`$", "", h); R = rows(IDEAS_MD, h)
        ideas += f'<details class="idea"{" open" if i == 0 else ""}><summary>{esc(t)} <span>{len(R) - 1} ideas</span></summary>{table(R, "stack verdicts", verdict)}</details>'
    gates = []; expand = lambda s: [f"J{i}" for a, b in re.findall(r"J(\d+)(?: to J(\d+))?", s) for i in range(int(a), int(b or a) + 1)]
    for a, t in rows(TEST_MD, "Tests J", "#" + text(TEST_MD))[1:]: gates.append((a, expand(t)))
    TS = rows(TEST_MD, "Tests")[1:]
    if len(TS) < 12 or [r[0] for r in TS] != [f"J{i + 1}" for i in range(len(TS))] or {q for _, t in gates for q in t} != {r[0] for r in TS}: fail("anker-tests.md: the tests and the gates do not fit together")
    tests = "".join(f'<li><label><input type="checkbox" data-test="{r[0]}"><span><b>{r[0]}</b> {inline(r[1])}</span></label><details><summary>How and when passed</summary><p>{inline(r[2])}</p><p><strong>Passed when:</strong> {inline(r[3])}</p></details></li>' for r in TS); gate_html = "".join(f'<li data-gate="{" ".join(q)}"><span>{inline(a)}</span><b></b></li>' for a, q in gates)
    import csv; GP = [r for r in csv.DictReader(open(need("13-Bill-of-Materials/bom-generator.csv"), encoding="utf-8")) if r["total_eur"]]
    if abs(sum(float(r["total_eur"]) for r in GP) - B["generator_parts"]) > .01: fail("the parts of the generator do not add up to generator_parts in bom-anker.json")
    ship = float(rx(r"Shipping, about \d+ shops, ESTIMATE \| ([\d.]+)", text("13-Bill-of-Materials/bom-anker.md"), "shipping")); src = lambda s: "ESTIMATE" if "ESTIMATE" in s else s
    def row(part, maker, qty, unit, total, source, url="", note=""): name = f'<a href="{esc(url)}" target="_blank" rel="noreferrer">{esc(part)}</a>' if url.startswith("http") else esc(part); return f'<tr><th data-v="{esc(part.lower())}">{name}{f"<span>{inline(note)}</span>" if note else ""}</th><td data-l="Maker, article">{esc(maker)}</td><td class="n" data-l="Pieces" data-v="{qty}">{g(qty)}</td><td class="n" data-l="Each, EUR" data-v="{unit}">{f(unit, 2)}</td><td class="n" data-l="Total, EUR" data-v="{total}">{f(total, 2)}</td><td data-l="Price source" class="{"est" if src(source) == "ESTIMATE" else ""}">{esc(src(source))}</td></tr>'
    def block(name, R, extra=""): return f'<tbody data-block="{esc(name[0])}"><tr class="grp"><th colspan="4">{esc(name[0])}</th><td class="n">{f(name[1])}</td><td></td></tr>{extra}' + "".join(row(r["part"], r["manufacturer_article"], r["qty"], r["unit_eur"], r["total"], r["price_source"], r["url"], r["note"]) for r in R) + "</tbody>"
    by = lambda b: [r for r in PARTS if r["block"] == b]; th = "".join(f'<th><button type="button" data-sort="{i}">{t}</button></th>' for i, t in enumerate(("Part", "Maker, article", "Pieces", "Each, EUR", "Total, EUR", "Price source")))
    bom = f'<table class="bom stack"><thead><tr>{th}</tr></thead>' + block(("Stage 1: battery and modules", B["stage1"]), by("stage 1")) + block(("Bench test before stage 2", B["bench"]), by("bench test")) + block(("Stage 2: magnet generator", B["stage2"]), by("stage 2 box"), row("Magnet generator, water drive and tools", f"{len(GP)} positions, list below", 1, B["generator_parts"], B["generator_parts"], "sum of the list below") + row("Shipping of these parts, about 12 shops", "", 1, ship, ship, "ESTIMATE")) + "</table>"
    genbom = '<table class="bom stack"><thead><tr>' + th + "</tr></thead>"
    for gr in sorted({r["group"] for r in GP}): R = [r for r in GP if r["group"] == gr]; genbom += block((gr[2:], sum(float(r["total_eur"]) for r in R)), [dict(part=r["name"], manufacturer_article=" ".join(x for x in (r["manufacturer"], r["article"]) if x and x != "UNVERIFIED"), qty=float(r["shop_units"] or 1), unit_eur=float(r["unit_price_eur"] or r["total_eur"]), total=float(r["total_eur"]), price_source=r["price_basis"], url=r["link"], note=r["note"]) for r in R])
    genbom += "</table>"; svg = re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>|<!--.*?-->|<metadata>.*?</metadata>", "", text("06-Electronics/anker/anker-schematic.svg"), flags=re.S).strip().replace('<style type="text/css">*{', '<style type="text/css">.paper *{')
    mp = MP["cases"]["95 W"]; settings = len(mp["input holds 16 V"]["grid"]); tracker = [["What the input does at 16 V", "Lowest", "Middle", "Highest"]] + [[a, *(f"{mp[k][x]} %" for x in ("lowest", "median", "highest"))] for a, k in (("it holds 16 V", "input holds 16 V"), *((f"it stops and tries again after {t} s", next(k for k in mp if re.search(rf"\b{t} s\b", k))) for t in (5, 60)))]
    noz = lambda d: dict(zip(("nozzle", "pipe", "water", "head", "w", "bucket"), next((x for x in ([c.strip(" *").strip() for c in l.strip("|").split("|")] for l in text("14-Assembly-Guide/generator-assembly.md").splitlines() if l.startswith("| ") and l.count("|") == 7) if x[0].startswith(f"2 x {d} mm") and x[1] == "63 mm"), None) or fail(f"generator-assembly.md: no row for nozzles of {d} mm"))); wide, std = noz("10.5"), noz("9.2")
    for q in (wide, std): q["nozzle"] = q["nozzle"].replace("2 x ", ""); q["w"] = q["w"].split()[0]; q["water"] = g(round(float(q["water"].split()[0]), 1))
    est1 = sum(r["total"] for r in PARTS if r["block"] == "stage 1" and r["estimate"]); POSTER = "data:image/jpeg;base64," + b64(open(os.path.join(C.ROOT, "11-Animations/film-poster.jpg"), "rb").read()); env = dict(globals(), **locals())

    # ---------------------------------------------------------------- put together
    sheet, env["svg"] = env["svg"], "<!--SHEET-->"; page = re.sub(r"\{\{ (.+?) \}\}", lambda m: str(eval(m.group(1), env)), rd("template.html")); page = re.sub(r"(\d) (%|EUR|kWh|L/s|W|V|m|h|mm)(?![\w/])", "\\1\u00a0\\2", page).replace("<!--SHEET-->", sheet)      # a number and its unit stay on one line
    fonts = "".join(f"@font-face{{font-family:'{n}';font-weight:300 800;font-display:block;src:url(data:font/woff2;base64,{b64(open(os.path.join(SRC, 'vendor', fn), 'rb').read())}) format('woff2')}}" for n, fn in (("Sofia Sans", "sofia-sans-latin-wght-normal.woff2"), ("Sofia Sans Semi Condensed", "sofia-sans-semi-condensed-latin-wght-normal.woff2")))
    js = "\n;\n".join(rd(x) for x in ("vendor/three.bundle.js", "charts.js", "calc.js", "viewer.js", "system_view.js", "app.js")).replace("</script", "<\\/script"); pack = lambda b: b64(gzip.compress(bytes(b), 9, mtime=0))
    for a, b in (("/*{{CSS}}*/", fonts + rd("styles.css")), ("{{DATA}}", json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")), ("{{GEO}}", pack(blob)), ("{{GLB}}", pack(open(need("08-Blender/anker_system.glb"), "rb").read())), ("/*{{JS}}*/", js)): page = page.replace(a, b)
    left = re.findall(r"\{\{[^}]*\}\}", page[:page.index("three.js authors") if "three.js authors" in page else len(page)])
    if left: fail(f"unfilled placeholders {left[:5]}")
    out = os.environ.get("MG40_OUT", os.path.join(HERE, "Magnetic-Generator.html")); open(out, "w", encoding="utf-8").write(page)
    print(f"Built {out}\n  {os.path.getsize(out) / 1e6:.2f} MB, {len(GEO['parts'])} parts of the generator, error of the interpolation up to {ERR:.0f} kWh in {len(CTRL)} control cases, {time.time() - T0:.1f} s")
    for w in differ(K, B): print("  DOCUMENT AND DATA DIFFER:", w)
    if "--check" in sys.argv: sys.exit(subprocess.call([sys.executable, os.path.join(HERE, "tests", "browser_test.py")]))
if __name__ == "__main__": main()
