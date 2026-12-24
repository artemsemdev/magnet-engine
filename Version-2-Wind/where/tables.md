# Tables: wind, gain and payback by state and region

`[SIM]` Made by [where_in_germany.py](where_in_germany.py). Nothing has been built or tested. Explanation in [report.md](report.md).

- **First number:** the middle of the region, half of the open land is better, half is worse. **In brackets:** the windiest tenth.
- **Wind:** yearly mean in m/s, 8.5 m above open land. In a village the gain is about half.
- **Gain:** extra kWh a year for a house that already has 4 solar modules and a battery. **Saves:** EUR a year at 0.33 EUR/kWh.
- **Payback:** 4,640 EUR for parts, 30 EUR a year for spare parts. "Never": more than 200 years.

## The 16 states

Only land where the normal machine may stand: without the North Sea islands, the first 5 km at the North Sea shore and land above 800 m. The column Beyond the limit shows the share of this excluded land.

| State | Wind m/s | Gain kWh | Saves EUR | Payback years | Recommended land | Beyond the limit | Building rule below 10 m, short form | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Schleswig-Holstein | 4.2 (4.8) | 403 (521) | 133 (172) | 45 (33) | 4,022 km² | 9 % | free outside of towns, up to 15 m | possible, recommended in the windiest places |
| Mecklenburg-Western Pomerania | 3.8 (4.2) | 324 (414) | 107 (137) | over 60 (44) | 1,155 km² | 0 % | permit needed in residential and mixed areas | possible |
| Bremen | 3.5 (4.2) | 275 (407) | 91 (134) | over 60 (44) | 19 km² | 12 % | permit needed | possible |
| Lower Saxony | 3.4 (4.2) | 260 (402) | 86 (133) | over 60 (45) | 1,111 km² | 3 % | free in village and mixed areas and outside of towns | only in the windiest open places |
| North Rhine-Westphalia | 3.4 (3.8) | 242 (331) | 80 (109) | over 60 (59) | 173 km² | 0 % | permit needed in residential and mixed areas | only in the windiest open places |
| Rhineland-Palatinate | 3.1 (3.8) | 195 (322) | 64 (106) | over 60 (over 60) | 102 km² | 0 % | permit needed | only in the windiest open places |
| Hamburg | 3.1 (3.8) | 191 (334) | 63 (110) | over 60 (58) | 0 km² | 3 % | free, not in pure residential areas | only in the windiest open places |
| Saxony | 3.0 (3.6) | 185 (285) | 61 (94) | over 60 (over 60) | 98 km² | 1 % | free, not in pure residential areas | only in the windiest open places |
| Brandenburg | 3.0 (3.7) | 187 (304) | 62 (100) | over 60 (over 60) | 1 km² | 0 % | free, not in pure residential areas | only in the windiest open places |
| Saxony-Anhalt | 3.0 (3.3) | 181 (237) | 60 (78) | over 60 (over 60) | 2 km² | 0 % | permit needed | not recommended |
| Thuringia | 3.0 (3.5) | 174 (267) | 58 (88) | over 60 (over 60) | 52 km² | 0 % | free, not in pure residential areas | only in the windiest open places |
| Hesse | 3.0 (3.6) | 170 (279) | 56 (92) | over 60 (over 60) | 102 km² | 0 % | free, not in pure residential areas | only in the windiest open places |
| Saarland | 2.9 (3.5) | 162 (259) | 53 (85) | over 60 (over 60) | 0 km² | 0 % | free up to 15 m | not recommended |
| Bavaria | 2.6 (3.2) | 113 (206) | 37 (68) | never (over 60) | 70 km² | 8 % | free up to 15 m | not recommended |
| Baden-Wuerttemberg | 2.6 (3.3) | 112 (216) | 37 (71) | never (over 60) | 22 km² | 8 % | free | not recommended |
| Berlin | 2.4 (3.0) | 82 (178) | 27 (59) | never (over 60) | 0 km² | 0 % | free, not in pure residential areas | not recommended |

The building rules are a short form of [rules.md](../rules.md), which names the laws and what is not verified. Ask the building office in writing.

## Regions where the machine may stand

| Region | State | Wind m/s | Gain kWh | Saves EUR | Payback years | Building rule, short form | Verdict |
|---|---|---:|---:|---:|---:|---|---|
| Fehmarn | Schleswig-Holstein | 5.3 (6.4) | 620 (785) | 205 (259) | 27 (20) | free outside of towns, up to 15 m | recommended |
| North Frisian mainland | Schleswig-Holstein | 4.8 (5.0) | 518 (564) | 171 (186) | 33 (30) | free outside of towns, up to 15 m | recommended |
| Schleswig-Flensburg | Schleswig-Holstein | 4.7 (4.9) | 500 (538) | 165 (178) | 34 (31) | free outside of towns, up to 15 m | recommended |
| Dithmarschen | Schleswig-Holstein | 4.5 (4.7) | 459 (515) | 151 (170) | 38 (33) | free outside of towns, up to 15 m | possible, recommended in the windiest places |
| Rügen and Hiddensee | Mecklenburg-Western Pomerania | 4.5 (5.2) | 458 (598) | 151 (197) | 38 (28) | permit needed in residential and mixed areas | possible, recommended in the windiest places |
| Aurich, Wittmund, Friesland, Emden | Lower Saxony | 4.4 (4.9) | 443 (539) | 146 (178) | 40 (31) | free in village and mixed areas and outside of towns | possible, recommended in the windiest places |
| Leer district | Lower Saxony | 4.4 (4.8) | 439 (520) | 145 (172) | 40 (33) | free in village and mixed areas and outside of towns | possible, recommended in the windiest places |
| Rendsburg-Eckernförde with Kiel | Schleswig-Holstein | 4.3 (4.6) | 428 (489) | 141 (161) | 42 (35) | free outside of towns, up to 15 m | possible, recommended in the windiest places |
| Cuxhaven | Lower Saxony | 4.2 (4.4) | 403 (443) | 133 (146) | 45 (40) | free in village and mixed areas and outside of towns | possible |
| Ammerland and Wesermarsch | Lower Saxony | 4.2 (4.3) | 400 (427) | 132 (141) | 46 (42) | free in village and mixed areas and outside of towns | possible |
| Plön and East Holstein | Schleswig-Holstein | 4.1 (4.6) | 387 (479) | 128 (158) | 48 (36) | free outside of towns, up to 15 m | possible, recommended in the windiest places |
| Steinburg and Pinneberg | Schleswig-Holstein | 4.1 (4.3) | 383 (437) | 126 (144) | 48 (41) | free outside of towns, up to 15 m | possible |
| Stralsund and Darß | Mecklenburg-Western Pomerania | 4.1 (4.6) | 380 (491) | 125 (162) | 49 (35) | permit needed in residential and mixed areas | possible, recommended in the windiest places |
| Stade and the lower Elbe | Lower Saxony | 4.0 (4.3) | 364 (423) | 120 (140) | 51 (42) | free in village and mixed areas and outside of towns | possible |
| Greifswald and Usedom | Mecklenburg-Western Pomerania | 4.0 (4.3) | 364 (421) | 120 (139) | 52 (43) | permit needed in residential and mixed areas | possible |
| Emsland and Bentheim | Lower Saxony | 3.9 (4.2) | 344 (407) | 113 (134) | 56 (45) | free in village and mixed areas and outside of towns | possible |
| Cloppenburg and Vechta | Lower Saxony | 3.9 (4.2) | 343 (402) | 113 (133) | 56 (45) | free in village and mixed areas and outside of towns | possible |
| Coast from Wismar to Rostock | Mecklenburg-Western Pomerania | 3.9 (4.1) | 339 (386) | 112 (128) | 57 (48) | permit needed in residential and mixed areas | possible |
| Uckermark | Brandenburg | 3.8 (4.1) | 323 (378) | 107 (125) | over 60 (49) | free, not in pure residential areas | possible |
| Rhön | Bavaria | 3.8 (4.6) | 305 (463) | 101 (153) | over 60 (38) | free up to 15 m | possible, recommended in the windiest places |
| Sauerland | North Rhine-Westphalia | 3.7 (4.4) | 298 (422) | 98 (139) | over 60 (42) | permit needed in residential and mixed areas | possible |
| Eifel | Rhineland-Palatinate | 3.7 (4.3) | 290 (416) | 96 (137) | over 60 (43) | permit needed | possible |
| Mecklenburg Lake District | Mecklenburg-Western Pomerania | 3.7 (4.0) | 301 (371) | 99 (122) | over 60 (50) | permit needed in residential and mixed areas | possible |
| Münsterland | North Rhine-Westphalia | 3.6 (3.9) | 288 (342) | 95 (113) | over 60 (56) | permit needed in residential and mixed areas | possible |
| Westerwald | Rhineland-Palatinate | 3.6 (4.2) | 272 (381) | 90 (126) | over 60 (48) | permit needed | possible |
| Ore Mountains | Saxony | 3.6 (4.3) | 265 (403) | 87 (133) | over 60 (45) | free, not in pure residential areas | possible |
| Hunsrück | Rhineland-Palatinate | 3.5 (4.0) | 263 (359) | 87 (118) | over 60 (53) | permit needed | possible |
| Lower Rhine | North Rhine-Westphalia | 3.5 (3.8) | 262 (333) | 87 (110) | over 60 (58) | permit needed in residential and mixed areas | only in the windiest open places |
| Vogelsberg | Hesse | 3.4 (4.0) | 247 (349) | 82 (115) | over 60 (54) | free, not in pure residential areas | only in the windiest open places |
| Soest Börde and Paderborn | North Rhine-Westphalia | 3.4 (3.7) | 245 (309) | 81 (102) | over 60 (over 60) | permit needed in residential and mixed areas | only in the windiest open places |
| Bavarian Forest | Bavaria | 3.2 (3.8) | 199 (308) | 66 (102) | over 60 (over 60) | free up to 15 m | only in the windiest open places |
| Altmark | Saxony-Anhalt | 3.2 (3.4) | 210 (255) | 69 (84) | over 60 (over 60) | permit needed | not recommended |
| Hannover and Hildesheim | Lower Saxony | 3.2 (3.5) | 209 (261) | 69 (86) | over 60 (over 60) | free in village and mixed areas and outside of towns | not recommended |
| Swabian Jura | Baden-Wuerttemberg | 3.1 (3.9) | 186 (321) | 61 (106) | over 60 (over 60) | free | only in the windiest open places |
| Magdeburger Börde | Saxony-Anhalt | 3.1 (3.3) | 195 (231) | 64 (76) | over 60 (over 60) | permit needed | not recommended |
| Upper Lusatia | Saxony | 3.1 (3.6) | 189 (281) | 63 (93) | over 60 (over 60) | free, not in pure residential areas | only in the windiest open places |
| Thuringian Basin | Thuringia | 3.0 (3.3) | 171 (224) | 57 (74) | over 60 (over 60) | free, not in pure residential areas | not recommended |
| Leipzig lowland | Saxony | 2.9 (3.2) | 165 (217) | 54 (72) | over 60 (over 60) | free, not in pure residential areas | not recommended |
| Saarland | Saarland | 2.9 (3.5) | 162 (259) | 53 (85) | over 60 (over 60) | free up to 15 m | not recommended |
| Alpine foreland | Bavaria | 2.7 (3.2) | 120 (206) | 39 (68) | never (over 60) | free up to 15 m | not recommended |
| Fläming | Brandenburg | 2.6 (3.2) | 118 (209) | 39 (69) | never (over 60) | free, not in pure residential areas | not recommended |
| Franconian Basin | Bavaria | 2.6 (3.0) | 114 (178) | 38 (59) | never (over 60) | free up to 15 m | not recommended |
| Munich and the Danube lowland | Bavaria | 2.5 (2.8) | 94 (133) | 31 (44) | never (never) | free up to 15 m | not recommended |
| Upper Rhine valley | Baden-Wuerttemberg | 2.5 (2.9) | 95 (157) | 31 (52) | never (never) | free | not recommended |

Hill regions count only the higher part: Eifel, Hunsrück, Westerwald, Vogelsberg above 400 m, Sauerland above 450 m, Rhön, Ore Mountains, Bavarian Forest above 500 m, Swabian Jura above 650 m, Fläming above 80 m, all below 800 m. The regions follow the borders of districts, so they are not exactly the natural landscapes. Coastal districts count without the first 5 km at the North Sea.

## Windy land beyond the storm limit

The machine is calculated for gusts of 45 m/s. For open land at 8.5 m the building code expects 42.6 m/s inland in wind zone 4, 44.5 m/s at the coast and 47.6 m/s on the North Sea islands `[CALC]`. Above 800 m it raises the load, above 1,100 m it gives no number.

| Region | State | Wind m/s | Gain kWh | Saves EUR | Payback years | Verdict |
|---|---|---:|---:|---:|---:|---|
| North Sea islands | Schleswig-Holstein | 7.0 (7.3) | 860 (890) | 284 (294) | 18 (18) | storm limit, not recommended |
| North Sea shore, first 5 km | Schleswig-Holstein | 5.6 (6.8) | 675 (837) | 223 (276) | 24 (19) | good wind, only with the stronger mast |
| Low mountain tops above 800 m | Baden-Wuerttemberg | 3.8 (4.7) | 292 (468) | 96 (155) | over 60 (37) | storm limit, not recommended |

The stronger mast is described in [structure.md](../calculations/structure.md), section Coast and islands. Its extra cost is not in these numbers. The width of 5 km is our own choice: inside of it two stations measured more than the limit, farther inland none did.

| Largest gust in 20 to 30 years, at 8.5 m | Stations | Over the limit |
|---|---:|---:|
| North Sea islands | 6 | 1 |
| North Sea shore, first 5 km | 4 | 2 |
| rest of wind zone 4 | 7 | 0 |
| above 800 m | 15 | 5 |
| all other places | 181 | 1 |

## Check: map against measuring stations in the same regions

Mean wind at 8.5 m over open land in m/s. All stations are in [stations.csv](stations.csv).

| Region | Stations | Measured | Map at the same places | Map minus measured |
|---|---:|---:|---:|---:|
| Fehmarn | 1 | 6.1 | 6.0 | -0.1 |
| North Frisian mainland | 1 | 4.7 | 4.7 | +0.0 |
| Schleswig-Flensburg | 4 | 4.2 | 4.3 | +0.1 |
| Rügen and Hiddensee | 2 | 5.0 | 5.2 | +0.2 |
| Aurich, Wittmund, Friesland, Emden | 2 | 4.2 | 4.4 | +0.2 |
| Rendsburg-Eckernförde with Kiel | 2 | 3.9 | 3.9 | +0.0 |
| Cuxhaven | 1 | 4.6 | 4.6 | +0.0 |
| Ammerland and Wesermarsch | 1 | 4.2 | 4.2 | +0.0 |
| Plön and East Holstein | 3 | 4.3 | 4.8 | +0.5 |
| Steinburg and Pinneberg | 2 | 3.1 | 4.0 | +0.9 |
| Stralsund and Darß | 2 | 4.8 | 4.7 | -0.1 |
| Stade and the lower Elbe | 1 | 4.7 | 4.3 | -0.4 |
| Greifswald and Usedom | 3 | 4.6 | 4.2 | -0.4 |
| Emsland and Bentheim | 3 | 3.0 | 3.4 | +0.4 |
| Cloppenburg and Vechta | 1 | 3.9 | 4.3 | +0.4 |
| Coast from Wismar to Rostock | 5 | 4.5 | 4.1 | -0.4 |
| Uckermark | 2 | 3.8 | 3.8 | +0.0 |
| Sauerland | 2 | 4.4 | 4.2 | -0.2 |
| Eifel | 3 | 3.6 | 4.1 | +0.5 |
| Mecklenburg Lake District | 4 | 3.7 | 3.6 | -0.1 |
| Münsterland | 2 | 3.2 | 3.7 | +0.5 |
| Westerwald | 1 | 3.4 | 3.4 | +0.0 |
| Ore Mountains | 1 | 2.8 | 3.8 | +1.0 |
| Hunsrück | 2 | 4.0 | 3.8 | -0.2 |
| Lower Rhine | 1 | 2.7 | 3.7 | +1.0 |
| Vogelsberg | 2 | 4.2 | 4.2 | +0.0 |
| Soest Börde and Paderborn | 3 | 3.6 | 3.4 | -0.2 |
| Bavarian Forest | 1 | 1.9 | 2.7 | +0.8 |
| Altmark | 2 | 3.0 | 2.9 | -0.1 |
| Hannover and Hildesheim | 3 | 3.5 | 3.1 | -0.4 |
| Swabian Jura | 2 | 3.4 | 4.0 | +0.6 |
| Magdeburger Börde | 2 | 3.3 | 3.1 | -0.2 |
| Upper Lusatia | 3 | 3.0 | 3.2 | +0.2 |
| Thuringian Basin | 2 | 3.7 | 2.9 | -0.8 |
| Leipzig lowland | 1 | 3.4 | 2.9 | -0.5 |
| Saarland | 4 | 4.0 | 3.6 | -0.4 |
| Alpine foreland | 9 | 2.4 | 2.8 | +0.4 |
| Fläming | 3 | 3.1 | 3.0 | -0.1 |
| Franconian Basin | 5 | 2.8 | 2.7 | -0.1 |
| Munich and the Danube lowland | 4 | 2.6 | 2.4 | -0.2 |
| Upper Rhine valley | 5 | 2.9 | 2.4 | -0.5 |
| North Sea islands | 5 | 7.2 | 6.9 | -0.3 |
| North Sea shore, first 5 km | 4 | 5.6 | 5.7 | +0.1 |
| Low mountain tops above 800 m | 10 | 5.7 | 5.3 | -0.4 |

Two things stand out. Stations in towns or valleys measure less than open land nearby, for example in the Ore Mountains and at the Lower Rhine. Stations on hilltops or right at the coast measure more.
