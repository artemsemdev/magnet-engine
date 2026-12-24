"""One number followed by hand from the wind to the battery, at 6 m/s. Every line can be checked with a pocket calculator. Prints the table used in ../EVIDENCE.md and compares it with the program.   [CALC]"""
import json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, H); import wind_power as W
v = 6.; D, r = W.D, 1.2; s = W.Machine().steady(v); u = s["seen"]; w = s["rpm"] * 2 * math.pi / 60; A = math.pi * r * r; cp = s["torque"] * w / (.5 * 1.225 * A * u ** 3)
wind = .5 * 1.225 * A * v ** 3; seen = .5 * 1.225 * A * u ** 3; e = 1.654 * D["ke_phase_peak_Vs_per_rad"] * w; R = 2 * D["phase_resistance_20C_ohm"] * (1 + .00393 * 50); I = (e - 26.5 - 1.9) / (R + W.R_CABLE); L = [
    ("Area swept by the rotor", "pi x 1.2 x 1.2", f"{A:.2f} m2"), ("Power in the wind through this area", "0.5 x 1.225 x area x 6 x 6 x 6", f"{wind:.0f} W"), ("The tail already turns the rotor a little, it sees", "from the storm simulation", f"{u:.2f} m/s, {seen:.0f} W"),
    ("Tip speed ratio", f"{w:.1f} rad/s x 1.2 m / {u:.2f} m/s", f"{w * r / u:.2f}"), ("Share the rotor takes out", "blade model x 0.85 for a real rotor", f"{cp:.3f} (limit 0.593)"), ("Power on the shaft", f"{cp:.3f} x {seen:.0f} W", f"{cp * seen:.0f} W"), ("Torque", f"{cp * seen:.0f} W / {w:.1f} rad/s", f"{cp * seen / w:.1f} N m"),
    ("Voltage the generator makes, after the rectifier", f"1.654 x {D['ke_phase_peak_Vs_per_rad']} x {w:.1f}", f"{e:.1f} V"), ("Current into the battery", f"({e:.1f} - 26.5 - 1.9) V / ({R:.3f} + {W.R_CABLE:.3f}) ohm", f"{I:.1f} A"), ("Power into the battery", f"26.5 V x {I:.1f} A", f"{26.5 * I:.0f} W"), ("Heat in the coils", f"{R:.3f} ohm x {I:.1f} x {I:.1f}", f"{R * I * I:.0f} W")]
if __name__ == "__main__":
    [print("| " + " | ".join(x) + " |") for x in L]; print("program:", {k: round(s[k], 1) for k in ("rpm", "torque", "amp", "dc_W", "coil_W")}); assert abs(26.5 * I - s["dc_W"]) < 2
