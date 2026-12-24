# Parts list: wind generator, version 2

Prices of 2026-12-24 in EUR with VAT, for buyers in Germany. The Anker battery and the solar modules are not in this list; they are stage 1 in the [parts list of version 1](../../Magnetic-Generator/13-Bill-of-Materials/bom-anker.md).

**Nothing has been built or tested. Order nothing for the generator before tests W1 to W3 are passed.**

Price source: *shop page* = page opened, *price comparison* = comparison page opened, *search result* = seen in a search result only, **ESTIMATE** = not looked up.

## Totals

| Group | EUR |
|---|---:|
| 1 Generator | 785 |
| 2 Rotor blades | 495 |
| 3 Head, tail and yaw | 490 |
| 4 Mast | 893 |
| 5 Electrical | 1,567 |
| 6 Fasteners and delivery | 410 |
| **All parts** | **4,640** |

2,906 EUR of this are ESTIMATE. Not included: permit, foundations by a company, your own work, an electrician if you need one.

## Does it pay back? `[SIM]`

At 0.33 EUR per kWh, 30 EUR a year for spare parts, ESTIMATE:

| Mean wind at the hub | The house gains | Saves in a year | Pays back after |
|---:|---:|---:|---:|
| 3.0 m/s | 160 kWh | 53 EUR | more than 60 years |
| 3.5 m/s | 262 kWh | 86 EUR | more than 60 years |
| 4.0 m/s | 369 kWh | 122 EUR | 51 years |
| 4.5 m/s | 474 kWh | 156 EUR | 37 years |
| 5.0 m/s | 572 kWh | 189 EUR | 29 years |
| 5.5 m/s | 659 kWh | 217 EUR | 25 years |
| 6.0 m/s | 734 kWh | 242 EUR | 22 years |

**Honest advice:** as a pure investment, wind on a small mast is weak. It makes sense on open, windy land, for people who enjoy building, and because it brings energy in winter and at night when the sun does not.

## 1 Generator

| Ref | Part | Maker, article | Size | Qty | Unit | Total | Price source | Alternative, note |
|---|---|---|---|---:|---:|---:|---|---|
| MAG | [Block magnet N40, nickel plated, magnetized through the 10 mm](https://www.supermagnete.de/block-magnets-neodymium/block-magnet-46mm-30mm-10mm_Q-46-30-10-N) | supermagnete Q-46-30-10-N | 46 x 30 x 10 mm | 34 | 7.95 | 270.30 | search result | cheaper per piece in larger numbers; 32 needed, 2 spare. Holds up to 80 C |
| DISC | Steel disc with holes, laser cut | S235, drawing of the project | 300 x 8 mm, 4.2 kg each | 2 | 50.00 | 100.00 | **ESTIMATE** | Any laser cutting shop near you; Send drawings/ to the shop and get a quote. Galvanize or paint before the magnets go on. Only the front disc has the four jack holes |
| HUBP | Hub plates for blades, laser cut | S235, drawing of the project | star with 3 arms, 6 mm, 1.6 kg each | 2 | 28.00 | 56.00 | **ESTIMATE** | Order together with the discs |
| WIRE | [Enameled copper wire, grade 2, class 180 or better](https://www.ebay.de/str/schneitecshop) | 1.0 mm | about 3 kg | 3 | 41.21 | 123.63 | **ESTIMATE** | Any wire 0.95 mm grade 2, class 180 or better. Brocott UK sells 0.95 mm on 2 kg spools, but the class is not stated and customs are added; 40 turns of 4 wires side by side, 12 coils |
| RESIN | [Epoxy potting compound, black, 2 parts](https://de.rs-online.com/web/p/vergussmasse/2600913) | RS PRO 260-0913 | 1 kg | 3 | 37.87 | 113.61 | search result only | HP-Textiles E120WSM, heat resistant to 150 C by the maker, from 18.90 (search result only), data sheet with Tg not found. Vinyl ester resin such as Atlac 430, no shop price found; about 2.2 kg; must stay hard at 100 C |
| GLASS | Glass cloth and quartz powder for the casting, magnet glue | any |  | 1 | 40.00 | 40.00 | **ESTIMATE** | The glue must be made for steel and stay strong at 80 C |
| NTC | [Temperature sensor NTC 100 kohm, 1 %](https://www.reichelt.de/de/de/shop/suche/ntc%20100k) | NTC 100K 1,0 | 2.5 mm bead, 56 mm long | 3 | 4.19 | 12.57 | shop page | Analog Technologies ATH100KR8B3950K, about 5.10 without VAT at DigiKey (search result only); 2 in the stator, 1 spare. -40 to 250 C. The shop does not state the B value. For B 3950 K take the alternative or change the table in the controller |
| HUB | Trailer wheel hub with bearings and stub axle, 4 x 100 | for 750 kg trailers | stub axle 40 x 40 x 270 mm | 1 | 69.00 | 69.00 | search result | Stema ET4504200, 86.00 (shop page), without axle; Measure it before anything is cut |

## 2 Rotor blades

| Ref | Part | Maker, article | Size | Qty | Unit | Total | Price source | Alternative, note |
|---|---|---|---|---:|---:|---:|---|---|
| ASA | [ASA filament](https://preisvergleich.heise.de/?fs=ASA+filament+1kg) | Polymaker PolyLite ASA black, PM70195 | 1.75 mm, 1 kg | 6 | 24.95 | 149.70 | price comparison | AzureFilm ASA 17.49, Sunlu 19.90, Bambu Lab 24.90 (all price comparison); 5.3 kg by the slicing estimate of print/README.md, plus failed prints. ESTIMATE |
| CF20 | Carbon tubes for the blades, roll wrapped: 30x27, 25x22, 20x17, 15x12 mm and 10 mm rod | for example Easy Composites, R&G | for 3 blades, 1 m pieces | 3 | 95.00 | 285.00 | **ESTIMATE** | Per blade. Lengths: guide/README.md, step 5 |
| TAPE | Polyurethane tape for the leading edge | 3M polyurethane protective tape, 8671 or same type | 50 mm x 5 m | 1 | 35.00 | 35.00 | **ESTIMATE** | 3M W8607 is made for wind blades, but only sold as 254 mm x 33 m rolls (about 1,850 GBP, search result only); Check that it sticks on ASA |
| GLUE | Epoxy glue for tubes and blade segments | any structural epoxy | about 300 g | 1 | 25.00 | 25.00 | **ESTIMATE** |  |

## 3 Head, tail and yaw

| Ref | Part | Maker, article | Size | Qty | Unit | Total | Price source | Alternative, note |
|---|---|---|---|---:|---:|---:|---|---|
| HEAD | Laser cut and bent steel plates: frame, hinge bracket, stator plate, two tail plates, clamp bars | S235, drawing of the project | 6 and 8 mm, about 23 kg | 1 | 290.00 | 290.00 | **ESTIMATE** | Frame and hinge bracket are bent. Order together with the discs. Without a bending shop: flat plates and steel angles, see calculations/structure.md |
| YAW | Yaw bearing: two slide bushes, washer, pipe clamp 76.1 mm, steel ring | printed from filament for plain bearings (iglidur type) or turned from POM-C; clamp DIN 3567 | for tube 76.1 mm | 1 | 65.00 | 65.00 | **ESTIMATE** | Filament 56 g, sold by the spool |
| TAIL | Tail: boom, vane, two angles, U-bolts, hinge bolt M20, stop bolts M16, two rubber buffers | aluminum tube 60 x 3 EN AW-6082 T6, 1.7 m; aluminum composite 3 mm 0.5 x 1.0 m; angles 25 x 25 x 3 |  | 1 | 135.00 | 135.00 | **ESTIMATE** | Rubber buffers 70 x 60 mm, M12, hard rubber with at least 400 N/mm each |

## 4 Mast

| Ref | Part | Maker, article | Size | Qty | Unit | Total | Price source | Alternative, note |
|---|---|---|---|---:|---:|---:|---|---|
| TUBE6 | [Steel tube for the mast, upper part](https://moris.eu/en/product/2004509/welded-tube-76-1x3-6-s235jrh-l-6-m) | S235, 76.1 x 3.6 mm, 6 m | 6 m | 1 | 75.00 | 75.00 | **ESTIMATE** | Page seen, price not read. Hot-dip galvanized, or zinc paint inside and outside |
| TUBE3 | Steel tube for the mast, lower part | S235, 76.1 x 3.6 mm, 3 m | 3 m, cut to 2.55 m | 1 | 40.00 | 40.00 | **ESTIMATE** |  |
| JOINT | Joint of the two mast tubes: outer tube with 4 bolts M12 | S235, 88.9 x 5 mm | 800 mm | 1 | 35.00 | 35.00 | **ESTIMATE** | 1.4 mm of thin sheet in the gap |
| CLMP | Pipe clamps for the ropes, crossed | DIN 3567, 76.1 mm | 2 pairs | 1 | 40.00 | 40.00 | **ESTIMATE** | At a height of 7.15 m |
| BASE | Tilting foot: two steel angles 100 x 100 x 10, hinge bolt M16, concrete block | S235 | for tube 76.1 mm | 1 | 65.00 | 65.00 | **ESTIMATE** |  |
| ROPE | Wire rope 8 mm galvanized, 40 m, with 32 clips and 8 thimbles | 6x7 or 6x19, 1,770 N/mm2 | 8 mm | 1 | 110.00 | 110.00 | **ESTIMATE** | 4 ropes of about 8.6 m, four clips at each end, 6 N m (EN 13411-5 as makers of clips state it) |
| TURN | Turnbuckles M16, eye and eye, galvanized | DIN 1480 | M16 | 4 | 14.00 | 56.00 | **ESTIMATE** |  |
| SHCK | Shackles 12 mm, galvanized | any with stated load | 12 mm | 8 | 3.50 | 28.00 | **ESTIMATE** |  |
| ANCH | Concrete anchor block with anchor rod and eye | ready-mix concrete, rod M16 hot-dip galvanized | 0.7 x 0.7 x 0.6 m, about 700 kg | 4 | 58.00 | 232.00 | **ESTIMATE** | Earth screw with tested values (dede): 1.25 kN at 60 cm, 1.75 kN at 80 cm, 2.25 kN at 100 cm pull along the axis in half-solid loam. https://www.dede-industrieausstattung.de/en/building-supplies/earth-screws-1475-33239.html , price not seen; About 0.3 m3 each. Ready mix from the yard, cast by yourself |
| GIN | Gin pole to raise the mast: scaffold tube, two side ropes, lifting rope, pulley for 3 kN | 48.3 x 3.2 mm | 4 m | 1 | 75.00 | 75.00 | **ESTIMATE** | Borrow the tube from a scaffold builder; How it is set up: guide/README.md, step 7 |
| WINCH | [Hand winch](https://preisvergleich.heise.de/?fs=handseilwinde+500kg) | Einhell TC-WI 500, 2260160 | 500 kg | 1 | 25.49 | 25.49 | price comparison | Einhell lever hoist TC-LW 1000, 28.55 (price comparison); The rope pulls with up to 2.7 kN. Check that the winch holds the load by itself and is allowed for lowering |
| HOIST | Hand chain hoist 1 t, for the pull test of the anchors | any with CE mark | 1 t | 1 | 56.95 | 56.95 | search result only | Borrow it; Test W10 needs 6.6 kN |
| SCALE | [Digital crane scale 1,000 kg](https://www.ebay.de/itm/165162792436) | any | 1,000 kg | 1 | 54.99 | 54.99 | search result only | PCE-CS 1T, 148.75 at Buerklin (search result only); For the anchors, the ropes and the weight of the tail |

## 5 Electrical

| Ref | Part | Maker, article | Size | Qty | Unit | Total | Price source | Alternative, note |
|---|---|---|---|---:|---:|---:|---|---|
| K2 | [Brake contactor, 2 contacts closed without power, 25 A, coil 24 V DC](https://www.buerklin.com/en/p/finder/contactors/22-34-0-024-4620/34G1655) | Finder 22.34.0.024.4620 | DIN rail | 2 | 36.54 | 73.08 | search result only | ABB ESB25-04N-01, 53.25, coil 4 W; The two contacts that are closed without power are used, both contactors in parallel. **Not the type 4640 with the Auto-On-Off lever: in the position ON there is no brake.** Up to 85 A flow for a fraction of a second when the brake closes |
| K3 | [Small relay, 2 changeover contacts 8 A, coil 24 V DC](https://preisvergleich.heise.de/?fs=40.52.9.012.0000) | Finder 40.52.9.024.0000 | plug-in, 5 mm pitch | 1 | 3.70 | 3.70 | price comparison | Finder 40.52.7.012.0000, sensitive coil, 3.65 (price comparison) |
| K3S | [Socket for K3, screw terminals, DIN rail](https://preisvergleich.heise.de/?fs=finder+95.05) | Finder 95.05 | DIN rail | 1 | 2.53 | 2.53 | price comparison | Holding clip 095.01.0, 0.64 at reichelt |
| D2 | [Dual Schottky diode, screw mounting, isolated](https://www.buerklin.com/en/p/littelfuse/schottky-diodes/dss2x61-01a/74P1492) | Littelfuse/IXYS DSS2x61-01A | 100 V, 2 x 60 A, SOT-227 | 1 | 29.02 | 29.02 | search result only | Two diodes STPS60H100C (100 V, 2 x 30 A, TO-220) with insulating kit on a heat sink, no price seen; Forward voltage 0.74 V typical, DigiKey states 0.91 V at 60 A. At 20 A that is still about 10 to 14 W of heat. **Delivery 18 weeks** at Buerklin, out of stock at DigiKey (search result only). Not clear if the price is with VAT |
| D1 | [Three-phase bridge, screw mounting](https://www.reichelt.de/de/de/shop/produkt/3-phasen-brueckengleichrichter_1600_v_35_a_5_anschluesse-217211) | 36MT160, as in version 1 | 1,600 V, 60 A | 1 | 11.50 | 11.50 | shop page | Vishay VS-60MT160KPBF, 68.84 (search result); At most 12 A flow |
| HS | Aluminum plate for bridge, diode, trip resistor and thyristor | any | about 300 x 200 x 5 mm | 1 | 20.00 | 20.00 | **ESTIMATE** | On the inner wall of the steel cabinet. The dump load does not sit here |
| RD | [Dump load: 2 wire-wound tube resistors 5 ohm, 300 W, in parallel, 2.5 ohm](https://www.digikey.de/en/products/detail/ohmite/C300K5R0E/1124876) | Ohmite C300K5R0E | 300 W each in free air | 2 | 57.61 | 115.22 | search result only | WIDAP WD300 5R0, 46.52 with VAT at Buerklin, not in stock (search result only); 318 W at 28.2 V, 159 W each [CALC]. Up to about 300 C hot. 48.41 without VAT, 57.61 with 19 % |
| CAGE | Cage of perforated steel for the dump load, with stone or steel plate behind it | any | about 400 x 300 x 200 mm | 1 | 35.00 | 35.00 | **ESTIMATE** | Outside, at least 50 cm from anything that burns |
| SSR | [Solid state relay for DC, with heat sink](https://preisvergleich.heise.de/?fs=SSR-40DD) | Heschen SSR-40DD | 24 to 220 V DC, 40 A, input 4 to 32 V DC | 1 | 14.69 | 14.69 | price comparison | Crydom D1D40, 100 V DC, 40 A, MOSFET, 122.53 plus VAT at Buerklin (search result only); Cheap relays can fail closed, then the dump load drains the battery. A fuse and the battery management must cover this |
| BAT | LiFePO4 battery 25.6 V 50 Ah with management | LiTime 24 V 50 Ah with low temperature protection | 220 x 330 x 172 mm, 14 kg | 1 | 299.99 | 299.99 | price comparison | Ective LC 50L BT 24V, 305.28; Victron Lithium SuperPack 25,6/50, 787.96 (shop page); Read the data sheet first: the management must not disconnect below 29.5 V |
| CONV | [Isolated converter 24 V to 24 V, 12 A, adjustable input cut-off](https://preisvergleich.heise.de/?fs=victron+orion-tr+smart+24%2F24-12) | Victron Orion-Tr Smart 24/24-12A, ORI242428120 | 131 x 187 x 71 mm | 1 | 122.57 | 122.57 | price comparison | Orion-Tr 24/24-12A without Bluetooth, ORI242428110, 96.95 (price comparison): opens only at 14 V, needs the remote input; 154.76 at Offgridtec (shop page), 4 to 7 days. Data sheet: input 16 to 35 V, off at 14 V, output 18 to 30 V adjustable, 12 A at 40 C, 15 A for 10 s, **30 A into a short circuit**, 89 % efficiency, below 80 mA without load, isolation 200 V DC. No adjustable current limit found. The input cut-off is set by phone. The solar input of the Anker may pull it into its current limit: test on the bench |
| U5 | [DC/DC converter for a steady 24 V: controller, relays, lamp](https://www.buerklin.com/en/p/mean-well/dc-dc-converters/ddr-15g-24/62C2204) | MEAN WELL DDR-15G-24 | 9 to 36 V in, 24 V 0.63 A out, DIN rail | 1 | 20.58 | 20.58 | search result only | 31.52 at RS (search result only); Works down to -40 C |
| U6 | Small mains supply that keeps the buffer battery from running empty in long calms | MEAN WELL HDR-30-24 | 24 V 1.5 A, adjustable 21.6 to 29 V | 1 | 24.13 | 24.13 | search result only | 22.40 at RS (search result only); Set it to 26.0 V before you connect it |
| F1 | [MIDI fuse 40 A, 58 V DC](https://preisvergleich.heise.de/?fs=victron+midi+sicherung+40A) | Victron CIP133040010 | MIDI | 2 | 10.86 | 21.72 | price comparison | Victron MEGA 40 A 80 V, 5 pieces, 33.27 with 0 % VAT (price comparison); 1 spare. Close to the plus pole of the battery |
| XF1 | [Fuse holder MIDI, 58 V DC](https://preisvergleich.heise.de/?fs=MIDI+sicherungshalter) | Victron CIP000050001 | 1 fuse, up to 200 A | 1 | 7.70 | 7.70 | price comparison |  |
| F234 | Fuses F2 (2 A), F3 (10 A slow) and F4 (3 A) with holders and spares | any, 58 V DC or more |  | 1 | 28.00 | 28.00 | **ESTIMATE** | F3 protects the trip resistor. Check the DC voltage of each fuse |
| K1 | [Small controller 12/24 V, analog inputs, relays](https://preisvergleich.heise.de/?fs=6ED1052-1MD08-0BA2) | Siemens LOGO! 12/24RCE, 6ED1052-1MD08-0BA2 | 72 x 90 x 60 mm | 1 | 145.00 | 145.00 | price comparison | Used LOGO! 8; 17 offers |
| TRIP | Parts of trip board and measuring: thyristors, TL431, resistors, capacitors, 1 ohm 100 W, optocoupler, diode D8 | see electronics/netlist.csv | about 40 small parts and a circuit board | 1 | 75.00 | 75.00 | **ESTIMATE** | All values are in the netlist |
| S1H1 | Push button and lamp for the house | any, 24 V | 1 NC + 1 NO, LED 24 V | 1 | 22.00 | 22.00 | **ESTIMATE** | The button opens the brake after a stop |
| BOX | [Steel cabinet with mounting plate](https://www.ebay.de/p/1677759522) | 400 x 300 x 150 mm, as in version 1 | 400 x 300 x 150 mm | 1 | 90.75 | 90.75 | search result | Rittal stainless steel CP 6536.010, 390.60 (price comparison); Protection class IP66 not stated on the page, check it |
| WDC | Underground cable, mast foot to house | NYY-J 3 x 10 mm2 | 25 m, sold by the meter | 25 | 6.00 | 150.00 | **ESTIMATE** | Rubber cable H07RN-F 2 x 10 mm2, about 10 per m, only seen as 500 m roll (search result only); 25 m. Black and blue carry the current, green-yellow must not |
| WAC | Rubber cable inside the mast | H07RN-F 4G4 mm2 | 12 m | 1 | 70.00 | 70.00 | **ESTIMATE** | 3G4 by the meter at elektro-wandelt, about 3.52 per m (search result only); 4 wires, because green-yellow must not carry a phase |
| WCTL | Shielded cables: 12 m for the two coil sensors in the mast, 25 m for control between box and house | LiYCY 4 x 0.5 mm2 and 7 x 0.75 mm2, outdoor sheath or in a pipe | 12 m and 25 m | 1 | 65.00 | 65.00 | **ESTIMATE** |  |
| SPD | Surge arrester DC, 60 V class | any | DIN rail | 1 | 40.00 | 40.00 | **ESTIMATE** | As in version 1 |
| EARTH | Earth rod with clamp and wire | any | 1.5 m | 1 | 35.00 | 35.00 | **ESTIMATE** | Stainless rod 1.5 m, 77.00 (price comparison); The electrician decides |
| SMALL | Terminals, cable glands, DIN rail, wires, labels | any |  | 1 | 45.00 | 45.00 | **ESTIMATE** |  |

## 6 Fasteners and delivery

| Ref | Part | Maker, article | Size | Qty | Unit | Total | Price source | Alternative, note |
|---|---|---|---|---:|---:|---:|---|---|
| BOLT | Bolts, threaded rods, lock nuts, washers, stainless or galvanized | steel class 8.8 or better, M5 to M16; wheel studs M12 x 1.5 x 150; threaded rod M16 for the blades; four rods M8 x 150 to open and close the generator |  | 1 | 125.00 | 125.00 | **ESTIMATE** | Stainless bolts are weaker: do not use them for blades, axle and tail |
| TURNED | Machined steel: three blade blocks, three square sleeves, distance sleeves and distance tubes | S355 and E355, drawings of the project |  | 1 | 135.00 | 135.00 | **ESTIMATE** | Make them yourself with saw, drill press and lathe; The four distance sleeves must be equal within 0.05 mm |
| PAINT | Zinc paint, blade paint, grease, thread lock | any |  | 1 | 40.00 | 40.00 | **ESTIMATE** | Filler and paint for the blades |
| SHIP | Shipping, about 14 shops |  |  | 1 | 110.00 | 110.00 | **ESTIMATE** |  |
