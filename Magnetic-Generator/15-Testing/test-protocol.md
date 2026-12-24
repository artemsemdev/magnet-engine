# Test protocol: magnet generator

**Status: no prototype has been built and none of these tests has been run.** The "expected" values are calculations or simulations. Fill in real readings only. Record results in `test-log.csv`.

This protocol covers the generator itself. The Anker battery, the connection box and the automatic water stop are tested with `anker-tests.md` (J1 to J13).

| When | Stage |
|---|---|
| While you build, both rotors on the bench without the stator | A5, A6 |
| Hold point after step 6 of `../14-Assembly-Guide/generator-assembly.md`, test motor on the free lower shaft end | A, C, D |
| After the water drive is fitted and J5 to J8 have passed | F |

After the water drive is fitted no shaft end is free, so C and D are possible only at the hold point. D needs the finished connection box: do J6 first. There are no stages B and E.

## 1. Equipment

| Instrument | Needed for | Minimum specification |
|---|---|---|
| Multimeter, true RMS | voltage, continuity | 0.1 V; phase resistance with 1 A from the bench supply and a millivolt reading (1 mohm resolution) |
| Oscilloscope, 2 channels | waveform, phase order, ripple | 20 MHz, 10:1 probes rated 300 V |
| Optical tachometer | speed | 100-3000 rpm, +/-1 rpm |
| Electronic load, DC, constant current | stage D | 60 V, 6 A, 120 W |
| Torque measurement | input power | reaction arm of 200 mm and a 1 kg kitchen scale with 1 g steps |
| Thermocouples or NTC probes, 4 | magnet side, bearing, bridge | +/-2 °C |
| Infrared thermometer | cage and magnets after a stop | +/-2 °C |
| Vibration meter or phone accelerometer | balance | mm/s RMS up to 200 Hz |
| Bench supply, current limited | phase resistance | 30 V, 3 A |
| Insulation tester | coil to steel and coil to coil | 250 V DC |
| Feeler gauges 0.5-1.5 mm of plastic or brass, aluminum straightedge 250 mm, printed gap gauge, dial gauge | air gap, run-out | 0.05 mm / 0.01 mm. Steel tools stick to the magnets |
| Motor with controller, continuous duty | test drive | at least 150 W and 1.5 N·m, 100-1850 rpm, adjustable speed and torque limit. A drill is only good for C1 to C5 |
| Wooden cradle | holds the core on its side during stages A and C | never hang the core upside down: the rotor (36 N) would push the wave washer (30 N) flat |
| Stand | carries the generator (about 6 kg) while its body stays free to turn | bearing or cradle, reaction arm clear of the frame |

Torque by reaction arm: hang the generator body so it can turn freely around the shaft, let the arm press on the scale. Torque (N·m) = reading (kg) x 9.81 x 0.200. At 100 W DC expect 1.30 N·m, a reading of about 661 g.

## 2. Safety before every run

1. Wear eye protection. Keep loose clothing, tools and steel parts at least 0.5 m away from the rotors.
2. People with a pacemaker or other implant must not handle the magnets or stand next to the open rotor.
3. Never run above 300 rpm without both window rings and the 3 mm polycarbonate closed. Do the drop test first: mount one window in a real printed window ring, lay the ring on a firm base, drop a steel ball of 1.1 kg from 1 m on the middle of the window (11 J). Pass: no crack in window or ring, and the window has not moved out of its slot. 11 J is 3.9 times the energy of one loose magnet at 1,815 rpm and 2.0 times at 2,500 rpm. The slot in the ring was never calculated. **Until the test has passed, and also afterwards, stay out of the plane of the rotor.**
4. Never short the winding while the rotor turns: the model gives 29 N·m peak torque near 1,600 rpm, more than 20 times the working torque `[SIM]`.
5. Without load the winding reaches up to 57 V DC in hard frost. Use insulated, touch-proof connectors. Discharge the capacitors of the connection box before you touch anything.
6. Assembly force between the two rotors: about 450 N at the final gap, 650 N if a rotor touches the stator, about 1.9 kN at 5 mm and 3.2 kN at 2 mm between bare magnets. Never bring the rotors together without the six spacer sleeves or a 15 mm wooden spacer between them. Use the jack screws, M6 x 80, with 50 mm standing out below the disc.
7. Do not heat a loose magnet rotor above 60 °C. Alone on the bench it loses magnetization earlier than in the assembled machine (`05-Simulations/demag_check.json`).

## 3. Test sequence

Stop at the first failed step and fix the cause.

### Stage A: parts, no rotation

| # | Test | Expected | Accept if |
|---|---|---|---|
| A1 | Resistance of each phase at 20 °C, terminal to star point (bring the star point out), with links and leads | 0.098 ohm (coils alone 0.090) | within +/-8 %, phases within 3 % of each other |
| A2 | Insulation coil to coil and winding to a metal foil on the stator, 250 V DC | > 100 Mohm | > 20 Mohm |
| A3 | Magnet polarity around each ring with a marked test magnet | N, S, N, S ... 16 changes | no error |
| A4 | Stator thickness at 12 points | 11.0 mm | 10.7-11.3 mm |
| A5 | On the bench, both rotors bolted together without the stator: face run-out of each disc on the shaft (dial gauge, r = 95 mm). Correct with shims between hub and disc and with sleeves sorted to 0.03 mm; repeat after tightening the taper bush | 0 | < 0.3 mm total |
| A6 | Same set-up: static balance of the complete rotor on its own shaft, on two level rods of aluminum or brass. Then mark the position of both discs | no preferred position | residual below 120 g·mm |
| A7 | Air gap stator to cage lip, 6 points per side. Lower side **before the stator goes on**: straightedge across the lower window ring, feeler gauge down to the cage. Upper side **before the upper window ring goes on**: printed gauge on the stator rim, one tongue pointing to the shaft | 1.4 mm | at least 0.8 mm everywhere |
| A8 | Turn by hand | smooth, no steps, no scraping | any periodic resistance means contact or a steel part in the field |

### Stage C: generator alone, test motor or drill, no load

Winding 24 x 10. Voltages RMS, magnets at 20 °C. The limit in the last but one column belongs to 11 m of static drop.

| # | Speed | Frequency | Phase voltage | Line-to-line | DC behind the bridge, no load | DC limit for the Anker | Accept if |
|---|---|---|---|---|---|---|---|
| C1 | 100 rpm | 13.3 Hz | 1.15 V | 1.98 V | 1.8 V | 2.0 V | +/-7 %, phases within 3 % |
| C2 | 300 rpm | 40.0 Hz | 3.44 V | 5.95 V | 7.4 V | 8.1 V | +/-7 %, phases within 3 % |
| C3 | 500 rpm | 66.7 Hz | 5.72 V | 9.91 V | 13.0 V | 14.2 V | +/-7 %, phases within 3 % |
| C4 | 800 rpm | 106.7 Hz | 9.16 V | 15.86 V | 21.4 V | 23.2 V | +/-7 %, phases within 3 % |
| C5 | 1000 rpm | 133.3 Hz | 11.45 V | 19.83 V | 27.0 V | 29.3 V | +/-7 %, phases within 3 % |

**Acceptance for the Anker input, the same rule as test J5:** (DC reading + 1 V) x free-running speed / measured speed, with 900 rpm or more and the rotor at 15 to 25 °C. The 1 V is the drop of two diodes at almost no current. Free-running speed = 547 rpm x square root of the static drop in meters: 1,815 rpm at 11 m, the highest drop that is allowed.

| Result | What to do |
|---|---|
| 47 to 53 V | good, go on (calculated for 11 m: 51 V) |
| above 53 V, up to 55 V | allowed; better trim it while the machine is still open |
| **above 55 V** | **trim. If 0.6 mm of washers are not enough, the generator must not be connected to the Anker** |
| below 47 V | harmless, but less power; check the air gap and the number of turns |

**Trim:** the same extra washers on all six spacer sleeves. A wider gap lowers the voltage by **0.3 V per 0.1 mm** (0.6 %) `[CALC]`. At most 0.6 mm, because the lock nuts need the thread. Take the same thickness out of the 12 x 18 mm shim ring under the upper collar. Then repeat this stage.

A machine that just passes with 55 V gives 56.8 V at -10 °C; the input allows 60 V. Other drops need other turns, see the table in `../14-Assembly-Guide/generator-assembly.md`.

- C6: oscilloscope on two phases. Expect clean sine waves, 120° apart. The model predicts less than 1 % harmonic content.
- C7: coast-down. Bring it to 800 rpm, remove the drive, log speed against time. Expect about 62 s to standstill, 40 to 106 s if the bearings drag 1.8 or 0.4 times as much as assumed. A much shorter time points to untwisted strands (circulating current) or rubbing.
- C7a: no-load shaft power at 800 rpm. Expect about 2.8 W. More than 5 W means circulating current in the winding: stop and check the strand twist.
- C8: vibration at 800 rpm on the upper bearing boss: below 2.8 mm/s RMS. Step from 200 to 1200 rpm and note any resonance.
- C9: overspeed test at 1200 rpm for 10 min behind a barrier, then inspect magnets, cage and screws. Then at the free-running speed of your site, at most 1,815 rpm, for 10 min behind a rigid shield, and inspect again. Read the DC voltage during this run: it is the direct check of the limit above. **Required for every machine:** without load the rotor runs free at this speed, normally up to 5 minutes until the water valves close, and for days if a valve fails.
- C9a: free running for 8 hours at the same speed, unloaded, with the motor. It shows that the machine survives a failed water stop. Expected at 1,815 rpm `[SIM]`: at 25 °C air rotor about 41 °C, coil sensors about 47 °C; at 35 °C air 51 and 57 °C (`05-Simulations/free_running.json`). Read the coil sensors; measure cage and magnets with an infrared thermometer right after the stop. Accept if the rotor is below 60 °C and no more than 25 K above the air.
- C10: after the first hour of running tighten the two screws of the taper bush again to 5.6 N·m and check the core nuts.

### Stage D: load steps on the test motor

Generator, connection box, electronic load in constant-current mode. **The Anker is not connected.** Hold each step 10 minutes, D3 60 minutes.

| # | DC power | Speed | Load current | DC voltage | Torque | Shaft power | Shaft to DC | Coil at 25 °C air |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D1 | 40 W | 822 rpm | 2.0 A | 19.6 V | 0.55 N·m | 48 W | 84 % | 34 °C |
| D2 | 70 W | 851 rpm | 3.5 A | 19.9 V | 0.92 N·m | 82 W | 85 % | 39 °C |
| D3 | 100 W | 865 rpm | 5.1 A | 19.8 V | 1.30 N·m | 117 W | 85 % | 47 °C |

Accept if torque is within +/-12 % of the table and no temperature exceeds: coil 65 °C, magnet side 60 °C, printed parts 60 °C, bearing 70 °C, bridge 80 °C. Read the coil from the two NTC beads in the winding (100 kΩ at 25 °C, take the curve of the part you bought). Cross-check: the phase resistance rises by 17.7 % from 20 to 65 °C. In air of 35 °C the coil reaches about 58 °C at 100 W, and more than 65 °C if the cooling is 40 % worse than assumed `[SIM]`: the test shows which is true. On the stream the controller closes the water at about 62 °C.

Listen for a hum. The bridge makes a torque ripple of 105 % peak to peak at 100 W and 191 % at 40 W, at about 690 and 660 Hz `[SIM]`.

Input power = torque x speed x 0.10472. Output power = voltage x current at the load. **If the output ever appears larger than the input, the measurement is wrong.** Check scale zero, arm length and tachometer first.

### Stage F: endurance on the stream

24 h at the power your stream gives, logging every minute, then 7 days. Check for plastic dust, bolt torque and phase resistance after each block. Longer times are part of J13. Statements about 30 or 365 days stay a model result until those hours have been run.

## 4. Uncertainty

Give every result with its uncertainty. Typical values with this equipment: torque +/-3 %, speed +/-0.2 %, electrical power +/-1.5 %, so efficiency +/-3.5 % (relative). Differences smaller than that are not findings.
