"""Text of report.md and tables.md. All numbers come from where_in_germany.py, so they follow when the machine or its price changes. Read the sentences again after a large change."""
SAY = {"Fehmarn": "The windiest place for the machine with the normal mast: flat fields on an island in the Baltic Sea.", "North Frisian mainland": "Open marsh and flat land behind the North Sea shore. In the first 5 km at the sea it needs the stronger mast.", "Schleswig-Flensburg": "Open fields between the North Sea marsh and the Baltic Sea.", "Dithmarschen": "Flat fields at the North Sea. In the first 5 km at the sea it needs the stronger mast.", "Rügen and Hiddensee": "Open fields at the Baltic Sea, windiest in the north and close to the water.", "Aurich, Wittmund, Friesland, Emden": "Flat East Frisian land. In the first 5 km at the sea it needs the stronger mast.", "Rendsburg-Eckernförde with Kiel": "Flat land between two seas; the west of the district is the windiest part.", "Leer district": "Flat marsh at the Ems.", "Cuxhaven": "Flat land between Elbe and Weser. In the first 5 km at the sea it needs the stronger mast.", "Ammerland and Wesermarsch": "Flat green land behind the North Sea coast."}
def film(best, cen): return [dict(name=r["region"], state=r["state"], wind_m_s=r["wind"], house_gain_kwh=r["gain_kwh"], payback_years=r["payback_years"], center_km=cen[r["region"]], sentence=SAY.get(r["region"], "Open, windy land.")) for r in best]
def pay(r): return r["payback_years"] if r["payback_years"] in ("never", "over 60") else r["payback_years"] + " years"
def line(r, state=True): return f"| {r['region']} |" + (f" {r['state']} |" if state else "") + f" {r['wind']:.1f} ({r['wind_best_tenth']:.1f}) | {r['gain_kwh']} ({r['gain_best_tenth_kwh']}) | {r['saves_eur']} ({r['saves_best_tenth_eur']}) | {r['payback_years']} ({r['payback_best_tenth_years']}) |"

def tables(state, R, N):
    L = ["# Tables: wind, gain and payback by state and region", "", f"`[SIM]` Made by [where_in_germany.py](where_in_germany.py). Nothing has been built or tested. Explanation in [report.md](report.md).", "",
         f"- **First number:** the middle of the region, half of the open land is better, half is worse. **In brackets:** the windiest tenth.", f"- **Wind:** yearly mean in m/s, 8.5 m above open land. In a village the gain is about half.", f"- **Gain:** extra kWh a year for a house that already has 4 solar modules and a battery. **Saves:** EUR a year at {N['price']} EUR/kWh.", f"- **Payback:** {N['cost_eur']:,} EUR for parts, {N['upkeep']:.0f} EUR a year for spare parts. \"Never\": more than 200 years.", "", "## The 16 states", "", "Only land where the normal machine may stand: without the North Sea islands, the first 5 km at the North Sea shore and land above 800 m. The column Beyond the limit shows the share of this excluded land.", "",
         "| State | Wind m/s | Gain kWh | Saves EUR | Payback years | Recommended land | Beyond the limit | Building rule below 10 m, short form | Verdict |", "|---|---:|---:|---:|---:|---:|---:|---|---|"]
    for r in sorted(state, key=lambda r: -r["_mid"]): L.append(line(r, False) + f" {r['km2_recommended']:,} km² | {100 * r['storm_share']:.0f} % | {r['rule']} | {r['verdict']} |")
    L += ["", "The building rules are a short form of [rules.md](../rules.md), which names the laws and what is not verified. Ask the building office in writing.", "", "## Regions where the machine may stand", "", "| Region | State | Wind m/s | Gain kWh | Saves EUR | Payback years | Building rule, short form | Verdict |", "|---|---|---:|---:|---:|---:|---|---|"]
    L += [line(r) + f" {r['rule']} | {r['verdict']} |" for r in R if r["storm_share"] <= .5]
    L += ["", "Hill regions count only the higher part: Eifel, Hunsrück, Westerwald, Vogelsberg above 400 m, Sauerland above 450 m, Rhön, Ore Mountains, Bavarian Forest above 500 m, Swabian Jura above 650 m, Fläming above 80 m, all below 800 m. The regions follow the borders of districts, so they are not exactly the natural landscapes. Coastal districts count without the first 5 km at the North Sea.", "", "## Windy land beyond the storm limit", "", f"The machine is calculated for gusts of {N['gust_limit']:.0f} m/s. For open land at 8.5 m the building code expects {N['code_gusts_m_s']['zone 4, open']:.1f} m/s inland in wind zone 4, {N['code_gusts_m_s']['zone 4, coast']:.1f} m/s at the coast and {N['code_gusts_m_s']['zone 4, island']:.1f} m/s on the North Sea islands `[CALC]`. Above 800 m it raises the load, above 1,100 m it gives no number.", "", "| Region | State | Wind m/s | Gain kWh | Saves EUR | Payback years | Verdict |", "|---|---|---:|---:|---:|---:|---|"] + [line(r) + f" {r['verdict']} |" for r in R if r["storm_share"] > .5]
    L += ["", "The stronger mast is described in [structure.md](../calculations/structure.md), section Coast and islands. Its extra cost is not in these numbers. The width of 5 km is our own choice: inside of it two stations measured more than the limit, farther inland none did.", "", "| Largest gust in 20 to 30 years, at 8.5 m | Stations | Over the limit |", "|---|---:|---:|"] + [f"| {n} | {N['gusts'][k]['stations']} | {N['gusts'][k]['over_limit']} |" for k, n in (("islands", "North Sea islands"), ("shore", "North Sea shore, first 5 km"), ("rest of zone 4", "rest of wind zone 4"), ("above 800 m", "above 800 m"), ("elsewhere", "all other places"))]
    L += ["", "## Check: map against measuring stations in the same regions", "", "Mean wind at 8.5 m over open land in m/s. All stations are in [stations.csv](stations.csv).", "", "| Region | Stations | Measured | Map at the same places | Map minus measured |", "|---|---:|---:|---:|---:|"] + [f"| {r['region']} | {r['stations']} | {r['stations_measured']:.1f} | {r['stations_map']:.1f} | {r['stations_map'] - r['stations_measured']:+.1f} |" for r in R if r["stations"]]
    L += ["", "Two things stand out. Stations in towns or valleys measure less than open land nearby, for example in the Ore Mountains and at the Lower Rhine. Stations on hilltops or right at the coast measure more.", ""]
    return "\n".join(L)

def report(best, R, state, N):
    g, b = N["gusts"], N["by_wind"]; top = best[0]; worst = [r["region"] for r in R if r["storm_share"] <= .5 and not r["region"].startswith("Fläming")][-4:]; fl, vi = N["ground"]["farm with hedges"] / N["ground"]["open field"], N["ground"]["village"] / N["ground"]["open field"]; by = {r["region"]: r for r in R}; shore, isle = by["North Sea shore, first 5 km"], by["North Sea islands"]; save = N["more_solar_kwh"] * N["price"]
    return f"""# Where in Germany should this wind generator stand?

`[SIM]` from {N['hours_million']} million measured hours at {N['stations']} weather stations, 1996 to 2025, and the wind map of the German weather service. The machine has not been built or tested.

## The short answer

- **Best:** open land in the far north: **{best[0]['region']}, {best[1]['region']}, {best[2]['region']}**. There it brings a house {best[2]['gain_kwh']} to {best[0]['gain_kwh']} kWh a year.
- **Right at the North Sea shore** (first 5 km) there is even more wind, {shore['wind']} m/s and {shore['gain_kwh']} kWh, but only with the [stronger mast](../calculations/structure.md).
- **Not worth it:** {', '.join(worst[:-1])} and {worst[-1]} ({min(r['gain_kwh'] for r in R if r['region'] in worst)} to {max(r['gain_kwh'] for r in R if r['region'] in worst)} kWh), and every place between houses or trees.
- **Too stormy for this machine:** the North Sea islands and land above 800 m.
- **As an investment, solar modules win everywhere.** Even in the best region the machine needs about {pay(top)} to pay for its parts.
- **Typical for Germany** are {N['median_wind']} m/s at 8.5 m over open land. That gives about {N['median_gain']} kWh a year.

![Recommendation map](map_recommendation.png)

"Recommended" (4.5 m/s and more) is {N['share_recommended']} % of the country, "possible" (3.5 to 4.5 m/s) {N['share_possible']} %. More: [wind map](map_wind.png), [gain map](map_gain.png), [all states and regions](tables.md).

## The ten best regions

First number: middle of the region. In brackets: the windiest tenth.

| Region | State | Wind m/s | Gain kWh a year | Saves EUR a year | Payback years |
|---|---|---:|---:|---:|---:|
""" + "\n".join(line(r) for r in best) + f"""

In the hills only free hilltops are worth a look: Rhön, Sauerland, Eifel, Westerwald, Ore Mountains. Their windiest tenth has 4.2 to 4.6 m/s.

**Storm limit.** The machine is calculated for gusts of {N['gust_limit']:.0f} m/s. On the mainland coast of the strongest wind zone the building code expects {N['code_gusts_m_s']['zone 4, coast']:.1f} m/s, so almost no reserve is left there. Measured in 20 to 30 years:
- North Sea shore, first 5 km: {g['shore']['over_limit']} of {g['shore']['stations']} stations had stronger gusts, Sankt Peter-Ording 47.7 m/s and Strucklahnungshörn 46.1 m/s. The rest of this wind zone: {g['rest of zone 4']['over_limit']} of {g['rest of zone 4']['stations']}, but Cape Arkona on Rügen came close with 44.6 m/s.
- Above 800 m: {g['above 800 m']['over_limit']} of {g['above 800 m']['stations']}. North Sea islands: {g['islands']['over_limit']} of {g['islands']['stations']}, Sylt with 51 m/s.
- All other places: {g['elsewhere']['over_limit']} of {g['elsewhere']['stations']}, Stötten on the edge of the Swabian Jura. So be careful on every exposed hilltop.

## When does the energy come?

{N['winter_half_house']} % of the gain comes from October to March. Solar modules bring only {N['winter_half_sun']} % of their energy then. In December the machine adds about {N['december_kwh']['machine_at_4_5_m_s']} kWh at 4.5 m/s, and four modules bring {N['december_kwh']['four_solar_modules']} kWh. **This is the real reason to build it: winter and night, not money.**

## Which side of the site must be free?

A wind rose shows from which side the wind comes. Its long wedges point to the side that must be free of houses and trees.

- At {N['from_south_to_west']} % of {N['direction_stations']} stations most energy comes from between south and west-northwest, usually from west-southwest ([map](map_wind_direction.png)).
- South to northwest brings {N['energy_south_to_northwest']} % of the energy, northeast to southeast {N['energy_northeast_to_southeast']} %. **Keep the southwest and west free.** If something must stand near the mast, then in the north.
- Some places differ. In Dresden and Düsseldorf much energy also comes from the southeast ([16 wind roses](wind_roses.png)). Look at the nearest station.

## Check your own place

1. **Map:** below 3.5 m/s stop here and buy solar modules.
2. **Ground:** our numbers are for open fields. Between hedges about {100 * fl:.0f} % of the gain is left, in a village about {100 * vi:.0f} %.
3. **Distance:** stay 20 times the height of an obstacle away, at least 13 times. For a house of 8 m this is 160 m, at least 104 m. A mast below 10 m cannot rise above trees, so only distance helps.
4. **Measure:** put a wind meter at 8.5 m from October to March and compare with the nearest weather station. Build with 4.5 m/s or more, or if winter energy matters more to you than money.
5. **Permit:** the rules differ from state to state, see [rules.md](../rules.md). Ask the building office.

## When solar modules are the better choice

Four more modules cost about 760 EUR with frames, slabs and cables (prices from [version 1](../../Magnetic-Generator/13-Bill-of-Materials/bom-anker.md), ESTIMATE). They bring the same house about {N['more_solar_kwh']} kWh a year and pay back in about {760 / save:.0f} years. The machine costs {N['cost_eur']:,} EUR and brings {min(r['gain_kwh'] for r in best)} to {max(r['gain_kwh'] for r in best)} kWh in the ten best regions. **If you have room for more modules, buy them first, everywhere in Germany.**

## How exact is this?

- **Map against stations:** typical error {N['error_rms']} m/s ([picture](map_error.png)), or about {N['gain_error_mean_abs']} kWh at an average gain of {N['gain_error_of']} kWh. The map finds the region. It does not replace a measurement.
- **Corrected:** the original map shows {N['map_too_high_before']:.1f} m/s more than the stations measured, because the effect of single obstacles was taken out. We lowered it. A perfectly free place can have up to {N['free_site_bonus']:.1f} m/s more than we show.
- **Age:** the map stands for 1981 to 2000. In the last ten years the wind was {abs(N['trend_pct']):.0f} % {'weaker' if N['trend_pct'] < 0 else 'stronger'} than from 1996 to 2005 ({N['trend_stations']} stations).
- **Hills and forest:** the wind changes within a few hundred meters there. We count the better half of every square kilometer. Ice is not included.
- **Storm loads** come from the 2010 edition of the standard. The edition of 2024 was not read, UNVERIFIED.

## Sources

Deutscher Wetterdienst, CC BY 4.0, processed: [hourly wind](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/wind/historical/), [daily gusts](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/historical/), [wind map](https://opendata.dwd.de/climate_environment/CDC/grids_germany/multi_annual/wind_parameters/resol_200x200/). Borders, elevation: © [BKG](https://www.bkg.bund.de) 2026, [dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0), processed. Storm: [wind zones, DIBt 2022](https://www.dibt.de/fileadmin/dibt-website/Dokumente/Referat/P5/Technische_Bestimmungen/Windzonen_nach_Verwaltungsgrenzen.xlsx), [formulas, Dlubal](https://www.dlubal.com/de/support-und-schulungen/support/knowledge-base/001554). Distance: [20 times, top agrar](https://www.topagrar.com/heftplus/weitere-infos-zur-planung-eines-kleinwindrads-13232571.html), [13 times, Swiss energy office](https://pubdb.bfe.admin.ch/de/publication/download/8473).
"""
