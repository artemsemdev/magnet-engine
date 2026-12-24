#!/usr/bin/env python3
"""Builds Wind-Generator.html: one file, works offline, every number comes from the project files.
    ../../Magnetic-Generator/.venv/bin/python build.py            build, about 15 s
    ../../Magnetic-Generator/.venv/bin/python build.py --check    build, then run the browser test in Chrome, about 1 minute
A missing file or two files that contradict each other stop the build. WG24_OUT=<file> writes to another place."""
import base64, gzip, html, json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, "src"); sys.path.insert(0, SRC); sys.dont_write_bytecode = True
import collect as C
from collect import fail, load, need, path, rnd, rx, text, warn
import geometry, mdhtml, scene_data, tail_travel, where_data
from mdhtml import image, inline, rows, section, table

esc = html.escape
EV, RULES, TESTS, STRUCT, REPORT, BOX = "EVIDENCE.md", "rules.md", "tests.md", "calculations/structure.md", "where/report.md", "electronics/README.md"
FILM, V1_PAGE = "film/wind-film.mp4", "../../Magnetic-Generator/12-Interactive-HTML/Magnetic-Generator.html"


def rd(f): return open(os.path.join(SRC, f), encoding="utf-8").read()
def b64(b): return base64.b64encode(b).decode()
def f(v, d=0): return f"{float(v) + 1e-9:,.{d}f}".replace("-", "−")
def g(v): return f"{float(v):g}"


def devices(D, V):
    """Clickable things of the system view (id, pattern on 'group|part|name', title, text) and labels (anchor, text, device)."""
    P, T = D["P"], D["P"]["tower"]
    dev = [("generator", r"^none$", "Wind generator", f"A rotor of {g(P['rotor']['diameter'] / 1000)} m with 3 printed blades turns {P['generator']['magnets_total']} magnets past {V['coils']} copper coils. The tail keeps it in the wind and turns it away in a storm."),
           ("mast", r"^Mast\|", "Mast", f"Steel tube of {T['tube'].replace('steel ', '')} mm, held by {T['guys']} ropes. The rotor axis is {g(T['hub_height'] / 1000)} m high, the highest blade tip {g(T['total_height_max'] / 1000)} m. The mast tilts down for service."),
           ("box", r"^Connection box\|", "Connection box", f"Steel cabinet at the foot of the mast. It turns the alternating current of the generator into direct current. The controller watches voltage, speed and heat. The trip board acts at {V['trip']} V, also without the controller."),
           ("dump", r"^Dump load\|", "Dump load", f"A heater in the open air. It takes the energy when all batteries are full, so that the rotor always has something to push against. It starts at {g(P['electrical']['dump_on_above_V'])} V and gets as hot as an oven."),
           ("buffer", r"^Buffer battery\|", "Buffer battery, 24 V", "LiFePO4, 25.6 V, 50 Ah. It takes every gust and holds the voltage steady. It stands in the house, free of frost."),
           ("converter", r"^Converter\||battery_input_4|input_4_", "Converter", f"Passes the energy on to input 4 of the Anker, at most {f(D['W']['assumptions']['converter_limit_W'])} W. It is isolated and limits the current to 12 A, so the {V['anker_max']} V limit of the Anker cannot be reached."),
           ("modules", r"^Solar\||module_\d|solar_plug|conduit_modules|sleeve_modules|modules_3_4|parallel_joint", "Solar modules", "As in version 1. They have their own inputs at the Anker. This view shows only what the wind does."),
           ("anker", r"^Battery\||earth_wire$|battery_input|input_\d|backup_connector|grid_connector", "Anker SOLIX Solarbank 4 E5000 Pro", f"Battery with {f(V['cap'])} Wh and inverter. Anker names its inputs for solar modules only. Test W3 has to show that it works with the converter."),
           ("backup", r"^Loads\||backup_cable|lamp_|router_|refrigerator_", "Loads on the backup socket", "Refrigerator, router and light. In a power cut they run from the battery."),
           ("socket", r"energy_socket|energy_plug|grid_cable", "Energy socket", f"Here the Anker feeds the house with up to {V['pac']} W at 230 V. An electrician fits it with its own circuit."),
           ("house", r"house_socket|breaker|house_wiring|house_circuit", "Other sockets of the house", "Battery and mains supply them together. In a power cut they are dead."),
           ("meter", r"meter|service_cable", "Meter and smart meter", "The smart meter tells the Anker how much the house needs right now.")]
    lab = [("hub", "Wind generator", "generator"), ("mast", "Mast", "mast", 1), ("box", "Connection box", "box"), ("dump", "Dump load", "dump"), ("buffer", "Buffer battery", "buffer"), ("converter", "Converter", "converter", 1), ("modules", "Solar modules", "modules"), ("battery_top", "Anker", "anker"), ("refrigerator_top", "Backup socket", "backup", 1), ("meter", "Mains", "meter"), ("house_socket", "Other sockets", "house", 1)]      # 1: hidden in the view of the whole system on a phone
    return dev, lab


def proofs(D):
    """The eight proofs of EVIDENCE.md: question, result, second check, text. A picture that the page draws itself is left out, a new picture is embedded."""
    head = rows(EV, "Proof: what this design is based on", "#" + text(EV)); L = head[1:]; src = text(EV)
    if [r[0] for r in L] != [str(i + 1) for i in range(len(L))] or len(L) != 8: fail("EVIDENCE.md: the summary table does not have the proofs 1 to 8 any more. Adapt the proof section of the page")
    drawn = {"proof_wind_tunnel.png": 2, "proof_rotor_family.png": 3, "proof_power_curve.png": 5, "furling.png": 7}; out = ""
    for n, q, a, c in L:
        m = re.search(rf"^## {n}\. (.+?)\n(.*?)(?=^## )", src, re.S | re.M)
        if not m: fail(f"EVIDENCE.md has no section {n}")
        body = m.group(2); fig = ""
        for x in re.findall(r"^[A-Z]{5,}\s*$", body, re.M): warn(f"EVIDENCE.md, section {n}: the line {x.strip()} is still a placeholder, left out here, also in the second check"); body = body.replace(x, ""); c = re.sub(r"; flow simulation[^;]*", "", c)
        for alt, p in re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", body):
            if drawn.get(os.path.basename(p)) == int(n): body = body.replace(f"![{alt}]({p})", "")
        body = re.sub(r"^Scripts?: (.+)$", lambda k: "Calculated by " + re.sub(r"\[([^\]]+)\]\([^)]+\)", r"`\1`", k.group(1)), body, flags=re.M); body = re.sub(r"^Details: \[([^\]]+)\]\([^)]+\)$", r"Details: `calculations/\1`", body, flags=re.M)
        if n in "468":      # no chart: the first table takes its place
            t = re.search(r"(?:^\|.*\n)+", body, re.M)
            if not t: fail(f"EVIDENCE.md, section {n} has no table")
            fig = mdhtml.render(EV, src=t.group(0)); body = body.replace(t.group(0), "")
        first = re.match(r"\s*([^\n|>!#\[*-][^\n]*)\n", body)      # the first paragraph is always visible
        if first and n not in "1": body = body[first.end():]
        elif n == "1": first = None
        out += (f'<article class="proof" id="proof-{n}"><div class="proof-text"><h3><span class="no">{n}</span>{inline(q)}</h3><p class="proof-result">{inline(a)}</p><p><strong>Checked a second way.</strong> {inline(c)}.</p>{f"<p>{inline(first.group(1))}</p>" if first else ""}'
                f'<details><summary>Read the calculation</summary>{mdhtml.render(EV, src=body)}</details></div><div class="proof-fig" data-proof="{n}">{fig}</div></article>')
    return out


def proof_data(D):
    S, C5 = D["S"]["furling_curves"], D["checks"]["power_curve"]; keep = ("wind_m_s", "yaw_deg", "thrust_N", "shaft_power_W")
    v = [float(x) for x in C5["points"]]
    return dict(area=3.14159265 * (D["P"]["rotor"]["diameter"] / 2000) ** 2, tunnel=[[q["tip_speed_ratio"], q["measured"], q["model"]] for q in sorted(D["checks"]["rotor"]["C"].values(), key=lambda q: q["tip_speed_ratio"])],
                family=[[q["blades"], q["tip_speed_ratio"], q["kWh_per_year"], q["parked_force_N_at_45ms"]] for q in D["family"]["designs"]], ours=[3, 4.5],
                machines={k: [[a, b] for a, b in zip(v, y)] for k, y in C5["measured"].items()}, storm={k: {q: S[k]["charging"][q] for q in keep} for k in ("expected", "tail turns late", "tail turns early")})


def tests():
    """Tests of tests.md in their three groups: a counter for every group and a list with check boxes."""
    src = text(TESTS); gates = lists = ""; n = 0
    for h in re.findall(r"^## (.+)$", src, re.M):
        if h == "Write down": continue
        R = rows(TESTS, h)[1:]; ids = [r[0] for r in R]
        if ids != [f"W{n + i + 1}" for i in range(len(R))]: fail(f"tests.md: the numbers below '{h}' are not in order")
        n += len(R); gates += f'<li data-gate="{" ".join(ids)}"><span>{esc(h)}</span><b></b></li>'
        lists += f'<h3>{esc(h)}</h3><ol class="tests">' + "".join(f'<li><label><input type="checkbox" data-test="{r[0]}"><span><b>{r[0]}</b> {inline(r[1])}</span></label><p><strong>Passed when:</strong> {inline(r[2])}</p></li>' for r in R) + "</ol>"
        lists = re.sub(r"\bstructure\.md\b", "the list below", lists); tail = src[src.index(f"## {h}"):].split("\n## ")[0].rsplit("|\n", 1)[-1].strip()
        if tail: lists += "".join(f"<p>{inline(p)}</p>" for p in tail.split("\n\n"))
    return gates, lists, n


def test_values():
    """Weights and loads for the tests, from structure.md."""
    m = re.search(r"^## Measure before the first storm\n(.*?)(?=^## )", text(STRUCT), re.S | re.M) or fail("structure.md has no section 'Measure before the first storm'")
    return mdhtml.render(STRUCT, src=m.group(1).replace("- [ ] ", "- "))


def parts_table(D):
    """All positions of the parts list, sortable."""
    def row(x):
        t, u = x["qty"] * x["unit_eur"], x.get("url") or ""; name = f'<a href="{esc(u)}" target="_blank" rel="noreferrer">{esc(x["name"])}</a>' if u.startswith("http") else esc(x["name"])
        note = "; ".join(str(x[k]) for k in ("note", "alternative") if x.get(k)); est = x["price_source"].startswith("ESTIMATE"); mk = " ".join(q for q in (x.get("maker_article") or "", ) if q)
        return (f'<tr><th data-v="{esc(x["name"].lower())}">{name}{f"<span>{inline(note)}</span>" if note else ""}</th><td data-l="Maker, article">{esc(mk)}</td><td data-l="Size">{esc(x.get("size") or "")}</td><td class="n" data-l="Pieces" data-v="{x["qty"]}">{g(x["qty"])}</td>'
                f'<td class="n" data-l="Each, EUR" data-v="{x["unit_eur"]}">{f(x["unit_eur"], 2)}</td><td class="n" data-l="Total, EUR" data-v="{t}">{f(t, 2)}</td><td data-l="Price source"{" class=est" if est else ""}>{esc(x["price_source"])}</td></tr>')
    o = '<table class="bom stack"><thead><tr>' + "".join(f'<th><button type="button" data-sort="{i}">{t}</button></th>' for i, t in enumerate(("Part", "Maker, article", "Size", "Pieces", "Each, EUR", "Total, EUR", "Price source"))) + "</tr></thead>"
    for name in dict.fromkeys(x["group"] for x in D["L"]):
        R = [x for x in D["L"] if x["group"] == name]; o += f'<tbody><tr class="grp"><th colspan="5">{esc(name[2:])}</th><td class="n">{f(sum(x["qty"] * x["unit_eur"] for x in R))}</td><td></td></tr>' + "".join(map(row, R)) + "</tbody>"
    return o + "</table>"


def main():
    T0 = time.time(); D = C.project(); P, S, W, B, G = D["P"], D["S"], D["W"], D["B"], D["G"]; N, A, at = G["numbers"], W["assumptions"], D["at"]
    v1 = json.load(open(os.path.join(C.V1, "05-Simulations", "anker_house.json"), encoding="utf-8")); v1md = open(os.path.join(C.V1, "03-Engineering", "anker-system.md"), encoding="utf-8").read(); M1 = v1["model"]; box, rep = text(BOX), text(REPORT)
    V = dict(trip=rx(r"until the thyristor fires at ([\d.]+) V", box, "the voltage of the trip board"), pac=int(rx(r"\| (\d+) W on a normal plug", v1md, "the power at the plug")), cap=M1["devices"]["SB4"]["cap"], coils=sum(len(p["instances"]) for p in D["man"]["parts"] if p["id"] == "coil"), anker_max=rx(r"The (\d+) V limit of the Anker", box, "the voltage limit of the Anker"),
             day=rx(r"Prices of (\d{4}-\d\d-\d\d)", text("parts/parts.md"), "the date of the prices"), solar_eur=rx(r"cost about ([\d,]+) EUR with frames", rep, "the price of four more modules"), solar_years=rx(r"pay back in about ([\d.]+ years)", rep, "the payback of four more modules"), far=rx(r"For a house of 8 m this is (\d+) m", rep, "the distance to a house"),
             hedge=rx(r"Between hedges about (\d+) %", rep, "the share between hedges"), village=rx(r"in a village about (\d+) %", rep, "the share in a village"), kw=max(c["dc_W"] for c in D["curve"]["curve"]))
    fit = {k: sum(W["places"][f"{k}|{s}"]["mean_wind"] for s in ST) / sum(W["places"][f"open field|{s}"]["mean_wind"] for s in ST) for ST in [sorted({q.split("|")[1] for q in W["places"]})] for k in ("open field", "farm with hedges", "village")}
    GEO = geometry.build(D); MAP, grid, YEAR = where_data.build(D); SYS, glb = scene_data.build(D); TAIL = tail_travel.travel(S); sf = S["furling_curves"]["expected"]["charging"]; dev, lab = devices(D, V)
    if abs(max(TAIL) - abs(GEO["tail"]["end"])) > 3: fail(f"the tail swings {max(TAIL)} degrees in structure.py, but its stop in the CAD is at {GEO['tail']['end']}")
    CU = [c for c in D["curve"]["curve"] if c["wind"] <= 45]; brake = {float(k.split()[0]): q["mean_rpm"] for k, q in S["brake"]["with_furling_tail_turbulent_wind"].items()}; start = next(c["wind"] for c in CU if c["dc_W"] > 0)
    have = [c for c in CU if c["wind"] in (4., 6., 8., 10.)]; blob, small = GEO.pop("blob"), [m for m in GEO["parts"]]
    now = dict(curve={a: [c[b] for c in CU] for a, b in (("wind", "wind"), ("power", "dc_W"), ("rpm", "rpm"), ("thrust", "thrust_N"), ("amp", "amp"), ("coil", "coil_W"), ("torque", "torque"))} | dict(start=start), furl=dict(wind=[0.] + sf["wind_m_s"], yaw=[sf["yaw_deg"][0]] + sf["yaw_deg"], tail=[0.] + TAIL), brake=dict(wind=[0.] + sorted(brake), rpm=[0.] + [brake[k] for k in sorted(brake)]),
               buffer=A["buffer"], conv=A["converter"], limit=A["converter_limit_W"], own=A["own_use_W"], pac=V["pac"], inv=M1["inverter_factor"], on_w=M1["inverter_on_w"], backup_w=100)
    year = dict(table=YEAR["table"], sun=YEAR["sun"], ground=fit, upkeep=D["upkeep"], price=D["price"], cost=round(B["total_eur"]), limits=MAP["limits"], more=dict(kwh=YEAR["more_solar"], eur=int(V["solar_eur"].replace(",", "")), years=V["solar_years"]))
    data = rnd(dict(now=now, year=year, map=MAP, proof=proof_data(D), sys=SYS | dict(devices=[[d[0], d[1]] for d in dev], labels=lab), dev={d[0]: d[2:] for d in dev}, storm=dict(yaw=sf["yaw_deg"][sf["wind_m_s"].index(25.)], tail=TAIL[sf["wind_m_s"].index(25.)], rpm=sf["rpm"][sf["wind_m_s"].index(25.)])), 6); data["geo"] = GEO

    # ---------------------------------------------------------------- pieces of the page
    PROOF = proofs(D); GATES, TESTLIST, NTESTS = tests(); BOM = parts_table(D); est = B["estimate_eur"]; low, high = W["by_mean_wind"]["3.0"]["wind_adds"], W["by_mean_wind"]["5.0"]["wind_adds"]; mid = W["by_mean_wind"]["4.5"]["wind_adds"]
    film = os.path.exists(path(FILM)); cover = next((q for q in ("film/film-poster.jpg", "film/film-cover.jpg") if os.path.exists(path(q))), None); seconds = rx(r"`wind-film.mp4`, (\d+) seconds", text("film/README.md"), "the length of the film"); POSTER = f' poster="{image(path(cover), 1280)}"' if film and cover else ""
    if not film: warn(f"{FILM} is missing. The page says so in place of the film. Build again when the film is there")
    elif not cover: warn("film/film-cover.jpg is missing, the film has no picture")
    svg = re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>|<!--.*?-->|<metadata>.*?</metadata>", "", text("electronics/schematic.svg"), flags=re.S).strip().replace('<style type="text/css">*{', '<style type="text/css">.paper *{')
    # ids of matplotlib are short and could meet ids of the page
    for i in set(re.findall(r'\bid="([^"]+)"', svg)): svg = re.sub(rf'(\bid="|href="#|url\(#){re.escape(i)}(?=["\)])', rf"\1sch-{i}", svg)
    env = dict(globals(), **locals())

    # ---------------------------------------------------------------- put together
    env["svg"] = "<!--SHEET-->"; page = re.sub(r"\{\{ (.+?) \}\}", lambda m: str(eval(m.group(1), env)), rd("template.html")); page = page.replace("<!--SHEET-->", svg)
    fonts = "".join(f"@font-face{{font-family:'{n}';font-weight:300 800;font-display:block;src:url(data:font/woff2;base64,{b64(open(os.path.join(SRC, 'vendor', fn), 'rb').read())}) format('woff2')}}" for n, fn in (("Sofia Sans", "sofia-sans-latin-wght-normal.woff2"), ("Sofia Sans Semi Condensed", "sofia-sans-semi-condensed-latin-wght-normal.woff2")))
    js = "\n;\n".join(rd(x) for x in ("vendor/three.bundle.js", "charts.js", "plots.js", "calc.js", "viewer.js", "system_view.js", "map_view.js", "app.js")).replace("</script", "<\\/script"); pack = lambda b: b64(gzip.compress(bytes(b), 9, mtime=0))
    fill = {"/*{{CSS}}*/": fonts + rd("styles.css") + rd("wind.css"), "{{DATA}}": json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/"), "{{GEO}}": pack(blob), "{{GLB}}": pack(glb), "{{MAP}}": pack(grid), "/*{{JS}}*/": js}
    left = [q for q in re.findall(r"\{\{[^}]*\}\}", page) if q not in fill and f"/*{q}*/" not in fill]
    if left: fail(f"unfilled places in template.html: {left[:5]}")
    page = re.sub("|".join(re.escape(k) for k in fill), lambda m: fill[m.group(0)], page)
    out = os.environ.get("WG24_OUT", os.path.join(HERE, "Wind-Generator.html")); open(out, "w", encoding="utf-8").write(page); size = os.path.getsize(out) / 1e6
    print(f"Built {out}\n  {size:.2f} MB, {len(GEO['parts'])} parts of the machine, {len(MAP['regions'])} regions, {len(MAP['stations'])} wind roses, {time.time() - T0:.1f} s")
    if size > 15: fail(f"the page has {size:.1f} MB, more than 15 MB")
    for w in C.WARNINGS: print("  NOTE:", w)
    for w in C.differ(D): print("  DOCUMENT AND DATA DIFFER:", w)
    if "--check" in sys.argv: sys.exit(subprocess.call([sys.executable, "-B", os.path.join(HERE, "tests", "browser_test.py"), out]))


if __name__ == "__main__": main()
