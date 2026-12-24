# Parts list: magnet generator with water drive

Made by `build_bom_generator.py` from the CAD model. Prices in EUR including VAT, seen on 2026-12-23 and 2026-12-24. Nothing was ordered.

This is stage 2 of the system: the generator that charges the Anker battery. The connection box, the motorized water valves and the cable to the house are in `bom-anker.md`, which also has the total. **Order nothing before the tests J1 to J4 and J12 are passed and the drop of your stream is measured.**

| Group | EUR |
|---|---:|
| 1 Magnets, rotor and stator | 228.71 |
| 2 Bearings, housing and fasteners | 251.30 |
| 3 Water drive | 335.00 |
| 4 Tools and consumables | 97.30 |
| Goods | 912.31 |
| Shipping, about 12 shops (ESTIMATE) | 95.00 |
| **Total** | **1007.31** |

Of the goods, 288.90 EUR are ESTIMATES and 236.86 EUR come from search results that must be rechecked. Every part of the CAD model is covered; the script stops if one is missing.

## 1 Magnets, rotor and stator

| Part | Maker, article | Needed | Buy | Unit | Total | Price basis | Alternative / note |
|---|---|---:|---:|---:|---:|---|---|
| [Disc magnet NdFeB 25 x 7 mm, N42](https://www.maqna.de/neodym-scheibenmagnet-25x7mm-vernickelt-grade-n42) | Maqna, SB-25x7-N42-N | 32 | 34 | 1.65 | 56.10 | shop page | supermagnete S-25-07-N, 2.84 EUR at 20+; 32 in the machine, 2 spare |
| [Steel disc 200 x 4 mm, hole 20 mm](https://www.mbs-systems.de/Stahlronde-mit-Innenloch-S235-Staerke-4mm-bis-O250mm-AD200mm-ID20mm) | Metallbau-Systems (MBS) | 2 | 2 | 9.45 | 18.90 | shop page | Laser cut from 07-CAD disc.dxf, minimum order 35.70 EUR: no drilling; drill with the printed jig |
| [Enameled copper wire 0.50 mm, grade 2](https://elosal.de/Kupferlackdraht-05mm-G2) | Dahren Sweden (elosal.de), DR-0500K | 12 | 1 | 51.17 | 51.17 | shop page | By the meter, 0.12 EUR/m; winding 24 x 10: 363 m with leads, 0.54 kg of copper in the coils [CALC]; about 555 m on 1 kg, enough for a few trial coils |
| NTC sensor 100 kohm, B 3950 K, bead up to 2.5 mm, with leads | - |  | 2 | 1.50 | 3.00 | ESTIMATE | embedded in the stator before potting, coils B2 and C2; the controller closes the water when a coil gets too hot |
| Shim rings 5 x 10 mm: 0.1, 0.2 and 0.5 mm, 10 of each | - |  | 1 | 7.00 | 7.00 | ESTIMATE | set the voltage and the air gap on the six spacer sleeves |
| [Sprocket 06B-1 Z20 used as flange hub](https://www.antriebstechnik.shop/Kettenrad-06B-1-Z-20-fuer-Taperbuchse-1008/STW-022709) | STW, STW-022709 | 2 | 2 | 6.02 | 12.04 | shop page | Turned hub from a local shop |
| [Taper bush 1008-12](https://www.antriebstechnik.shop/1008-12/STW-024776) | STW, STW-024776 | 2 | 2 | 4.70 | 9.40 | shop page | Any 1008 bush with 12 mm bore |
| [Precision shaft 12 h6, 500 mm](https://www.motedis.com/en/Precision-shaft-12-mm-h6-steel-hardened-and-ground) | Motedis, 12h6 | 1 | 1 | 8.42 | 8.42 | shop page | drima24 12100120000, cut to length; price is per meter; cut to 148 mm with an abrasive disc |
| Centering ring 12 / 20 x 4 mm | - | 2 | 2 | 6.00 | 12.00 | ESTIMATE | Turn from a bushing; no ready-made article found |
| [Spacer sleeve M5 x 25 mm, brass](https://www.buerklin.com/en/p/ettinger/spacer-bolts/005-55-253/17H1299) | Ettinger via Buerklin, 005.55.253 (Buerklin 17H1299) | 6 | 6 | 1.02 | 6.12 | search result, recheck | Motedis N0370, steel |
| Hex bolt M5 x 45 DIN 933 | - | 6 | 10 | 0.20 | 2.00 | ESTIMATE | any fastener shop |
| Dowel pins 4 x 8 and 4 x 40 | - | 4 | 1 | 5.00 | 5.00 | ESTIMATE |  |
| [Epoxy resin L + hardener GL 2, 930 g](https://www.r-g.de/en/art/104100AP/) | R&G, 1041001-AP |  | 1 | 25.35 | 25.35 | shop page | R&G 280 g kit, lower heat limit; magnets, coils, bearing sleeves |
| [Glass fabric 80 g/m2](https://www.r-g.de/en/art/190110) | R&G (Interglas), 1901101 |  | 1 | 5.72 | 5.72 | shop page | cover layer over the coils |
| [Polyimide tape 25 mm x 33 m](https://www.3djake.de/3djake/kapton-klebeband) | 3DJAKE |  | 1 | 6.49 | 6.49 | shop page |  |

## 2 Bearings, housing and fasteners

| Part | Maker, article | Needed | Buy | Unit | Total | Price basis | Alternative / note |
|---|---|---:|---:|---:|---:|---|---|
| [Ball bearing 6201-2Z (top) and 6201-2RSH (wet side)](https://www.agrolager.de/product_info.php?products_id=11060208) | SKF, 6201-2Z | 2 | 2 | 3.42 | 6.84 | shop page | ISB 6201-2RS, 1.92 EUR; order one of each; the 2RSH costs 3.40 EUR |
| Aluminum tube 35 x 1.5 mm, bearing seat | - | 2 | 1 | 6.00 | 6.00 | ESTIMATE | bore to 32 mm if needed; fit not verified |
| [Wave washer for the 32 mm bore](https://www.ebay.de/itm/123236965554) | eBay seller, EPL24 | 1 | 1 | 6.82 | 6.82 | search result, recheck | spring force not published, about 30 N wanted |
| [Set collar DIN 705 A 12, 10 pcs](https://www.schraubenhimmel.de/scheiben/stellringe-mit-gewindestiften-din-705/42518/din-705-verzinkt-form-a-12x22x12-stellringe-leichte-reihe-mit-gewindestift-din-553) | schraubenhimmel.de, 42518 | 2 | 1 | 8.58 | 8.58 | shop page | STW-019949 clamp collar, 3.18 EUR |
| Shim rings DIN 988 12 x 18: 1.0, 0.5, 0.2 and 0.1 mm | - | 2 | 1 | 6.00 | 6.00 | ESTIMATE | two 1.0 mm rings in the machine, the others set the air gap |
| [Threaded rod M5 x 1000, A2](https://www.normreich.de/1x-Gewindestange-M5x1000-DIN-976-Form-A-A2) | normreich, 0976A2-A050 | 6 | 1 | 1.51 | 1.51 | shop page | cut 6 x 101.5 mm |
| [Lock nut M5 DIN 985 A2, 100 pcs](https://www.schraubenhandel24.de/muttern/sicherungsmuttern/din-985/din-985-sicherungsmuttern-edelstahl-a2/din-985-sicherungsmuttern-edelstahl-a2-m5-100st) | schraubenhandel24.de | 30 | 1 | 1.50 | 1.50 | search result, recheck |  |
| [Washer M5 DIN 125 A2](https://www.normreich.de/1x-Unterlegscheibe-M5-O53-DIN-125-Form-A-A2) | normreich, 0125A2-A050 | 57 | 70 | 0.01 | 0.70 | shop page | sort by thickness for the air gap |
| Polycarbonate sheet 3 mm, clear, 300 x 300 mm | - | 13 | 1 | 12.00 | 12.00 | ESTIMATE | plattenzuschnitt24, 84.43 EUR/m2 (search result); drop test at 11 J before running above 300 rpm |
| [Heat-set inserts M3 x 5.7, 100 pcs](https://www.3djake.de/ruthex/gewindeeinsatz-m3-100-stueck) | ruthex | 4 | 1 | 8.99 | 8.99 | shop page |  |
| [Heat-set inserts M4 x 8.1, 50 pcs](https://www.3djake.de/ruthex/gewindeeinsatz-m4-50-stueck) | ruthex | 13 | 1 | 9.49 | 9.49 | shop page |  |
| Heat-set inserts M5 x 9.5 | - | 3 | 1 | 6.00 | 6.00 | ESTIMATE |  |
| M3 screws and nuts, A2, set | - | 52 | 1 | 9.00 | 9.00 | ESTIMATE |  |
| M4 screws, nuts and washers, A2, set | - | 97 | 1 | 14.00 | 14.00 | ESTIMATE |  |
| [M5 x 16 screws DIN 912 A2, 10 pcs](https://www.schraubenking.at/Zylinderschrauben) | schraubenking.at | 3 | 1 | 0.92 | 0.92 | search result, recheck |  |
| [Polycarbonate filament, 1 kg, for the two magnet cages](https://www.3djake.de/polymaker/polylite-pc-transparent) | Polymaker PolyLite |  | 1 | 34.99 | 34.99 | shop page | print the cages in ASA: up to 11 m of static drop and 35 C air only; cage_lower and cage_upper, about 230 g; stands free running at any time (05-Simulations/free_running.json) |
| [ASA filament, 1 kg](https://www.3djake.de/3djake/asa-schwarz) | 3DJAKE |  | 3 | 24.99 | 74.97 | shop page | Polymaker ASA; 2460 g in the parts plus 15 % waste [CALC from CAD] |
| [PETG filament, 1 kg](https://www.3djake.de/3djake/easypetg-schwarz) | 3DJAKE easyPETG |  | 1 | 24.99 | 24.99 | shop page | Extrudr PETG; 508 g in parts and tools plus 15 % waste [CALC from CAD] |
| Cable 4 x 2.5 mm2 from the generator to the connection box, sensor cable 4 x 0.25 mm2, glands M20 and M12, solder sleeves | - |  | 1 | 18.00 | 18.00 | ESTIMATE | three phases, fourth core not used; two NTC sensors |

## 3 Water drive

| Part | Maker, article | Needed | Buy | Unit | Total | Price basis | Alternative / note |
|---|---|---:|---:|---:|---:|---|---|
| [Tee 63 mm x 1 1/2 in female x 63 mm](https://dvs-beregnung.de/t-stueck-90grad-unidelta-mit-verstaerkungsring-aus-edelstahl-mit-gewindeabgang-ig-63-mm-x-1-1-2-zoll-x-63-mm-pn-16-klemm-fitting) | Unidelta, ZZ-JS77140-6315 |  | 1 | 22.00 | 22.00 | search result, recheck | for 50 mm pipe: Poliext 50 x 1 1/2 x 50, 11.25 EUR; first branch; the second branch is the pipe end |
| Pipe end adapter 63 mm x 1 1/2 in female | - |  | 1 | 10.00 | 10.00 | ESTIMATE |  |
| Reducer 1 1/2 in male to 1 in female | - |  | 2 | 4.00 | 8.00 | ESTIMATE |  |
| [Ball valve 1 in, full bore](https://www.quarzflex.de/Kugelhahn-IG-AG-1) | quarzflex, 11038 |  | 2 | 10.95 | 21.90 | shop page | any full-bore 1 in valve; one per nozzle; 1/2 in parts cost most of the head (04-Calculations/water_inlet.py) |
| Hose tail 1 in female x 25 mm | - |  | 2 | 3.50 | 7.00 | ESTIMATE |  |
| Hose tail G3/4 male x 25 mm | - |  | 2 | 3.50 | 7.00 | ESTIMATE |  |
| Reinforced hose 25 mm inside, by the meter | - |  | 2 | 5.00 | 10.00 | ESTIMATE |  |
| Hose clamps 25-40 mm, stainless | - |  | 4 | 1.00 | 4.00 | ESTIMATE |  |
| O-ring 12 x 2 NBR | - | 1 | 2 | 0.30 | 0.60 | ESTIMATE |  |
| [PE pipe 63 mm, 25 m](https://www.ebay.de/itm/276775605632) | Stabilo Sanitaer (eBay) |  | 1 | 199.50 | 199.50 | search result, recheck | 50 x 4.6 mm, 176.51 EUR (search result): 83 W instead of 102 W at 11 m of drop (05-Simulations/free_running.json); length depends on the site; a longer pipe loses more |
| Intake screen with 63 mm connection | - |  | 1 | 45.00 | 45.00 | ESTIMATE | depends on the site |

## 4 Tools and consumables

| Part | Maker, article | Needed | Buy | Unit | Total | Price basis | Alternative / note |
|---|---|---:|---:|---:|---:|---|---|
| Jack screws M6 x 80, full thread, DIN 933 | - |  | 3 | 0.60 | 1.80 | ESTIMATE | lower the upper rotor |
| Index pin 4 x 70 mm, aluminum or brass | - |  | 1 | 2.00 | 2.00 | ESTIMATE | CAD part index_pin |
| Reamer 4 H7 and drill 3.8 mm | - |  | 1 | 14.00 | 14.00 | ESTIMATE | dowel holes |
| Drills 3.0, 3.3, 3.4, 4.0, 4.5, 5.0, 5.5, 8 mm; taps M4 and M6 | - |  | 1 | 30.00 | 30.00 | ESTIMATE | only what you do not own |
| Thread locker, medium strength, 10 ml | - |  | 1 | 8.00 | 8.00 | ESTIMATE | 16 cage nuts, hub screws |
| Silicone, PTFE tape | - |  | 1 | 8.00 | 8.00 | ESTIMATE | casing flange, water threads |
| M6 x 60 bolt with nut and washers; screw M4 x 12, steel | - |  | 1 | 1.50 | 1.50 | ESTIMATE | coil former; magnet pusher |
| Aluminum straightedge 250 mm, plastic feeler gauge, two aluminum rods 300 mm | - |  | 1 | 20.00 | 20.00 | ESTIMATE | lower air gap; balancing |
| Plywood and wood for stand, cradle and wedges | - |  | 1 | 12.00 | 12.00 | ESTIMATE | stand at least 80 mm high |

Specifications and dimensions of every line are in `bom-generator.csv`.
