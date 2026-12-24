"""Film of the wind version: draws film.html frame by frame in Chrome and adds the sound.
../../Magnetic-Generator/.venv/bin/python -B build_film.py <work folder> [still <t> <t> ...]
Work folder: r/<shot>/f_0001.jpg (from ../scene/shots.py, r/water from version 1), mix.wav (from sound.py). All steps: README.md"""
import base64, functools, glob, http.server, json, os, re, subprocess, sys, threading, time
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + "/../.."); FPS, END = 30, 68.; WORK = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else ""
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
def captions(words, most=42):
    """one caption per sentence; long sentences are cut into parts of similar length, best at a comma"""
    S, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[.?!]$", w[2]): S.append(cur); cur = []
    def cut(s):
        n = len(" ".join(x[2] for x in s))
        if n <= most: return [s]
        k = min(range(1, len(s)), key=lambda i: abs(len(" ".join(x[2] for x in s[:i])) - (n / 2 if n < 2 * most else n / 3)) - (9 if s[i - 1][2].endswith(",") else 0) + (6 if s[i - 1][2].lower() in ("a", "the", "of", "or", "and", "every", "for", "magnet") else 0)); return cut(s[:k]) + cut(s[k:])
    G = [q for s in S for q in cut(s)]; return [[round(g[0][0], 2), round(min(g[-1][1] + .45, G[i + 1][0][0] if i + 1 < len(G) else 1e9), 2), " ".join(x[2] for x in g)] for i, g in enumerate(G)]
def data():
    fr = {os.path.basename(d): sorted(int(f[-8:-4]) for f in glob.glob(d + "/f_*.jpg")) for d in glob.glob(WORK + "/r/*")}; F = json.load(open(HERE + "/../calculations/rotor_family.json"))["designs"]; S = json.load(open(HERE + "/../where/summary.json")); C = S["cells"]; O = S["outline"]
    fam = [dict(blades=d["blades"], tsr=d["tip_speed_ratio"], kwh=d["kWh_per_year"], storm=d["parked_force_N_at_45ms"], ours=d["blades"] == 3 and d["tip_speed_ratio"] == 4.5) for d in F]; m = dict(box=O["box"], states=[s["km"] for s in O["states"]], left=C["left_km"], top=C["top_km"], size=C["size_km"], cells=[c[:3] for c in C["rows"]], best=[dict(name=b["name"], kwh=b["house_gain_kwh"], x=b["center_km"][0], y=b["center_km"][1]) for b in S["best"][:5]])
    v = "/Magnetic-Generator/12-Interactive-HTML/src/vendor/"; return dict(frames=fr, base="/" + os.path.relpath(WORK, ROOT) + "/r/", family=fam, map=m, images="/Version-2-Wind/images/", captions=captions(json.load(open(HERE + "/words.json"))), semi=v + "sofia-sans-semi-condensed-latin-wght-normal.woff2", sans=v + "sofia-sans-latin-wght-normal.woff2")
def part(job):
    """frames of one part of the film; k: number of the part, T: times"""
    from playwright.sync_api import sync_playwright
    k, T, still = job; s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT)); threading.Thread(target=s.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome"); g = b.new_page(viewport=dict(width=1920, height=1080)); err = []; g.on("pageerror", lambda e: err.append(str(e))); g.goto(f"http://127.0.0.1:{s.server_port}/{os.path.relpath(HERE, ROOT)}/film.html"); g.evaluate("d => start(d)", data()); out = f"{WORK}/part_{k:02d}.mp4"
        ff = None if still else subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for t in T:
            j = base64.b64decode(g.evaluate("async t => { await seek(t); return C.toDataURL('image/jpeg', .96).slice(23); }", t))
            if still: open(f"{WORK}/still_{t if isinstance(t, str) else format(t, '05.2f')}.jpg", "wb").write(j)
            else: ff.stdin.write(j)
        if ff: ff.stdin.close(); ff.wait()
        b.close()
    if err: print("page errors", err[:3])
    return out
if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[2:3] == ["still"]: part((0, [x if x in ("play", "plain") else float(x) for x in sys.argv[3:]], True)); sys.exit()
    from PIL import Image
    part((0, ["play", "plain"], True)); [Image.open(f"{WORK}/still_{k}.jpg").resize((w, w * 9 // 16), Image.LANCZOS).save(f"{HERE}/{f}", quality=86, optimize=True) for k, w, f in (("play", 1600, "film-cover.jpg"), ("plain", 1280, "film-poster.jpg"))]
    N, n = round(END * FPS), 6; J = [(k, [i / FPS for i in range(N * k // n, N * (k + 1) // n)], False) for k in range(n)]
    with ProcessPoolExecutor(n) as X: P = list(X.map(part, J))
    open(WORK + "/parts.txt", "w").write("".join(f"file '{p}'\n" for p in P)); O = os.path.abspath(HERE + "/wind-film.mp4")
    src = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", WORK + "/parts.txt"]; enc = ["-c:v", "libx264", "-preset", "slow", "-b:v", "885k", "-maxrate", "3000k", "-bufsize", "6000k", "-pix_fmt", "yuv420p", "-passlogfile", WORK + "/pass"]      # below 10 MB, the limit of GitHub for a video in a README
    subprocess.run([*src, *enc, "-pass", "1", "-an", "-f", "null", os.devnull], check=True); subprocess.run([*src, "-i", WORK + "/mix.wav", *enc, "-pass", "2", "-c:a", "aac", "-b:a", "112k", "-movflags", "+faststart", "-map_metadata", "-1", "-t", str(END), O], check=True)
    print(O, "%.1f MB" % (os.path.getsize(O) / 1e6), "%.0f s" % (time.time() - t0))
