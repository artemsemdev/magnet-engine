"""Do the rules of the controller keep the wind generator safe? Rotor, generator, buffer battery, converter, dump load, brake and faults in gusty wind, step 10 ms.   [SIM]
Rules (LOGO! 12/24RCE; I7 = buffer voltage, I8 = coil sensor, I3 = button, I4 = speed pulses; Q1 converter, Q2 dump load, Q3 holds the brake OPEN, Q4 lamp, blinks when all is well, so that a controller that hangs is noticed):
 1  converter on above 27.0 V for 1 min, off below 25.8 V for 10 s
 2  dump load on above 28.2 V at once, off after 30 s below 27.0 V. Measured in the box: the cable to the battery adds up to 1 V
 3  brake above 29.0 V for 1 s, above 340 rpm for 2 s, above 85 C at the coil or with a broken sensor, below 22 V for 5 s (broken input)
 4  after a brake: try again after 30 min; the 4th brake within 24 h stays until somebody presses the button, the lamp goes dark
 5  the brake relay closes the three phases when its coil has no power: no supply, broken wire, controller off. When the power comes back, the brake stays closed until somebody presses the button
Independent of the controller: the trip board of version 1, set to 31 V, connects a 1 ohm resistor within microseconds; a relay then takes the power from the brake coil and holds itself until somebody presses the button. Without power it lets go, then rule 5 keeps the brake closed. The simulation takes 32 V as the highest voltage of a trip: this is the setting plus the tolerance, not a result. A diode keeps the battery away from the trip board. The tail turns the rotor out of the wind above about 8.5 m/s.
Writes controller_sim.json."""
import json, os, sys
import numpy as np
from numba import njit
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, H + "/../calculations"); import wind_power as WP
M = WP.Machine(); XT = M.tx; CQ = np.vstack([M.cq[0], M.cq]); VT = np.r_[0., M.tv]; VF = np.arange(0, 60.1, .5); FF = np.asarray(WP.furl(VF), float); J, LPH = 1.0, .0009       # kg m2 of rotor and discs, H per phase: ESTIMATE until structure.json gives them
_s = H + "/../calculations/structure.json"
if os.path.exists(_s): _q = json.load(open(_s)); J = _q.get("rotor_inertia_kgm2", J); LPH = _q.get("phase_inductance_H", LPH)
SOC = np.array([0, .05, .1, .2, .5, .8, .9, .97, 1., 1.02]); OCV = np.array([22., 24.6, 25.6, 26., 26.4, 26.6, 26.7, 27.0, 27.6, 29.6])                                      # LiFePO4, 8 cells, usual values
NAMES = ["none", "Anker takes nothing", "battery management disconnects", "controller hangs", "supply of the controller fails", "dump load has no contact", "cable between generator and box breaks", "coil sensor breaks", "voltage input reads 0", "speed input dead and battery off", "Anker takes nothing and dump load has no contact", "controller hangs with everything off", "battery management disconnects while the converter is off"]
@njit(cache=False)
def run(T, mean, ti, soc, fault, tf, ke, R20, real, rr, XT, CQ, VT, VF, FF, SOC, OCV, J, L, seed, storm):
    np.random.seed(seed); dt = .01; n = int(T / dt); w = 0.; seen = mean * .5; x = 0.; tc = 15.; q1 = q2 = False; q3 = True; lamp = True; t1 = t0 = t3 = t4 = t2 = t5 = 0.; RC = .089; dead = False; gate0 = True; locked = False; tries = 0; back = -1.; vmax = wmax = tmax = imax = 0.; ah = edump = econv = ebat = 0.; braked = 0.; hw = False; scr = False; ts = 0.; bms = True; tb = 0.; vb = 26.4; vbox = 26.4; area = .5 * 1.225 * np.pi * rr ** 3; first = -1.; conv_on = 0.; swon = 0; swd = 0; vin = 26.4
    for k in range(n):
        t = k * dt; f = fault if t >= tf else 0; m = mean + (storm - mean) * min(max((t - tf) / 60., 0.), 1.) if storm > 0 else mean; x += -x * dt / 6. + ti * m * np.sqrt(2 * dt / 6.) * np.random.randn(); u = max(m + x, 0.); target = np.interp(u, VF, FF); seen += (target - seen) * dt / (1.5 if target < seen else 3.); seen = min(seen, u)
        cut = f == 6; tsr = w * rr / max(seen, .2); cq = np.interp(tsr, XT, CQ[min(max(np.searchsorted(VT, seen) - 1, 0), len(VT) - 1)]) if tsr <= XT[-1] else -.02; ta = real * area * seen * seen * cq
        hw = hw or (scr and t - ts > .03); dead = dead or (not gate0 and vbox < 9.); power = f != 4 and not dead; brake = (not q3) or (not power) or hw; brake = brake and not cut
        E = 1.654 * ke * w; R = R20 * (1 + .00393 * (tc - 20)); tb = tb + dt if vb > 29.2 else 0.; bms = bms and tb < 2.; gate = f != 2 and f != 9 and f != 12 and bms; gate0 = gate; i = 0.; tl = .25 + .04 * (w / 31.) ** 2
        ocv = np.interp(soc, SOC, OCV); ic = 280. / .88 / max(vb, 20.) if (q1 and power and f != 1 and f != 10 and f != 12) else 0.; idu = vbox / 2.5 if (q2 and power and f != 5 and f != 10) else 0.
        if brake: we = 8 * w; ip = ke * w / np.sqrt(R * R + (we * L) ** 2); tg = 1.5 * ip * ip * R / max(w, .05); tl += tg; heat = 1.5 * ip * ip * R; vin = vb if gate else 0.; scr = False; imax = max(imax, ip / 1.414)
        elif cut: heat = 0.; vin = vb
        else:
            if scr: i = max((E - 1.4) / (2 * R + .21 + 1.), 0.); vin = i; scr = i > .05                       # the thyristor conducts, 1 ohm loads the generator; capacitors and battery are behind the diode
            elif gate: i = max((E - (vb - RC * (idu + .2)) - 1.9) / (2 * R + .21 + RC), 0.); vin = vb + RC * (i - idu - .2) + .5 * (i > 0)
            else:
                vin = max(E - 1.4 - (idu + ic) * (2 * R + .21), 0.); i = idu + ic if E > 1.4 else 0.
                if vin > 31.: vmax = max(vmax, 32.); scr = True; ts = t; vin = 31.
            heat = 2 * R * i * i; tl += 1.654 * ke * i
        w = max(w + (ta - np.sign(w + 1e-9) * tl) / J * dt, 0.); tc += (heat - (tc - 15.) * (2.2 + .35 * u)) * dt / 1800.
        if gate and scr: net = -ic - idu - .2; soc = min(max(soc + net * dt / 3600. / 50., 0.), 1.02); vb = ocv + .03 * net; vbox = vb - RC * (idu + .2)
        elif gate: net = i - ic - idu - .2; soc = min(max(soc + net * dt / 3600. / 50., 0.), 1.02); vb = ocv + .03 * net; vbox = vb + RC * (i - idu - .2); ah += abs(net) * dt / 7200.
        else: vb = min(vin, 31.); vbox = vb
        edump += idu * vbox * dt; econv += ic * vb * dt; ebat += i * vb * dt; conv_on += q1 * dt; vmax = max(vmax, vin); wmax = max(wmax, w); tmax = max(tmax, tc); braked += brake * dt
        if k % 10 == 0 and power and f != 3 and f != 11:
            vm = 0. if f == 8 else vbox; hot = tc > 85. or f == 7; rpm = 0. if f == 9 else w * 9.549
            t1 = t1 + .1 if vm > 27. else 0.; t0 = t0 + .1 if vm < 25.8 else 0.; t3 = t3 + .1 if vm > 29. else 0.; t4 = t4 + .1 if rpm > 340 else 0.
            if t1 > 60 and not q1: q1 = True; swon += 1
            if t0 > 10: q1 = False
            t2 = t2 + .1 if vm < 27.0 else 0.; t5 = t5 + .1 if vm < 22. else 0.; swd += (vm > 28.2 and not q2)
            if vm > 28.2: q2 = True
            elif t2 > 30.: q2 = False
            if q3 and (t3 > 1. or t4 > 2. or t5 > 5. or hot): q3 = False; tries += 1; back = t + 1800.; locked = tries >= 4; first = t if first < 0 else first
            if not q3 and not locked and t > back and not hot: q3 = True
            lamp = not locked and not hot and not (not q3 and tries > 2) and vm > 20. and not hw
        if hw and first < 0: first = t
    return np.array([vmax, wmax * 9.549, tmax, imax, braked / T, econv / 3.6e6, edump / 3.6e6, ebat / 3.6e6, soc, ah / 50., (1. if lamp and power else 0.), float(tries), w * 9.549, conv_on / T, swon, first, swd])
def go(T=7200., mean=6., ti=.18, soc=.6, fault=0, tf=1800., seed=1, storm=0.): return run(T, mean, ti, soc, fault, tf, M.ke, WP.D["phase_resistance_20C_ohm"], M.real, M.r.R, XT, CQ, VT, VF, FF, SOC, OCV, J, LPH, seed, storm)
CASES = [("steady wind 5 m/s, one day", dict(T=86400., mean=5.)), ("fresh wind 8 m/s, one day", dict(T=86400., mean=8.)), ("gusty 7 m/s, 30 % turbulence", dict(T=43200., mean=7., ti=.30)), ("storm, 6 to 22 m/s", dict(T=14400., mean=6., storm=22.)), ("battery full, Anker takes nothing, 8 m/s", dict(T=43200., mean=8., soc=.97, fault=1)), ("the same in a storm of 22 m/s", dict(T=14400., mean=8., soc=.97, fault=1, storm=22.))]
CASES += [(f"{NAMES[f]}, {v} m/s", dict(mean=float(v), fault=f, soc=s, storm=st)) for f, v, s, st in ((2, 8, .6, 0.), (2, 12, .6, 0.), (12, 8, .6, 0.), (12, 12, .6, 0.), (3, 8, .96, 0.), (4, 8, .6, 0.), (4, 10, .6, 22.), (5, 8, .985, 0.), (6, 8, .6, 0.), (6, 10, .6, 22.), (7, 8, .6, 0.), (8, 8, .97, 0.), (9, 10, .6, 0.), (10, 8, .985, 0.), (10, 9, .985, 22.))] + [("controller hangs with everything off, 8 m/s", dict(T=14400., mean=8., soc=.95, fault=11, tf=5.))]
if __name__ == "__main__":
    R = {}; bad = 0; print(f"{'case':54s} max V  max rpm  coil C  brake A  braked %  tries lamp  full cycles  dump kWh  starts")
    for n, k in CASES:
        r = go(**k); ok = r[0] <= 33. and r[2] < 110. and (r[1] < 520 or "cable" in n); bad += not ok; R[n] = dict(highest_voltage=round(r[0], 1), highest_rpm=round(r[1]), coil_C=round(r[2]), brake_current_A=round(r[3], 1), braked_share=round(r[4], 3), to_converter_kWh=round(r[5], 2), dumped_kWh=round(r[6], 2), battery_cycles=round(r[9], 2), lamp_on=bool(r[10]), brakes=int(r[11]), converter_starts=int(r[14]), dump_starts=int(r[16]), passed=bool(ok))
        print(f"{n:54s}{r[0]:6.1f}{r[1]:8.0f}{r[2]:8.0f}{r[3]:9.1f}{100 * r[4]:9.1f}{int(r[11]):7d} {'on  ' if r[10] else 'dark'}{r[9]:10.2f}{r[6]:11.2f}{int(r[16]):6d}  {'' if ok else 'CHECK'}")
    print(len(CASES), "cases,", bad, "need attention"); json.dump(dict(evidence="[SIM]", inertia_kgm2=J, phase_inductance_H=LPH, cases=R), open(H + "/controller_sim.json", "w"), indent=1)
