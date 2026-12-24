"""Sound of the film: voice, music and a few sounds that belong to the picture -> mix.wav (48 kHz, stereo).
sound.py <work folder>   reads audio/, sources and licenses: README.md. The wind is calculated here from noise."""
import os, subprocess, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(sys.argv[1]); SR, END = 48000, 68.; N = int(SR * END)
def rd(n):
    f = next(HERE + f"/audio/{n}{e}" for e in (".flac", ".opus") if os.path.exists(HERE + f"/audio/{n}{e}")); return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
filt = lambda x, f, kind, n=2: sosfilt(butter(n, f, kind, fs=SR, output="sos"), x, axis=0); db = lambda v: 10 ** (v / 20)
def fade(x, a=.01, b=.01):
    x = x.copy(); i, j = int(a * SR), int(b * SR); x[:i] *= np.linspace(0, 1, i)[:, None] ** 1.5; x[len(x) - j:] *= np.linspace(1, 0, j)[:, None] ** 1.5; return x
def stop(x, d=.42):
    """the music slows down like a turntable that is switched off"""
    n = int(d * SR); s = np.cumsum(np.linspace(1, .05, n)); t = np.minimum(len(x) - n + s * (n / s[-1]) * .55, len(x) - 1); y = np.stack([np.interp(t, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1); return np.vstack([x[:len(x) - n], fade(y, 0, .08)])
def wind(d, seed, points):
    """wind: noise in three bands; points = (second, strength 0..1), stronger wind is louder and brighter"""
    r = np.random.default_rng(seed); n = int(d * SR); t = np.arange(n) / SR; k = np.interp(t, *zip(*points)) * (1 + .22 * np.sin(2 * np.pi * .43 * t + seed) + .13 * np.sin(2 * np.pi * 1.13 * t)); z = r.standard_normal((n, 2)); z = .7 * z + .3 * z[:, ::-1]
    return (1.7 * filt(z, (60, 260), "band") * k[:, None] + 1.1 * filt(z, (320, 620), "band") * k[:, None] ** 2 + .75 * filt(z, (900, 1500), "band") * k[:, None] ** 3.2) * .5
B = [np.zeros((N, 2)) for _ in range(2)]                                                # music, sounds
def put(k, x, t, g=0.):
    i = int(t * SR); x = x[:N - i]; B[k][i:i + len(x)] += x * db(g)
v = np.zeros((N, 2)); q = filt(rd("voice"), 75, "high"); v[:len(q)] = q[:N]
m = filt(rd("music"), 45, "high"); beat = 60 / 116; bar = 4 * beat
low = np.abs(filt(m.mean(1), 160, "low")); e = np.maximum(0, np.diff(low[::480][:8400], prepend=0)); PH = max(np.arange(0, bar, .01), key=lambda p: sum(e[min(int(round((p + k * bar) * 100)), len(e) - 1)] for k in range(8, 38))); at = lambda t: PH + round((t - PH) / bar) * bar; seg = lambda t, d: m[int(at(t) * SR):int((at(t) + d) * SR)]
print("first bar at %.2f s" % PH)
put(0, stop(fade(seg(25, 4.75))), 0, 0.); put(0, stop(fade(seg(4, 6.15), .05)), 6.95, 4.); put(0, stop(fade(seg(33, 14.85))), 15.38)                              # hook, contest, rotor to house
put(0, fade(filt(seg(50, 6.4), 420, "low"), .4, .6), 30.6, 1.); put(0, stop(fade(seg(41, 8.35), .02)), 39.85); put(0, fade(filt(seg(8, 5.0), 1500, "low"), .1, .3), 51.1, 5.); put(0, fade(seg(57, 10.3), .02, 1.9), 57.6, 1.)            # storm, map, winter, proof to end
sw = rd("swoosh")[int(.75 * SR):]; im = rd("impact"); cl = rd("switch"); cl = fade(cl[int(3.52 * SR):int(3.9 * SR)])
put(1, fade(wind(4.6, 1, [(0, .35), (2.2, .5), (4.6, .2)]), .4, .3), 0, -13); put(1, fade(wind(10.6, 2, [(0, .25), (1.2, .95), (2.6, 1.05), (4.6, .85), (6.6, .8), (7.6, .55), (9.4, .3), (10.6, .1)]), .3, .8), 29.6, -5); put(1, fade(wind(5.0, 5, [(0, .3), (2.5, .5), (5, .25)]), .5, .6), 51.2, -13); put(1, fade(wind(3.6, 7, [(0, .2), (1.6, .45), (3.6, .1)]), .5, .8), 62.2, -14)
[put(1, fade(sw[:int(1.05 * SR)]), t - .56, g) for t, g in ((7.3, -17), (17.5, -19), (22.1, -20), (32.6, -13), (45.4, -19), (57.2, -20))]; [put(1, fade(im[:int(d * SR)], .001, d * .4), t, g) for t, d, g in ((4.8, 2.4, -7), (15.4, 1.6, -13), (30.25, 3., -9), (48.75, 1.6, -11), (56.15, 1.8, -7), (62.2, 1.6, -14))]
put(1, cl, 36.42, -3); put(1, fade(rd("powerdown")[:int(2.2 * SR)], .001, 1.2), 36.55, -11)
r = lambda x: db(-16.5) / np.sqrt((x[np.abs(x).max(1) > .02] ** 2).mean()); v *= r(v)
env = np.abs(v).max(1); k = np.ones(int(.02 * SR)) / int(.02 * SR); env = np.convolve(env, k, "same"); a, b, y, g = np.exp(-1 / (.03 * 100)), np.exp(-1 / (.35 * 100)), 0., []
for z in env[::480]: c = float(z > .012); y = c + (y - c) * (a if c > y else b); g.append(y)
duck = np.interp(np.arange(N), np.arange(len(g)) * 480, g); mus = B[0] * (db(-20.5) / np.sqrt((m ** 2).mean())) * db(-10.5 * duck)[:, None]; snd = B[1] * db(-1 - 4 * duck)[:, None]; x = v + mus + snd; x[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))[:, None]
o = wave.open(W + "/raw.wav", "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(x, -1.6, 1.6) / 1.6 * 32767).astype(np.int16).tobytes()); o.close()
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", W + "/raw.wav", "-af", "volume=4dB,alimiter=limit=0.84:attack=3:release=60:level=disabled,loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "48000", W + "/mix.wav"], check=True); u = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
print("level in dB, voice / music / sounds"); [print(f"{n:12s} {u(v, a, b):6.1f} {u(mus, a, b):6.1f} {u(snd, a, b):6.1f}") for n, a, b in (("hook", 0, 4), ("physics", 4.8, 6.6), ("contest", 7, 12.6), ("blades", 15.4, 17), ("print", 17.1, 21.3), ("house", 25.5, 29.4), ("storm", 30.2, 31.9), ("tail", 32, 34.3), ("brake", 36.4, 39), ("map", 41.9, 45), ("garden", 48.2, 50.9), ("winter", 51.1, 55.6), ("proof", 57.5, 60.7), ("end", 64.3, 67))]
