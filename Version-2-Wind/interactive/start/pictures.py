"""Takes the two pictures of the start page out of the 3D pages of version 1 and version 2: water.jpg and wind.jpg.
    ../../../Magnetic-Generator/.venv/bin/python pictures.py      (needs Chrome, about 10 seconds)"""
import io, os
from PIL import Image
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..")); SIZE = (1080, 720)
CLEAN = "html{scroll-behavior:auto!important}.stage-bar,.stage-note,.tags{display:none!important}.side{visibility:hidden}.stage{width:900px!important;height:600px!important;border-radius:0!important}"
CAMERA = "s => { for (const [k, v] of [['theta', .12], ['t', 1], ['wt', 1.2]]) Object.defineProperty(s, k, { get: () => v, set() {} }); s.anim = null; s.cam.position.set(-5.8, 10.2, -2); s.ctl.target.set(-3.1, 7.85, -9); s.ctl.update(); s.dirty = true; }"      # everything stands still, so the picture is the same every time
PICTURES = dict(water=("Magnetic-Generator/12-Interactive-HTML/Magnetic-Generator.html", "MG40.SV.view('generator', true)"), wind=("Version-2-Wind/interactive/Wind-Generator.html", f"({CAMERA})(WG24.SV)"))

if __name__ == "__main__":
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", args=["--use-angle=metal", "--enable-gpu"]); c = b.new_context(viewport=dict(width=1700, height=1000), device_scale_factor=2)
        for name, (page, look) in PICTURES.items():
            g = c.new_page(); g.goto("file://" + os.path.join(ROOT, page)); g.wait_for_selector("html[data-ready]", state="attached", timeout=30000); g.add_style_tag(content=CLEAN)
            g.evaluate("document.getElementById('sys-stage').scrollIntoView()"); g.wait_for_timeout(900); g.evaluate(look); g.wait_for_timeout(900)
            im = Image.open(io.BytesIO(g.locator("#sys-stage").screenshot())).convert("RGB").resize(SIZE, Image.LANCZOS); out = os.path.join(HERE, name + ".jpg"); im.save(out, quality=84, optimize=True, progressive=True); print(name, im.size, os.path.getsize(out) // 1024, "KB"); g.close()
        b.close()
