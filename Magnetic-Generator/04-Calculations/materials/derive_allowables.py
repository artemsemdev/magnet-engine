#!/usr/bin/env python3
"""Derive design allowables for FDM parts and write allowables.json + worked_examples.json.

Design-independent. Every reduction factor is stated here; the reasoning and the source URLs are in
09-3D-Printing/materials-study.md. Units: MPa, kg/m3, degC, 1/K, EUR/kg.

allowable = datasheet UTS x k_print x k_time_temperature / safety_factor

DEFAULT KEYS ARE THE CONSERVATIVE ONES:
  allow_short_*   = 23 degC, minutes
  allow_creep_*   = 1 year of constant stress at 60 degC   (40 degC in *_40C_MPa)
  allow_fatigue_* = maximum stress in the cycle, 1e8 cycles at 60 degC (others in *_1e7_*, *_40C_*)
A value of 0.0 means "do not use this material for this load case".
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
YEAR_H = 8760.0

# --- reduction factors -------------------------------------------------------
K_PRINT_XY = 0.70   # home print vs. datasheet specimen, in-plane
K_PRINT_Z = 0.50    # same, across layers
SF_SHORT = 2.0
SF_CREEP = 2.0      # pipe practice for ABS: design factor 1.8-2.1 (GF)
SF_FATIGUE = 1.5    # on a curve that already has >= 90 % survival (PLA)
K_LAYER_NOTCH = 0.70  # extra knock-down for cyclic load across layers


def abs_rupture_stress(t_h, temp_c):
    """Lower-prediction-limit rupture stress of ABS pipe, EN ISO 15493 equation (GF). Valid 10-60 degC."""
    T = temp_c + 273.15
    return 10 ** ((math.log10(t_h) + 154.8961 - 55180.34 / T) / (98.73749 - 35935.57 / T))


def abs_rupture_time(stress, temp_c):
    T = temp_c + 273.15
    ls = math.log10(stress)
    return 10 ** (-154.8961 - 35935.57 * ls / T + 55180.34 / T + 98.73749 * ls)


TENSILE_TEST_H = 0.03          # a tensile test lasts about 2 min
S0 = abs_rupture_stress(TENSILE_TEST_H, 23)
TG_ABS = 101.0


def styrenic(temp_c, tg):
    """1-year and short-term strength retention from the ABS equation, shifted by the Tg difference.
    Used only for ABS, ASA, PC (small shift). It is falsified for PLA and PETG, see worked_examples."""
    te = temp_c + TG_ABS - tg
    return abs_rupture_stress(YEAR_H, te) / S0, abs_rupture_stress(TENSILE_TEST_H, te) / S0


# PA12 pipe: PPI TR-4 (2024) HDB 3150 / 2000 psi at 73 / 140 degF, 100 000 h; yield 39 MPa (Evonik)
PSI = 0.00689476
PA12_23 = 3150 * PSI / 39.0
PA12_60 = 2000 * PSI / 39.0
_a = math.log(PA12_60 / PA12_23) / (1 / 333.15 - 1 / 296.15)
PA12_40 = PA12_23 * math.exp(_a * (1 / 313.15 - 1 / 296.15))

# short-term retention of printed PA12-CF15 (Polymers 2026, 18, 563): 49.07 / 40.31 / 32.70 MPa at 23/40/60 degC
PA_T40, PA_T60 = 40.31 / 49.07, 32.70 / 49.07


# --- fatigue: maximum stress / UTS at N cycles --------------------------------
def fat_pla(n):      # Ezeh & Susmel 2019: 0.10 UTS at 2e6, inverse slope 5.5, Ps >= 90 %
    return 0.10 * (2e6 / n) ** (1 / 5.5)


def basquin(c, b, uts):  # Polymers 2026, 18, 302: stress range at R = 0.05 -> max = range / 0.95
    return lambda n: c * n ** b / 0.95 / uts


fat_asa = basquin(57.961, -0.152, 31.7)
fat_pc = basquin(101.77, -0.247, 57.1)
fat_pa12 = basquin(296.75, -0.274, 37.0)

DS = "DATASHEET"
W = "https://wiki.polymaker.com/polymaker-products/more-about-our-products/documents/technical-data-sheets/"
PM = "https://polymaker.com/wp-content/uploads/"
FB = "https://fiberon.polymaker.com/wp-content/uploads/"
SH = "https://www.3djake.de/"

F_PLA = "PLA unifying curve, Ezeh & Susmel 2019 (measured to 2e6 cycles, extrapolated beyond)"
F_BORROW = "ESTIMATE: no usable fatigue data found, PLA unifying curve borrowed"
F_PA = "ESTIMATE: printed Nylon 12 curve (Polymers 2026, 18, 302) borrowed; measured to 1e6, extrapolated beyond"

abs40, absS40 = styrenic(40, 101); abs60, absS60 = styrenic(60, 101)
asa40, asaS40 = styrenic(40, 98); asa60, asaS60 = styrenic(60, 98)
pc40, pcS40 = styrenic(40, 113); pc60, pcS60 = styrenic(60, 113)

C_ABS = "ABS pipe rupture equation (EN ISO 15493, GF) at 1 year"
C_PLA = ("ESTIMATE: ABS ratio x 0.35 at 40 degC; 0 at 60 degC because printed PLA ruptured within 3 h at "
         "60 degC / 10 MPa (Dogan 2022)")
C_PA = "PA12 pipe HDB (PPI TR-4) / yield"

# name: density, E_xy, E_z, nu, uts_xy, uts_z, creep ratio 40/60, short retention 40/60, fatigue fn,
#       t_max, cte_xy, price, texts
M = {
 "PLA": dict(rho=1170, E=3426.9, Ez=3064.9, nu=0.36, xy=52.3, z=40.5, c=(0.35*abs40, 0.0), k=(0.75, 0.0),
    f=fat_pla, tmax=35, cte=68e-6, price=15.0, src=W+"pla/polylite-tm-pla", grade="Polymaker PolyLite PLA",
    ctxt=C_PLA, ftxt=F_PLA, ktxt="ESTIMATE from HDT 58 degC at 1.8 MPa", ctetxt="ESTIMATE: generic neat-polymer value, not looked up",
    ptxt="typical shelf price 14.99-24.00 EUR/kg, "+SH+"3d-drucker-filamente-und-resin/pla-filament"),
 "PLA_PLUS": dict(rho=1230, E=2932.2, Ez=2633.0, nu=0.36, xy=49.8, z=36.5, c=(0.35*abs40, 0.0), k=(0.75, 0.0),
    f=fat_pla, tmax=35, cte=68e-6, price=32.0, src=PM+"TDS_Polymaker_PolyLite-PLA-Pro_V5.6_2026-01-05_EN.pdf",
    grade="Polymaker PolyLite PLA Pro", ctxt=C_PLA, ftxt=F_PLA, ktxt="ESTIMATE from HDT 58 degC at 1.8 MPa",
    ctetxt="ESTIMATE: generic neat-polymer value, not looked up",
    ptxt="PolyLite PLA Pro, 3 kg spool, "+SH+"polymaker/polymide-copa-black (listing); other PLA+ brands from 11.19"),
 "PETG": dict(rho=1250, E=2116.8, Ez=1898.7, nu=0.38, xy=50.8, z=42.8, c=(0.70*abs40, 0.50*abs60), k=(0.80, 0.50),
    f=fat_pla, tmax=55, cte=68e-6, price=20.0, src=W+"petg-pet/polylite-tm-petg", grade="Polymaker PolyLite PETG",
    ctxt="ESTIMATE: ABS ratio x 0.70 at 40 degC, x 0.50 at 60 degC (Tg 81 degC, HDT 75 degC at 1.8 MPa)",
    ftxt=F_BORROW, ktxt="ESTIMATE from HDT 75 degC at 1.8 MPa",
    ctetxt="ESTIMATE: generic; one datasheet found lists 43e-6 (Xometry), judged low",
    ptxt="Polymaker PETG 1 kg 19.99 EUR, "+SH+"polymaker",
    extra="Older TDS V5.2 of the same product: UTS 31.9 (XY) / 13.4 (Z) MPa. Z strength depends strongly on settings."),
 "ABS": dict(rho=1040, E=2246.6, Ez=2080.9, nu=0.38, xy=33.4, z=29.7, c=(abs40, abs60), k=(absS40, absS60),
    f=fat_pla, tmax=70, cte=60.8e-6, price=20.0, src=PM+"lana-downloads/TDS_Polymaker_PolyLite-ABS_V5.6_2025-12-30_EN.pdf",
    grade="Polymaker PolyLite ABS", ctxt=C_ABS, ftxt=F_BORROW, ktxt="CALC from ABS rupture equation at 0.03 h",
    ctetxt="Stratasys ABS-M30 data sheet, 60.77 um/m/K", ptxt="Polymaker ABS 1 kg 19.99 EUR, "+SH+"3d-drucker-filamente-und-resin/abs-filament"),
 "ASA": dict(rho=1130, E=2379.0, Ez=1965.0, nu=0.38, xy=43.8, z=32.0, c=(asa40, asa60), k=(asaS40, asaS60),
    f=fat_asa, tmax=70, cte=69.4e-6, price=25.0, src=W+"abs-asa/polylite-tm-asa", grade="Polymaker PolyLite ASA",
    ctxt=C_ABS+", shifted by the 3 K Tg difference. ESTIMATE: ASA assumed to creep like ABS",
    ftxt="printed ASA S-N curve (Polymers 2026, 18, 302), measured to 1e6 cycles, extrapolated beyond",
    ktxt="CALC from ABS rupture equation at 0.03 h", ctetxt="Stratasys ASA data sheet, 69.38 um/m/K (XY sample)",
    ptxt="Polymaker or 3DJAKE ASA 1 kg 24.99 EUR, "+SH+"3d-drucker-filamente-und-resin/asa-filament"),
 "PC": dict(rho=1190, E=2497.0, Ez=2371.0, nu=0.38, xy=69.1, z=52.8, c=(pc40, pc60), k=(pcS40, pcS60),
    f=fat_pc, tmax=85, cte=65e-6, price=35.0, src=W+"polycarbonate/polylite-tm-pc", grade="Polymaker PolyLite PC",
    ctxt="ESTIMATE: "+C_ABS+", shifted by the 12 K Tg difference; printed PC did not rupture in 3 h at 60 degC / 20 MPa (Dogan 2022)",
    ftxt="printed PC S-N curve (Polymers 2026, 18, 302), measured to 1e6 cycles, extrapolated beyond",
    ktxt="ESTIMATE from shifted ABS equation", ctetxt="ESTIMATE: generic PC value, not looked up",
    ptxt="PolyLite PC 1 kg 34.99 EUR, "+SH+"3d-drucker-filamente-und-resin/pc-filament"),
 "PA6_COPA": dict(rho=1120, E=724.0, Ez=660.0, nu=0.40, xy=34.3, z=13.7, c=(0.8*PA12_40, 0.8*PA12_60), k=(PA_T40, PA_T60),
    f=fat_pa12, tmax=50, cte=84e-6, price=93.3, src=PM+"lana-downloads/TDS_Polymaker_PolyMide-CoPA_V5.5_2026-01-06_EN.pdf",
    grade="Polymaker PolyMide CoPA (PA6/6.6), WET values", ctxt="ESTIMATE: "+C_PA+" x 0.8 for PA6", ftxt=F_PA,
    ktxt="ESTIMATE: retention of printed PA12-CF15", ctetxt="ESTIMATE: Stratasys Nylon 12 value, 84.35 um/m/K",
    ptxt="750 g 69.99 EUR, "+SH+"polymaker/polymide-copa-black", extra="Dry values: E 2703/2209, UTS 78.0/45.8 MPa. Water uptake 2.82 %."),
 "PA12_CF": dict(rho=1060, E=3131.7, Ez=1622.0, nu=0.38, xy=71.7, z=42.1, c=(PA12_40, PA12_60), k=(PA_T40, PA_T60),
    f=fat_pa12, tmax=85, cte=22e-6, price=140.0, src=FB+"TDS_FIBERON-PA12-CF10_V1.1_EN.pdf", grade="Polymaker Fiberon PA12-CF10, annealed, WET values",
    ctxt="ESTIMATE: "+C_PA+" of unfilled PA12", ftxt=F_PA, ktxt="printed PA12-CF15 (Polymers 2026, 18, 563)",
    ctetxt="ESTIMATE: Onyx along the bead, 2.2e-5; across layers up to 24.8e-5", ptxt="500 g 69.99 EUR, "+SH+"3d-drucker-filamente-und-resin/nylon-filament",
    extra="Dry values: E 3311/1807, UTS 77.4/52.2 MPa.", ctez=248e-6),
 "PA6_CF": dict(rho=1170, E=2508.1, Ez=1056.1, nu=0.38, xy=54.7, z=25.5, c=(0.8*PA12_40, 0.8*PA12_60), k=(PA_T40, PA_T60),
    f=fat_pa12, tmax=100, cte=22e-6, price=90.0, src=FB+"TDS_FIBERON-PA6-CF20_V1.1_EN.pdf", grade="Polymaker Fiberon PA6-CF20, annealed, WET values",
    ctxt="ESTIMATE: "+C_PA+" x 0.8 for PA6", ftxt=F_PA, ktxt="ESTIMATE: retention of printed PA12-CF15",
    ctetxt="ESTIMATE: Onyx along the bead, 2.2e-5; across layers up to 24.8e-5", ptxt="500 g 44.99 EUR, "+SH+"3d-drucker-filamente-und-resin/nylon-filament",
    extra="Dry values: E 8637/3760, UTS 109.3/54.0 MPa. Wet part loses half its strength and 70 % of its stiffness.", ctez=248e-6),
 "PET_CF": dict(rho=1340, E=5481.0, Ez=3558.8, nu=0.38, xy=65.9, z=27.9, c=(0.7*PA12_40, 0.7*PA12_60), k=(PA_T40, PA_T60),
    f=fat_pla, tmax=85, cte=25e-6, price=50.0, src=FB+"TDS_FIBERON-PET-CF17_V1.0_EN.pdf", grade="Polymaker Fiberon PET-CF17, annealed 120 degC / 10 h",
    ctxt="ESTIMATE: PA12 ratio x 0.7; printed CF-PET ruptured within 3 h at 30 MPa, room temperature (Gebrehiwot 2024)",
    ftxt=F_BORROW, ktxt="ESTIMATE: retention of printed PA12-CF15", ctetxt="ESTIMATE, no source found",
    ptxt="500 g 24.99 EUR, "+SH+"polymaker/fiberon-pet-cf17-black", extra="Brittle: elongation at break 2.4 / 0.8 %."),
 "PET_GF": dict(rho=1430, E=4144.2, Ez=3428.9, nu=0.38, xy=59.9, z=48.2, c=(0.7*PA12_40, 0.5*PA12_60), k=(PA_T40, PA_T60),
    f=fat_pla, tmax=65, cte=35e-6, price=30.0, src=FB+"TDS_FIBERON-PET-GF15_V1.0_EN.pdf", grade="Polymaker Fiberon PET-GF15, annealed 120 degC / 16 h",
    ctxt="ESTIMATE: PA12 ratio x 0.7 at 40 degC, x 0.5 at 60 degC (Tg 59.5 degC)", ftxt=F_BORROW,
    ktxt="ESTIMATE: retention of printed PA12-CF15", ctetxt="ESTIMATE, no source found", ptxt="1 kg 29.99 EUR, "+SH+"polymaker"),
 "PPS_CF": dict(rho=1290, E=5446.7, Ez=2790.0, nu=0.38, xy=59.4, z=32.0, c=(0.8*PA12_40, 0.8*PA12_60), k=(PA_T40, PA_T60),
    f=fat_pla, tmax=110, cte=20e-6, price=160.0, src=FB+"TDS_FIBERON-PPS-CF10_V1.1_EN-1.pdf", grade="Polymaker Fiberon PPS-CF10, annealed 125 degC / 16 h",
    ctxt="ESTIMATE: PA12 ratio x 0.8, no PPS-CF creep data found", ftxt=F_BORROW,
    ktxt="ESTIMATE: retention of printed PA12-CF15 (pessimistic for PPS)", ctetxt="ESTIMATE, no source found",
    ptxt="500 g 79.99 EUR, "+SH+"polymaker/fiberon-pps-cf10-black", extra="Brittle: elongation at break 1.4 / 1.6 %."),
}


def build(m):
    o = dict(grade=m["grade"], density_kg_m3=m["rho"], E_MPa=m["E"], E_z_MPa=m["Ez"], nu=m["nu"],
             uts_xy_MPa=m["xy"], uts_z_MPa=m["z"], t_max_continuous_C=m["tmax"], cte_1_K=m["cte"],
             price_eur_kg=m["price"], k_T_40C=round(m["k"][0], 3), k_T_60C=round(m["k"][1], 3))
    if "ctez" in m:
        o["cte_z_1_K"] = m["ctez"]
    for ax, kp, kn in (("xy", K_PRINT_XY, 1.0), ("z", K_PRINT_Z, K_LAYER_NOTCH)):
        s = m[ax] * kp
        r = lambda v: round(v, 2)
        o[f"allow_short_{ax}_MPa"] = r(s / SF_SHORT)
        o[f"allow_creep_{ax}_40C_MPa"] = r(s * m["c"][0] / SF_CREEP)
        o[f"allow_creep_{ax}_60C_MPa"] = r(s * m["c"][1] / SF_CREEP)
        o[f"allow_creep_{ax}_MPa"] = o[f"allow_creep_{ax}_60C_MPa"]
        for n, tag in ((1e7, "1e7"), (1e8, "1e8")):
            for i, T in enumerate(("40C", "60C")):
                o[f"allow_fatigue_{ax}_{tag}_{T}_MPa"] = r(s * m["f"](n) * m["k"][i] * kn / SF_FATIGUE)
        o[f"allow_fatigue_{ax}_MPa"] = o[f"allow_fatigue_{ax}_1e8_60C_MPa"]
    if "extra" in m:
        o["note"] = m["extra"]
    d = f"{DS}: {m['src']} (accessed 2026-12-23)"
    f = "CALC: UTS x k_print / SF_short, factors ESTIMATE"
    c = f"CALC: UTS x k_print x creep ratio / SF_creep; ratio: {m['ctxt']}"
    g = f"CALC: UTS x k_print x k_T x fatigue ratio / SF_fatigue; ratio: {m['ftxt']}"
    o["evidence"] = dict(density_kg_m3=d, E_MPa=d, E_z_MPa=d, nu="ESTIMATE: not published for FDM parts",
        uts_xy_MPa=d, uts_z_MPa=d, k_T="short-term strength retention; " + m["ktxt"],
        allow_short_xy_MPa=f, allow_short_z_MPa=f, allow_creep_xy_MPa=c, allow_creep_z_MPa=c,
        allow_fatigue_xy_MPa=g, allow_fatigue_z_MPa=g + "; extra layer-notch factor 0.70 ESTIMATE",
        t_max_continuous_C="ESTIMATE: HDT(1.8 MPa) - 20 K, capped at 70 for ABS/ASA (rupture equation collapses above) and 100 for PA6-CF (ageing unknown)",
        cte_1_K=m["ctetxt"], price_eur_kg=m["ptxt"] + " (accessed 2026-12-23, incl. VAT)")
    return o


out = {"_meta": dict(
    status="Theoretical allowables. No physical test has been performed. Verify with the coupon procedure.",
    defaults="allow_short = 23 degC; allow_creep = 1 year at 60 degC; allow_fatigue = max stress, 1e8 cycles, 60 degC; 0.0 = do not use",
    validity="100 % infill or solid walls. Unnotched. Multiply local stress by the notch factor yourself.",
    factors=dict(k_print_xy=K_PRINT_XY, k_print_z=K_PRINT_Z, sf_short=SF_SHORT, sf_creep=SF_CREEP,
                 sf_fatigue=SF_FATIGUE, k_layer_notch=K_LAYER_NOTCH),
    generated_by="04-Calculations/materials/derive_allowables.py")}
out.update({k: build(v) for k, v in M.items()})
(HERE / "allowables.json").write_text(json.dumps(out, indent=2) + "\n")

# --- worked examples (assumed geometry, NOT the frozen design) ------------------
w1200 = 2 * math.pi * 1200 / 60
w300 = 2 * math.pi * 300 / 60
m_mag, r_mag, r_ring, area = 0.48, 0.085, 0.105, 8e-3 * 8e-3
hoop = lambda w: (m_mag * w**2 * r_mag / (2 * math.pi) / area + 1130 * (w * r_ring) ** 2) / 1e6
T300 = 60 / 0.7 / w300
ex = dict(
    note="Assumed inputs, for orientation only. Replace with 03-Engineering/design_params.json.",
    abs_equation_check=dict(
        predicted_min_at_60C_20MPa=round(abs_rupture_time(20, 60) * 60, 1), measured_min_Dogan_2022="about 3",
        predicted_h_at_60C_10MPa=round(abs_rupture_time(10, 60), 1), measured_60C_10MPa="no rupture in 3 h",
        predicted_h_at_40C_20MPa=round(abs_rupture_time(20, 40), 1), measured_40C_20MPa="no rupture in 3 h"),
    tg_shift_rejected=dict(
        PLA_40C_3h_predicted_MPa=round(abs_rupture_stress(3, 80), 2), PLA_measured="held 20 MPa for 3 h",
        CPE_60C_3h_predicted_MPa=round(abs_rupture_stress(3, 80), 2), CPE_measured="held 10 MPa for 3 h"),
    abs_1yr_rupture_MPa={str(T): round(abs_rupture_stress(YEAR_H, T), 2) for T in (23, 40, 50, 60, 70, 80)},
    retention_ring=dict(magnet_mass_kg=m_mag, magnet_radius_m=r_mag, ring_section_mm2=64,
        hoop_MPa_1200rpm=round(hoop(w1200), 2), hoop_MPa_1800rpm=round(hoop(1.5 * w1200), 2)),
    axial_attraction_N={f"B={B} T, A={A} cm2": round(B**2 * A * 1e-4 / (2 * 4e-7 * math.pi)) for B in (0.5, 0.7) for A in (30, 60)},
    shaft_torque_Nm_300rpm_60W_eta70=round(T300, 2),
    stator_reaction=dict(tangential_force_N_at_80mm=round(T300 / 0.08, 1), bearing_stress_MPa_6xM4x8mm=round(T300 / 0.08 / (6 * 4 * 8), 2)),
    thermal_loosening_mm_dT40={f"{n} seat, D={D} mm": round(D * (c - 11.5e-6) * 40, 3)
        for n, c in (("ASA", 69.4e-6),) for D in (22, 28, 32, 35, 200)},
    cycles=dict(days_to_1e8_at_300rpm=round(1e8 / 300 / 1440, 1), days_to_1e8_at_1200rpm=round(1e8 / 1200 / 1440, 1),
        cycles_per_year_1200rpm=1200 * 60 * 8760))
(HERE / "worked_examples.json").write_text(json.dumps(ex, indent=2) + "\n")

if __name__ == "__main__":
    print(json.dumps(ex, indent=1))
    print(f"PA12 ratios 23/40/60: {PA12_23:.3f} {PA12_40:.3f} {PA12_60:.3f}")
    for n in ("ABS", "ASA", "PC", "PETG"):
        print(n, "creep ratios", [round(x, 3) for x in M[n]["c"]])
    for n, f in (("PLA", fat_pla), ("ASA", fat_asa), ("PC", fat_pc), ("PA12", fat_pa12)):
        print("fatigue ratio", n, [round(f(x), 3) for x in (1e6, 1e7, 1e8)])
    hdr = "| Material | short XY | short Z | creep 40 XY | creep 40 Z | creep 60 XY | creep 60 Z | fat. 1e7 40 XY | fat. 1e8 40 XY | fat. 1e8 60 XY | fat. 1e8 60 Z | T max |"
    print(hdr); print("|" + "---|" * 12)
    for k in M:
        o = out[k]
        print(f"| {k} | " + " | ".join(f"{o[x]:.1f}" for x in ("allow_short_xy_MPa", "allow_short_z_MPa",
            "allow_creep_xy_40C_MPa", "allow_creep_z_40C_MPa", "allow_creep_xy_60C_MPa", "allow_creep_z_60C_MPa",
            "allow_fatigue_xy_1e7_40C_MPa", "allow_fatigue_xy_1e8_40C_MPa", "allow_fatigue_xy_1e8_60C_MPa",
            "allow_fatigue_z_1e8_60C_MPa")) + f" | {o['t_max_continuous_C']} |")
