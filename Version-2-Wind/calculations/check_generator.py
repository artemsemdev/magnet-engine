"""Is the generator model right? The voltage constant calculated in a second, independent way: the flux of the 32 magnets through every single turn of a coil, turn by turn, with the exact field of the magnets and mirror images for the steel discs. No Fourier series, no averaging as in afpm_core.py.   [CALC]
Also the field in the middle of the gap and the attraction of the discs from the Maxwell stress. Writes check_generator.json, about 40 s."""
import json, os, sys
import numpy as np, magpylib as mp
H = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(H + "/../design_params.json")); G, D = P["generator"], P["derived"]; Br = 1.26; g, t, rm = G["magnet_face_to_face"], 10., G["magnet_center_radius"]
def field(pts, images=3):
    """Bz in tesla at points in mm; z = 0 in the middle between the magnet faces; steel at +-(g/2 + t) as mirrors: a stack of doubled magnets"""
    B = np.zeros(len(pts)); pitch = g + 2 * t
    for k in range(-images, images + 1):
        zc = pitch / 2 + k * pitch
        for i in range(16):
            a = i * 2 * np.pi / 16; s = 1 if i % 2 == 0 else -1; m = mp.magnet.Cuboid(polarization=(0, 0, s * Br), dimension=(.046, .030, 2 * t / 1e3), position=(rm / 1e3 * np.cos(a), rm / 1e3 * np.sin(a), zc / 1e3)); m.rotate_from_angax(np.degrees(a), "z", anchor=None); B += np.atleast_2d(m.getB(pts / 1e3))[:, 2]
    return B
if __name__ == "__main__":
    n = 90; r = np.linspace(66, 174, 109); th = np.linspace(-np.pi / 8 * 2, np.pi / 8 * 2, 181); RR, TT = np.meshgrid(r, th, indexing="ij"); half = (G["stator_thickness"] - 2 * G["stator_skin"]) / 2; Z = half * np.array([-.7746, 0, .7746]); wz = np.array([5, 8, 5]) / 18
    B = sum(w * field(np.stack([RR * np.cos(TT), RR * np.sin(TT), np.full(RR.shape, z)], -1).reshape(-1, 3)).reshape(RR.shape) for w, z in zip(wz, Z))
    x, y = RR * np.cos(TT) - rm, RR * np.sin(TT); leg = G["coil_leg_width"]; hr = G["coil_hole_radial"] / 2; slope = np.tan(np.radians(15)); hw = np.maximum(G["coil_hole_tangential"] / 2 + x * slope, .5)
    dx, dy = np.maximum(abs(x) - hr, 0), np.maximum(abs(y) - hw, 0) * np.cos(np.radians(15)); dist = np.hypot(dx, dy); N = G["turns"]; dA = RR * (r[1] - r[0]) * (th[1] - th[0]) * 1e-6; layers = (np.arange(24) + .5) / 24 * leg
    phi = []; steps = np.linspace(0, np.pi / 8, 33)
    for s in steps:                                                                                       # rotor turned by s: shift the field map along the angle (period: one pole pair, 45 degrees)
        Bs = np.stack([np.interp((th - s + np.pi / 8) % (np.pi / 4) - np.pi / 8, th, row) for row in B]); phi.append(np.mean([(Bs * dA)[dist <= q].sum() for q in layers]) * N)
    phi = np.array(phi); full = np.concatenate([phi[:-1], -phi[:-1]]) if abs(phi[-1] + phi[0]) < .1 * abs(phi[0]) else np.concatenate([phi, phi[-2:0:-1]]); c1 = 2 * np.abs(np.fft.rfft(full))[1] / len(full); ke = 8 * c1 * 4; ref = D["ke_phase_peak_Vs_per_rad"]
    mid = field(np.array([[rm, 0, 0.]]))[0]; a = (np.arange(40) + .5) * (np.pi / 8) / 40; q = np.linspace(80, 160, 81); QQ, AA = np.meshgrid(q, a, indexing="ij"); Bz = field(np.stack([QQ * np.cos(AA), QQ * np.sin(AA), 0 * QQ], -1).reshape(-1, 3)).reshape(QQ.shape); F = float(np.trapezoid((Bz ** 2).mean(1) / (8e-7 * np.pi) * 2 * np.pi * q, q) * 1e-6)
    R = dict(evidence="[CALC] two independent ways", voltage_constant_program=ref, voltage_constant_turn_by_turn=round(float(ke), 4), difference_pct=round(100 * (ke / ref - 1), 1), field_middle_program_T=D["B_midgap_peak_T"], field_middle_second_way_T=round(float(mid), 3), attraction_program_N=D["axial_attraction_N"], attraction_second_way_N=round(F));
    print(json.dumps(R, indent=1)); json.dump(R, open(H + "/check_generator.json", "w"), indent=1)
