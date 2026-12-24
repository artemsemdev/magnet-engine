# Engineering audit, pass 5: final check of the Anker version

Date: 2026-12-24. Subject: energy model, water and generator, connection box, bench test, parts list and main documents of the version with the Anker SOLIX Solarbank 4 E5000 Pro. All my values are `[CALC]` or `[SIM]` from my own scripts. **Nothing was built or measured.** Generator files that other people were changing at the same time were only used for comparison. Line numbers are from 02:55.

## Verdict

**Stage 1 (Anker and four modules) is sound and the energy numbers are right. Settle F-01 before buying, because it decides whether the system does what the client wants in a power cut.**

**Stage 2 (generator) is not ready to buy or build yet.** I found no step that destroys the Anker when it is done as written. But two of the protective functions do not work as calculated (F-02, F-03), the pass limits of test J5 reject a correct machine (F-05), and the 100 W are only reached with parts the main documents do not name (F-04). All fixes are cheap changes of text and resistors.

| Severity | Count |
|---|---:|
| Critical | 0 |
| Major | 6 |
| Minor | 12 |

## Major

| ID | What is wrong | File, line | Evidence | Fix |
|---|---|---|---|---|
| F-01 | **Power cut.** "A full battery carries 100 W for about 34 hours" is true but misleading. The battery is almost never full, and in winter it is almost always at its lower limit. Then the generator stops too: its valves get their 24 V from the backup socket. | README.md:16; 03-Engineering/anker-system.md:16, 101-102; 17-Final-Report/final-report.md:11; 14-Assembly-Guide/anker-installation.md:43 | Share of hours with the battery at the 10 % limit, 4 modules: 70 % of the year, December 97 %, July 41 %. More than 30 h of reserve: 2 % of the hours. With the generator: 61 %, 96 %, 25 %, 4 % [SIM]. At the limit a power cut leaves 0 h, or 3.9 h at 100 W if the 10 % may be used. The documents count the 10 % as not usable, but call it the reserve for power cuts. | Say it next to every "34 hours". Keep a real reserve from November to February: 30 % gives 11.6 h, 50 % gives 19.3 h at 100 W. Cost: 1 to 2 kWh a year. All year: 37 and 102 kWh. **Ask Anker first:** a report names the reserve setting for the Solarbank 3 only, older firmware offers only 5 or 10 %. Add a small 24 V battery buffer for the valves and the controller. |
| F-02 | **Input of the controller.** The divider 68 k / 10 k ignores the input resistance of the LOGO. All thresholds are wrong by 11 %. The water stop may never act, or it may stop a healthy generator. | 06-Electronics/anker/make_anker_schematic.py:18, 36; anker-netlist.csv:27-28; 14-Assembly-Guide/anker-installation.md:73-81 | Siemens gives 72 kohm (manual) or 80 kohm (table), error 1.5 % of full scale. 60 V gives 6.9 V, not 7.7 V. The set 36 V acts at 39.9 to 40.4 V, +/-1.3 V. The set 14 V acts at 15.5 to 15.7 V. Free running with water flowing (8.8 m net): 41 to 43 V for the design machine, 37 to 38 V for a machine at the lower J5 limit, less for a real wheel that stays below jet speed. And the Anker may work at 16 V: too close to 15.7 V. | R10 6.8 kohm 1 W, R11 1.0 kohm 0.1 %: error about 1 %. Set the limits to 32 V and 12 V: normal work is 16 to 28 V, a fired trip board gives 9 V. Check three voltages with a meter during the set-up. |
| F-03 | **Trip board in the cold.** The gate current is enough at 25 °C only. The highest voltage appears with cold magnets. Test J6 at room temperature cannot find this. | make_anker_schematic.py:14-15, 35-37; anker-netlist.csv:20 | Gate gets 36.6 mA. BT152: at most 32 mA at 25 °C, times 1.32 at 0 °C and 1.47 at -10 °C (data sheet, figure 7): 42 and 47 mA. A typical part needs 3 mA, so most boards work, but it is not assured. | R7 1.0 kohm 3 W, R5 2.2 kohm 1 W: gate 54 mA, base 12 mA. Change the check in the script from 32 to 50 mA. |
| F-04 | **100 W from 2.1 L/s and 11 m.** Possible, but only with 63 mm pipe, nozzles of 10.2 to 10.5 mm and the wide buckets. The main documents name none of this, and anker-system.md names a 50 mm pipe. | 03-Engineering/anker-system.md:12, 60-68, 78; README.md:14; final-report.md:10, 55-60; energy-hypotheses.md:27; bom-anker.md:13 | 2.1 L/s through two nozzles at 8.8 m needs 10.2 mm. The standard bucket takes 9.4 mm at most (project's own rule). My pipe sum at 2.1 L/s, valves included: 63 mm pipe leaves 8.4 m, 50 mm pipe 7.0 m. The generator guide itself gives 90 W for the standard machine, 78 W with 50 mm pipe. In my energy model 90 W adds 511 kWh, not 560 to 567. Payback 12 to 14 years. | Use 90 W and 1.8 L/s as the main value, 100 W as "with wide buckets". Correct the pipe to 63 mm. Say that 11 m of drop within 25 m of pipe is a steep site: every further 25 m costs about 200 EUR and 0.6 m of drop. |
| F-05 | **Test J5 rejects a correct machine.** The band 46 to 50 V belongs to 1,750 rpm. J5 scales to the speed of the real static drop, 1,815 rpm at 11 m, and adds 1 V. | 15-Testing/anker-tests.md:32 | Design machine at 20 °C by the J5 formula: 50.7 V at 11 m, 48.3 V at 10 m, 50.6 to 51.7 V for the windings of 4 to 8 m. "Too high: thicker spacers" then means opening the rotor for nothing, with up to 3.2 kN between the discs. | Pass 48 to 53 V, never above 55 V. The 55 V are right: 56.8 V at -10 °C, below the trip point of 57.0 V. The formula itself is right (error below 0.3 V). |
| F-06 | **"The only 24/7 solution without mains", 6 hours a year missing.** This needs two generators that never stop together. Frost, low water and a blocked intake stop both. | 02-Concepts/energy-hypotheses.md:57; 05-Simulations/anker_house.py:19-21 | Own model: 9 h with independent stops, 69 h if both stop together, 268 h if both also stand on days with a mean below 0 °C. The guide itself says: shut the intake in hard frost. One generator beside the modules: +506 instead of +567 kWh with this frost rule, own model [SIM]. | Delete "24/7". Write "about 70 to 270 hours a year missing". Use common stops in the model and a frost rule for the generator. |

## Minor

| ID | What is wrong | File, line | Evidence | Fix |
|---|---|---|---|---|
| F-07 | **Power of the valves.** 5 W for two valves and controller is a guess. The maker states only "below 500 mA", not whether this is for moving or holding. | 03-Engineering/anker-system.md:104; anker_house.py:9 | Two valves at 500 mA: 24 W. With 26 W in total stage 2 adds 408 instead of 560 kWh, payback 16 to 19 years; with 10 W about 525 kWh. | Ask the maker for the holding current, or measure one valve before the generator is bought. |
| F-08 | **Test J2.** Best value and pass limit do not fit the rest. | 15-Testing/anker-tests.md:29, 43-47 | 43 V, 4.1 + 0.5 ohm give 100.5 W at 21.5 V, not 97 W at 21 V. The pass limit of 70 W is a tracker share of 70 %, the energy table uses 92 %. At 70 % stage 2 adds about 430 kWh, payback 15 to 18 years. | Correct the value. Add the payback to the decision table: 90 W or more = as planned, 70 to 90 W = client decides. |
| F-09 | **Lock-out after 3 failures.** Three hours of low water or a blocked screen switch the generator off until a person walks to the stream. The lamp is at the stream. | anker-installation.md:79-81; anker-system.md:98 | Conflicts with the goal of little human work and with 90 % running time. | After 3 failures try once a day, lock only after 7 days. Put the lamp in the house or use the network message of the LOGO. |
| F-10 | **Hidden faults.** A failed trip board or a valve that no longer closes is not noticed. | anker-installation.md:93-99 | R3 open: the board never fires. A tired return drive of the valve: the water stop is gone. Both show nothing in normal work. | Every year: unplug the 24 V, both valves must close. Test the trip board with the laboratory supply, Q1 open. |
| F-11 | **Missing or unsuitable parts.** | 13-Bill-of-Materials/build_bom_anker.py:15-31 | Solar plugs fit 4 to 6 mm2, not the 10 mm2 cable. The 6 mm2 cable after the parallel joint is not listed. Two modules in parallel: 29.2 A, 36.5 A in very bright light; many Y cables are made for 30 A. No roof for the generator. No 24 V buffer (F-01). | Add plugs with short 6 mm2 ends for the box at the Anker, Y cable for 40 A or more, roof, buffer: about 150 EUR, ESTIMATE. |
| F-12 | **Two generators.** Only one cable is counted, and the modules must then share two inputs. | build_bom_anker.py:39; bom-anker.md:14 | One cable for two inputs is not possible. With a second cable about 3,280 EUR, 11 to 13 years. Four inputs: 2 + 2 modules in parallel, 2 generators. | Correct the sum, say which inputs. |
| F-13 | **Common minus not drawn.** The drawing shows the 24 V as one line. K1 and PS1 share the minus with the generator only in the netlist. "The netlist names every connection" is not true. | make_anker_schematic.py:18-19, 74-77; anker-installation.md:65 | Without this link the controller has no reference and measures nonsense. The second contacts of the two relays are not in the netlist. | Draw the minus link and the relay contacts. The common minus itself is fine: the supply floats, Q1 opens both poles. |
| F-14 | **Order of the first connection.** The guide connects the Anker first and asks for J6 (trip board) after that. | anker-installation.md:66, 83-89 | J6 is the proof of barrier 2. In the setting step the 0.5 A of the supply hold the thyristor (holding current 60 mA at most), so it does not reset by itself. | J5, then J6, then plug in. In the setting step: Q1 open, switch the supply off after every firing. |
| F-15 | **Trip board fired, controller hangs.** | anker-system.md:86 | Double fault. With 35 °C air the coil goes to 81 °C (limit 65 °C), R2 takes 61 W, bridge and thyristor 22 W, in a plastic box. No danger for the Anker. | Fit the metal plate outside or with fins. Name the case in the guide. |
| F-16 | **Surge arrester.** "60 V class" sounds like protection of the 60 V input. It is not. | make_anker_schematic.py:17; build_bom_anker.py:24 | Phoenix Contact PLT-SEC-T3-60: up to 80 V DC all the time, protection level up to 480 V. | Say: only against surges from lightning nearby, not a barrier against 60 V. |
| F-17 | **Free-running voltage** has different values. | anker-system.md:85; anker-schematic; generator guide | 46 and 48 V (warm magnets) against 48 and 50 V at 20 °C. | One value: 47 V at 10 m and 50 V at 11 m, 20 °C, after the bridge. |
| F-18 | **"Ready to buy after questions 1 and 2."** Question 4 (loads in a power cut) also decides about stage 1. | PROJECT_STATUS.md:9 | See F-01. | Add question 4 and the question about the reserve to Anker. |

## What I confirmed

**Energy, own program with 15-minute steps `[SIM]`:**

| Case | Project, kWh a year | Audit |
|---|---:|---:|
| 4 modules | 1,297 (1,171-1,477) | 1,297 (1,171-1,477) |
| 4 modules + 1 generator, 100 W | 1,857 | 1,864 |
| 4 modules + 2 generators | 2,342 | 2,352 |
| 1 generator alone | 497 | 503 |

- The small differences come from another random pattern of stops. My balance closes to less than 0.001 Wh. Own use 62 kWh, shares 37, 53 and 67 %: right.
- Generator stops: 10 % in blocks of 3 days, subtracted before the battery. Right for one generator beside mains.
- Outage hours of a full battery: 34.8 h at 100 W, 9.6 h at 400 W. Formula right.

**Generator and water, by hand:** 181 W of water, 117 W at the shaft, 98 W at 20.2 V and 4.9 A at 870 rpm (project 100 W, 19.8 V, 5.1 A, 865 rpm). Coil 57 °C with the project's heat model. Worst open voltage 55.3 V at 11 m and 52.8 V at 10 m, 55.1 to 56.2 V for 4 to 8 m. Static drop is used everywhere.

**Connection box:**
- Trip range 49.5 to 61 V, U1 below its limit of 36 V, zener 0.16 W, MPSA92 in saturation.
- After the trip: 480 to 500 rpm, 8.4 to 9 V, 7 to 8 A. That is far above the holding current, so the thyristor holds until the water stops. It lets go 1 to 2 s later. Peak 56 A, limit 200 A.
- Damper: at 50 V the peak stays below 51 V for inputs from 10 to 470 uF and 10 to 50 m of cable. Without it 52 to 93 V. With a 55 V machine and a cold, aged capacitor up to 60 V. So the switching rule stays necessary.
- Open R10 or R11, no 24 V, broken 24 V wire: the valves close. Valve stuck or controller hangs: the wheel runs free, the voltage stays below 56 V.

**Tracker:** own model: median 95, 69 and 25 % for the three cases (project 95, 67, 34 %). The J2 circuit gives 94, 69 and 24 %. So J2 copies the generator well, and "no restart in 60 minutes" is the right criterion.

**Parts list:** all sums right (2,795.36, 341.74, 760.73, 1,775.16 EUR). Payback formula right for the given input.

**Anker data sheet:** 16 to 50 V, 60 V maximum, 36 A and 45 A short circuit per input, 5,024 Wh, isolated inverter, 50 kg, IP66. Simple VDE form: water is not named, right.

## Not verified

- Behavior of the Anker input with a generator, below 16 V, and with an open voltage above 50 V.
- Reserve setting of the Solarbank 4. Behavior of its backup socket at the lower limit of the battery.
- Holding current, bore and return drive of the motorized valves.
- Prices, except the valve. Runner efficiency of 65 %. Legal questions.
- Leakage of the 24 V supply into the insulation check of the Anker: probably harmless, watch it in J7.

## Sources

Accessed 2026-12-24:

- Anker data sheet: https://www.photovoltaik4all.de/media/1d/6e/3a/1781534183/Anker%20Solix%20Solarbank%204%20Pro%20Datenblatt.pdf
- Thyristor, figure 7: https://www.farnell.com/datasheets/2893330.pdf (same chip family, other housing) and https://www.ween-semi.com/datasheet/BT152_SERIES.pdf
- LOGO, 72 kohm (manual 2011, module LOGO! 24): https://cache.industry.siemens.com/dl/files/616/50074616/att_112520/v1/logo_system_manual_en-US_en-US.pdf ; 80 kohm (12/24RCE): https://sid.siemens.com/r/A6V10430569/16065428235___en-US_19879405835
- Valve: https://www.alfa-pool.de/p/motorkugelhahn-dn25-24v-dc-edelstahl-1-ig-arf-man-stromlos-geschlossen
- Reserve setting: https://www.notebookcheck.com/Anker-Solix-Solarbanks-erhalten-spannende-neue-Features-via-Update.1279558.0.html
- Arrester, value from a search result: https://www.phoenixcontact.com/fr/produits/2907926/pdf
- VDE forms: https://www.vde.com/resource/blob/1785304/4fe3275a62f58893a41e9fc62d323c7c/formulare-data.pdf
