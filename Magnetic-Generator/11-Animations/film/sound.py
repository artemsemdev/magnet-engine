"""Sound of the film: voice, music and a few sounds that belong to the picture -> mix.wav (48 kHz, stereo).
sound.py <work folder>   reads audio/, sources and licenses: README.md"""
import os, subprocess, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(sys.argv[1]); SR, END = 48000, 72.; N = int(SR * END)
def rd(n):
    f = next(HERE + f"/audio/{n}{e}" for e in (".flac", ".opus") if os.path.exists(HERE + f"/audio/{n}{e}")); return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
filt = lambda x, f, kind, n=2: sosfilt(butter(n, f, kind, fs=SR, output="sos"), x, axis=0); db = lambda v: 10 ** (v / 20)
def fade(x, a=.01, b=.01):
    x = x.copy(); i, j = int(a * SR), int(b * SR); x[:i] *= np.linspace(0, 1, i)[:, None] ** 1.5; x[len(x) - j:] *= np.linspace(1, 0, j)[:, None] ** 1.5; return x
def stop(x, d=.42):
    """the music slows down like a turntable that is switched off"""
    n = int(d * SR); s = np.cumsum(np.linspace(1, .05, n)); t = np.minimum(len(x) - n + s * (n / s[-1]) * .55, len(x) - 1); y = np.stack([np.interp(t, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1); return np.vstack([x[:len(x) - n], fade(y, 0, .08)])
B = [np.zeros((N, 2)) for _ in range(2)]                                                # music, sounds
def put(k, x, t, g=0.):
    i = int(t * SR); x = x[:N - i]; B[k][i:i + len(x)] += x * db(g)
v = np.zeros((N, 2)); q = filt(rd("voice"), 75, "high"); v[:len(q)] = q[:N]
m = filt(rd("music"), 45, "high"); beat = 60 / 112.5; bar = 4 * beat
low = np.abs(filt(m.mean(1), 160, "low")); e = np.maximum(0, np.diff(low[::480][:9000 // 1], prepend=0)); PH = max(np.arange(0, bar, .01), key=lambda p: sum(e[min(int(round((p + k * bar) * 100)), len(e) - 1)] for k in range(8, 40))); at = lambda t: PH + round((t - PH) / bar) * bar; seg = lambda t, d: m[int(at(t) * SR):int((at(t) + d) * SR)]
print("first bar at %.2f s" % PH)
put(0, stop(fade(seg(18, 4.42))), 0, 1.); put(0, fade(seg(4, 7.9), .3, .5), 9.2, 5.); put(0, stop(fade(seg(47, 22.42)), .5), 19.05); put(0, fade(seg(70, 9.5), .02, .25), 44.95); put(0, fade(filt(seg(37, 7.4), 900, "low"), .1, .5), 54.4, 0.); put(0, fade(seg(79, 10.25), .02, 2.2), 61.75, 1.)
f = rd; w = f("water"); sw = f("swoosh")[int(.75 * SR):]; im = f("impact"); cl = f("switch"); cl = fade(cl[int(3.52 * SR):int(3.9 * SR)])
put(1, fade(w[:int(7.7 * SR)], .5, .5), 19.05, -11); put(1, fade(w[int(9 * SR):int(12.3 * SR)], .3, .3), 31.6, -15); put(1, fade(f("birds")[int(2 * SR):int(4.6 * SR)], .3, .5), 34.85, -8); put(1, fade(f("fridge")[int(2 * SR):int(5.2 * SR)], .4, .4), 41.75, -8)
[put(1, fade(sw[:int(1.05 * SR)]), t - .56, g) for t, g in ((11.3, -17), (26.75, -25), (45.05, -17))]; put(1, fade(im[:int(3 * SR)], .001, 1.), 6.3, -13); put(1, fade(im[:int(1.3 * SR)], .001, .6), 17.70, -7); put(1, fade(im[:int(1.6 * SR)], .001, .8), 56.4, -10); put(1, cl, 41.35, -4); put(1, fade(f("powerdown")[:int(2.2 * SR)], .001, 1.2), 41.47, -14)
r = lambda x: db(-16.5) / np.sqrt((x[np.abs(x).max(1) > .02] ** 2).mean()); v *= r(v)
env = np.abs(v).max(1); k = np.ones(int(.02 * SR)) / int(.02 * SR); env = np.convolve(env, k, "same"); a, b, y, g = np.exp(-1 / (.03 * 100)), np.exp(-1 / (.35 * 100)), 0., []
for z in env[::480]: c = float(z > .012); y = c + (y - c) * (a if c > y else b); g.append(y)
duck = np.interp(np.arange(N), np.arange(len(g)) * 480, g); mus = B[0] * (db(-20.5) / np.sqrt((m ** 2).mean())) * db(-11 * duck)[:, None]; x = v + mus + B[1] * db(-1); x[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))[:, None]
o = wave.open(W + "/raw.wav", "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(x, -1.6, 1.6) / 1.6 * 32767).astype(np.int16).tobytes()); o.close()
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", W + "/raw.wav", "-af", "volume=4dB,alimiter=limit=0.84:attack=3:release=60:level=disabled,loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "48000", W + "/mix.wav"], check=True); u = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
print("level in dB, voice / music / sounds"); [print(f"{n:12s} {u(v, a, b):6.1f} {u(mus, a, b):6.1f} {u(B[1], a, b):6.1f}") for n, a, b in (("hook", 0, 4), ("quiet", 4.5, 6.2), ("myth", 11.6, 15), ("zero", 17.6, 18.6), ("water", 19.1, 22.5), ("current", 29.7, 31), ("cut", 41.5, 42.6), ("year", 45.5, 50), ("honest", 55, 61), ("end", 68.8, 71))]
