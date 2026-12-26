#!/usr/bin/env python3
"""Opens index.html in Chrome, fills it in like a person and compares it with meter.py and with sums done by hand.
    ../../../Magnetic-Generator/.venv/bin/python -B test_page.py      needs playwright and Chrome, about 10 seconds"""
import contextlib, io, os, re, sys

from playwright.sync_api import sync_playwright

import meter as M

HERE = os.path.dirname(os.path.abspath(__file__)); PAGE = "file://" + os.path.join(os.path.dirname(HERE), "index.html"); R = []


def ok(name, good, info=""): R.append(bool(good)); print("ok  " if good else "FAIL", name, "|", str(info).replace("\n", " / ")[:170])


def open_page(b, w, h, locale="en-US", query=""):
    g = b.new_page(viewport=dict(width=w, height=h), locale=locale); g.log, g.net = [], []; g.on("console", lambda m: g.log.append(m.text)); g.on("pageerror", lambda e: g.log.append(str(e)))
    g.on("request", lambda r: g.net.append(r.url) if not r.url.startswith(("file:", "data:", "blob:")) else None); g.goto(PAGE + query); return g


def two(g, t1, e1, t2, e2): g.fill("#t1", t1); g.fill("#e1", e1); g.fill("#t2", t2); g.fill("#e2", e2); return g.inner_text("#out")


with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome"); g = open_page(b, 1200, 900)
    # numbers as people type them
    for text, want in (("24310.6", 24310.6), ("24310,6", 24310.6), ("24.310,6", 24310.6), ("24,310.6", 24310.6), ("24.310", 24310), ("024310", 24310), ("0,33", .33), (".33", .33), ("0.330", .33), ("1234.567", 1234.567), ("24 310", 24310)):
        ok(f"reads {text}", abs(g.evaluate("s => num(s)", text) - want) < 1e-9, want)
    ok("refuses text and signs", g.evaluate("['', 'abc', '-5', '12a', '1e3'].every(s => isNaN(num(s)))"))
    # the three nights of the sample file: page and script must agree
    m = M.Meter(HERE + "/sample-readings.csv"); n = list(m.nights().values()); rows = [l.split(",") for l in open(HERE + "/sample-readings.csv").read().split("\n")[1:7]]
    for i in range(3):
        (t1, e1), (t2, e2) = rows[2 * i], rows[2 * i + 1]; t = two(g, t1.replace(" ", "T"), e1, t2.replace(" ", "T"), e2.replace(".", ",")); w = g.evaluate("night().w")
        ok(f"night {i + 1}: page = script", abs(w - n[i]) < .01 and f"{int(w + .5)} W" in t, f"{w:.2f} and {n[i]:.2f} W")
        k, eur = M.year(n[i], .33); ok(f"night {i + 1}: kWh and EUR = script", f"{k:,.0f} kWh and {eur:,.0f} EUR a year" in t, f"{k:,.0f} kWh, {eur:,.0f} EUR")
    ok("range from the last digit, by hand 0.1 kWh in 8 h = 12.5 W", "Between 238 and 263" in t, re.search("Between.*W", t).group(0)); ok("chart is there", g.is_visible("#hist"))
    g.fill("#year", "4.000"); ok("share of the yearly use, by hand 2,192 of 4,000", "55%" in g.inner_text("#out")); g.fill("#price", "33"); ok("33 means cents", "723 EUR" in g.inner_text("#out")); g.fill("#price", "0.33")
    # mistakes
    ok("morning before evening", "later than the evening" in two(g, "2026-01-06T07:00", "1", "2026-01-05T23:00", "2")); ok("reading too low", "lower than the evening" in two(g, "2026-01-05T23:00", "24310.6", "2026-01-06T07:00", "24309.6")); ok("meter stands still", "did not move" in two(g, "2026-01-05T23:00", "24310.6", "2026-01-06T07:00", "24310.6"))
    # whole kWh: one night is refused, two days away are fine
    g.check("[name=kind][value=whole]", force=True); t = two(g, "2026-01-05T23:00", "24310", "2026-01-06T07:00", "24312"); ok("whole kWh, one night: too rough", "Too rough" in t and not g.is_visible("#hist"), t); ok("the PIN is explained", g.is_visible("#note-whole"))
    t = two(g, "2026-01-05T08:00", "24310", "2026-01-07T08:00", "24318"); ok("whole kWh, 48 hours, by hand 8 kWh = 167 W", "167 W" in t and "Too rough" not in t, t)
    # watts
    g.check("[name=kind][value=watt]", force=True); g.fill("#w", "161"); t = g.inner_text("#out"); ok("watts: 161 W = 1,411 kWh = 466 EUR", "1,411 kWh and 466 EUR" in t, t); ok("the middle house is in the middle", 35 <= g.evaluate("lower(161)") <= 39, g.evaluate("lower(161)"))
    ok("ends of the comparison", g.evaluate("[lower(20), lower(5000)]") == [0, 74]); g.fill("#w", "20"); ok("chart works below the lowest bar", g.is_visible("#hist")); g.fill("#w", "161")
    # the sample list of devices: page and script must agree
    rows, num, _ = M.table(HERE + "/sample-devices.csv")
    for i, d in enumerate(rows):
        if i >= g.locator(".dev").count(): g.click("#add")
        for k, v in (("name", d["device"]), ("w", d["watts"]), ("h", d["hours"])): g.fill(f'.dev[data-i="{i}"] [data-k={k}]', v)
    while g.locator(".dev").count() > len(rows): g.locator(".dev .x").last.click()
    for i, d in enumerate(rows):
        what = "keep" if (d["watts"], d["hours"]) == (d["watts_after"], d["hours_after"]) else "off" if d["watts_after"] == "0" else "new"
        if what != "keep":
            g.select_option(f'.plan[data-i="{i}"] select', what); g.fill(f'.plan[data-i="{i}"] [data-k=cost]', d["cost"])
            if what == "new": g.fill(f'.plan[data-i="{i}"] [data-k=to]', d["watts_after"])
    with contextlib.redirect_stdout(io.StringIO()): out, total = M.devices(HERE + "/sample-devices.csv", .33)
    mine, script = g.evaluate("ranked()"), [q for q in out if q[2] > 0]; ok("same order as the script", [q["name"] for q in mine] == [q[0] for q in script], [q["name"] for q in mine])
    ok("same EUR and years as the script", all(abs(a["eur"] - c[3]) < .01 and abs(a["years"] - c[5]) < .01 for a, c in zip(mine, script)), [(round(a["eur"], 1), round(a["years"], 2)) for a in mine])
    ok("found and still hidden, by hand 94 of 161 W", "Found 94 of 161 W. Still hidden: 67 W" in g.inner_text("#found"), g.inner_text("#found")); ok("sum of the table", f"{total[2]:,.0f}" in g.inner_text("#list tfoot"), g.inner_text("#list tfoot"))
    g.select_option(".plan[data-i='1'] select", "less"); g.fill(".plan[data-i='1'] [data-k=to]", "16"); ok("fewer hours, by hand 10 W x 8 h less = 3.33 W = 9.6 EUR", abs(next(q for q in g.evaluate("ranked()") if q["name"] == "Router")["eur"] - 9.64) < .01); g.select_option("#solar", "2"); ok("solar modules lower the saving", abs(g.evaluate("ranked()")[0]["eur"] - mine[0]["eur"] * .82) < .01); g.select_option("#solar", "0")
    # saved file: the script reads it and finds the same
    with g.expect_download() as dl: g.click("#csv")
    f = dl.value.path()
    with contextlib.redirect_stdout(io.StringIO()): again, _ = M.devices(f, .33)
    ok("the script reads the saved list", abs(sum(q[3] for q in again) - sum(q["eur"] for q in g.evaluate("ranked()"))) < .01, open(f).read())
    # names cannot break the page, numbers stay after a reload, clear works
    g.fill('.dev[data-i="0"] [data-k=name]', '<img src=x onerror=alert(1)>"'); ok("a strange name is only text", g.locator("#plans img, #list img").count() == 0); g.reload(); ok("numbers are kept on the device", g.input_value("#w") == "161" and g.locator(".dev").count() == 5)
    g.on("dialog", lambda d: d.accept()); g.click("#clear"); ok("clear", g.input_value("#w") == "" and "Type both readings" in g.inner_text("#out")); ok("no error and no request to the internet", not g.log and not g.net, g.log + g.net); g.close()
    # German
    g = open_page(b, 1200, 900, "de-DE"); ok("a German browser gets German", g.get_attribute("html", "lang") == "de" and g.input_value("#price") == "0,33" and g.input_value(".dev [data-k=name]") == "Router und WLAN", g.inner_text("h1"))
    ok("every text exists in both languages", g.evaluate("(() => { const k = o => JSON.stringify(Object.keys(o).sort()); return k(EN) === k(DE) && k(TEXT.en) === k(TEXT.de) && k(TEXT.en.what) === k(TEXT.de.what) && ['start', 'solar', 'head', 'ph'].every(x => TEXT.en[x].length === TEXT.de[x].length); })()"), g.evaluate("Object.keys(DE).length + Object.keys(TEXT.de).length"))
    ok("no text is the same in both", g.evaluate("Object.keys(DE).filter(k => DE[k] === EN[k]).concat(Object.keys(TEXT.de).filter(k => typeof TEXT.de[k] === 'string' && TEXT.de[k] === TEXT.en[k]))") == [])
    t = two(g, "2026-01-05T23:00", "24.310,6", "2026-01-06T07:00", "24.311,9"); g.fill("#year", "3.500"); t = g.inner_text("#out"); ok("German numbers, by hand 1.3 kWh in 8 h = 162.5 W", "163 W" in t and "1.424 kWh und 470 Euro im Jahr" in t and "Zwischen 150 und 175" in t and "0,1 kWh" in t and "41\u00a0%" in t, t)
    for i, v in ((0, "9"), (1, "18"), (4, "65")): g.fill(f'.dev[data-i="{i}"] [data-k=w]', v)
    g.select_option('.plan[data-i="4"] select', "new"); g.fill('.plan[data-i="4"] [data-k=to]', "12"); g.fill('.plan[data-i="4"] [data-k=cost]', "350"); t = g.inner_text("main") + g.inner_text("footer")
    left = re.findall(r"\b(the|and|your|with|hours|watts|year|costs?|of|take|house|meter|reading|switch)\b", t, re.I); ok("no English words are left", not left, left[:5]); ok("payback in German", "3,9 Jahren" in g.inner_text("#list"), g.inner_text("#list"))
    before = g.evaluate("[night().w, ranked()[0].eur]"); g.click("[data-lang=en]"); t = g.inner_text("main"); ok("English at a click, numbers stay", g.evaluate("[night().w, ranked()[0].eur]") == before and g.input_value("#price") == "0.33" and "1,424 kWh and 470 EUR a year" in t and "Heating pump" in g.inner_text("#list"), g.inner_text("#out"))
    left = re.findall(r"\b(und|der|die|das|Sie|Watt|Stunden|Jahr)\b", t); ok("no German words are left", not left, left[:5]); ok("pictures change with the language", g.evaluate("[...document.querySelectorAll('[data-img]')].every(e => e.src.endsWith('-en.svg') && e.naturalWidth)"))
    g.reload(); ok("the choice is remembered", g.get_attribute("html", "lang") == "en"); ok("no error in German", not g.log and not g.net, g.log + g.net); g.close()
    g = open_page(b, 800, 600, "en-US", "?lang=de"); ok("a link with ?lang=de opens German", g.get_attribute("html", "lang") == "de"); g.close(); g = open_page(b, 800, 600, "fr-FR"); ok("other languages get English", g.get_attribute("html", "lang") == "en"); g.close()
    for w, h, la in [(w, h, la) for w, h in ((320, 640), (390, 844), (768, 1024), (1440, 900)) for la in ("en-US", "de-DE")]:
        g = open_page(b, w, h, la); g.fill("#e1", "24310.6"); g.fill("#e2", "24311.9"); g.fill('.dev[data-i="1"] [data-k=w]', "18"); g.select_option(".plan select", "new"); g.fill(".plan [data-k=to]", "1"); g.fill(".plan [data-k=cost]", "1200")
        wide = g.evaluate("[...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.right > innerWidth + 1 && !e.closest('.scroll, svg'); }).map(e => e.tagName + '.' + e.className).slice(0, 4)")
        ok(f"{w} px, {la[:2]}: nothing is wider than the window", not wide and g.evaluate("document.documentElement.scrollWidth <= innerWidth"), wide); ok(f"{w} px, {la[:2]}: every field has a label", g.evaluate("[...document.querySelectorAll('input, select, button')].every(e => e.labels && e.labels.length || e.textContent.trim() || e.getAttribute('aria-label'))"))
        small = g.evaluate("[...document.querySelectorAll('button, select, input:not([type=radio])')].filter(e => e.offsetParent && e.offsetHeight < 44).length"); ok(f"{w} px, {la[:2]}: everything is large enough for a finger", small == 0, small); g.close()
    b.close()
print(f"\n{sum(R)} of {len(R)} checks passed"); sys.exit(sum(R) != len(R))
