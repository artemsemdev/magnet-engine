"""Can heat lift the water? Evaporate at the bottom, condense at the top, let the liquid fall through a turbine.   [CALC]
Fluid properties: CoolProp. Writes heat_lift.json, about 2 s.

Three questions:
1. How much heat does it take to bring one kilogram up as vapor, and how much energy does it give back when it falls?
2. How high would the pipe have to be to use the heat as well as physics allows (Carnot)?
3. What do a shallow and a deep borehole give with the best fluid?"""
import json, os
from CoolProp.CoolProp import PropsSI
H = os.path.dirname(os.path.abspath(__file__)); G = 9.81
DROP = 11.                       # m, the drop version 1 is made for
WIRE = 100 / (2.2 * G * DROP)    # share of the water power that version 1 turns into electricity: 100 W from 2.2 L/s and 11 m

def fluid(name, warm, cold, drop):
    """One kilogram goes around: liquid heated from cold to warm and evaporated, vapor rises, condenses at the top, falls."""
    tw, tc = warm + 273.15, cold + 273.15
    heat = PropsSI("H", "T", tw, "Q", 1, name) - PropsSI("H", "T", tc, "Q", 0, name)
    pw, pc = PropsSI("P", "T", tw, "Q", 0, name), PropsSI("P", "T", tc, "Q", 0, name)
    rho_l, rho_v = PropsSI("D", "T", tc, "Q", 0, name), PropsSI("D", "T", tw, "Q", 1, name)
    carnot = 1 - tc / tw
    return dict(fluid=name, warm_c=warm, cold_c=cold, drop_m=drop, heat_kj_kg=round(heat / 1e3, 1), fall_j_kg=round(G * drop, 1),
                share_of_heat=G * drop / heat, carnot=carnot, height_for_carnot_m=round(carnot * heat / G),
                pressure_warm_bar=round(pw / 1e5, 3), pressure_cold_bar=round(pc / 1e5, 3),
                vapor_column_bar=round(rho_v * G * drop / 1e5, 4), rises_by_itself=bool(pw - pc > rho_v * G * drop), liquid_density=round(rho_l))

if __name__ == "__main__":
    out = {}
    print("1 and 2. One kilogram through the loop, bottom 10 C, top 0 C (ground against winter air), drop 11 m")
    F = ["Water", "Ammonia", "n-Propane", "CO2", "R1233zd(E)", "Novec649", "SF6"]
    rows = [fluid(f, 10., 0.01, DROP) for f in F] + [fluid("Water", 90., 20., DROP), fluid("Novec649", 90., 20., DROP)]
    for r in rows: print(f"{r['fluid']:12s}{r['warm_c']:4.0f}/{r['cold_c']:2.0f} C  heat {r['heat_kj_kg']:7.1f} kJ/kg  fall {r['fall_j_kg']:.0f} J/kg  share {100 * r['share_of_heat']:.4f} %  Carnot {100 * r['carnot']:.1f} %  height for Carnot {r['height_for_carnot_m']:,} m  rises by itself: {r['rises_by_itself']}")
    out["fluids"] = rows

    print("\n3. What a source gives as electricity, year mean")
    S = []
    def source(name, heat_w, fluid_name, warm, cold, drop, hours, note):
        r = fluid(fluid_name, warm, cold, drop); w = heat_w * r["share_of_heat"]; el = w * WIRE; s = dict(name=name, heat_w=heat_w, fluid=fluid_name, warm_c=warm, cold_c=cold, drop_m=drop, water_power_w=round(w, 3), electric_w=round(el, 3), hours=hours, kwh_a=round(el * hours / 1000, 2), flow_l_s=round(heat_w / (r["heat_kj_kg"] * 1000), 5), note=note); S.append(s)
        print(f"{name:52s} heat {heat_w:8,.0f} W  {fluid_name:10s} drop {drop:5.0f} m  falling {s['water_power_w']:8.2f} W  electricity {s['electric_w']:7.2f} W  {s['kwh_a']:7.1f} kWh/a")
    source("Borehole 100 m, water vapor, pipe 11 m", 5000, "Water", 10., 0.01, DROP, 2400, "50 W per meter, VDI 4640 order of size; only when the air is colder than the ground")
    source("Borehole 100 m, CO2, pipe 11 m", 5000, "CO2", 10., 0.01, DROP, 2400, "same, best natural fluid")
    source("Borehole 100 m, CO2, turbine at the bottom, 100 m", 5000, "CO2", 10., 0.01, 100., 2400, "the liquid falls the whole borehole")
    source("Borehole 2,786 m, water vapor, pipe 11 m", 120000, "Water", 50., 10., DROP, 8766, "closed deep borehole Prenzlau: 120 kW of heat, operator slide; 50 C is an ESTIMATE")
    source("Borehole 2,786 m, best fluid, pipe 11 m", 120000, "Novec649", 50., 10., DROP, 8766, "same borehole, fluid with very little heat of evaporation")
    source("Solar collector 10 m2, water vapor, pipe 11 m", 1100 * 10 * .5 / 8.766, "Water", 90., 20., DROP, 8766, "1,100 kWh of sun per m2 and year, collector 50 %, ESTIMATE")
    out["sources"] = S

    print("\nHeat that 2.2 kg/s of steam would need:")
    q = 2.2 * fluid("Water", 90., 20., DROP)["heat_kj_kg"]; print(f"   {q:,.0f} kW for {2.2 * G * DROP:.0f} W of falling water and 100 W of electricity"); out["steam_for_100_w_kw"] = round(q)

    # second, independent way: the vapor column makes the top slightly colder than the bottom; Carnot between these two temperatures must give the same work as g x height
    print("\nCheck with the second law instead of g x h (both in J per kg):"); out["check"] = []
    for name, warm, drop in (("Water", 10., DROP), ("Water", 90., DROP), ("CO2", 10., DROP), ("n-Propane", 10., 100.)):
        t = warm + 273.15; p, rv, rl = PropsSI("P", "T", t, "Q", 0, name), PropsSI("D", "T", t, "Q", 1, name), PropsSI("D", "T", t, "Q", 0, name)
        latent = PropsSI("H", "T", t, "Q", 1, name) - PropsSI("H", "T", t, "Q", 0, name); top = PropsSI("T", "P", p - rv * G * drop, "Q", 0, name)
        second, first = latent * (t - top) / t, G * drop * (1 - rv / rl); out["check"].append(dict(fluid=name, warm_c=warm, drop_m=drop, second_law=round(second, 2), g_times_h=round(first, 2)))
        print(f"   {name:10s}{warm:4.0f} C {drop:4.0f} m:  second law {second:8.2f}   g x h {first:8.2f}   the top is only {t - top:.4f} K colder")
    json.dump(out, open(H + "/heat_lift.json", "w"), indent=1)
