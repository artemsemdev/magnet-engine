"""What does a steady water generator add to a house that already has 4 solar modules and the Anker? 20 years, 14 station records, frost and low water as in version 1.   [SIM]  About 5 s."""
import os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H + "/../../Version-2-Wind/calculations", H + "/../../Magnetic-Generator/05-Simulations"]
import wind_house as W; A = W.A; os.chdir(H); ON = A.on_times(); F = lambda q: q[0].sum() - q[1]; BASE = [F(W.case(4, np.zeros(A.N), s)) for s in A.S]
def gain(watt): return float(np.mean([F(W.case(4, np.maximum(watt * A.TRACK - A.AUX, 0) * ON[:, k], s)) - BASE[k] for k, s in enumerate(A.S)]))
if __name__ == "__main__":
    print("check against version 1, 40, 70, 100 W: 197, 355, 506 kWh"); print({w: round(gain(w)) for w in (40, 70, 100, 72, 91, 122, 196, 368)})
