# Earlier audits in short

Every audit was made inside the project, separately from the design work. No outside engineer and no test laboratory has checked the design. The full reports of passes 1 to 4 were removed when the project was cleaned up. Pass 5 is kept in full: `audit-pass-5-final.md` with the answers in `disposition-pass-5-final.md`.

| Pass | Subject | Critical | Major | Minor | Result |
|---|---|---:|---:|---:|---|
| 1 | Generator, physics, tests | 1 | 13 | 21 | corrected |
| 2 | Version without mains | 1 | 7 | 9 | version dropped |
| 3 | Self-made battery electronics, 24 V | 3 | 7 | 9 | version dropped |
| 3 | CAD, guides, parts list | 0 | 12 | 24 | corrected |
| 4 | First Anker version | 2 | 7 | 16 | corrected |
| 5 | Final Anker version | 0 | 6 | 12 | corrected, see the answers |
| 6 | Check after the clean-up | 0 | 9 | 19 | corrected, see the answers |

## Findings that shaped the design

| Finding | Change |
|---|---|
| A bolt of the housing hit the end plate (1) | Shorter bolt with a groove, checked by the script |
| The coil would get too hot (1) | Limit 65 °C, two sensors in the winding; the controller closes the water at about 62 °C |
| The burst guard was too weak (1) | 3 mm polycarbonate, drop test in the protocol |
| The voltage limit was tied to the net drop instead of the static drop (4) | Rule of 11 m of static drop, 24 turns instead of 26 |
| Closing the isolator on a running generator can destroy the Anker input (4) | Switching rule, damper, trip board, automatic valves |
| The bench test left out the heavy rotor (4) | Test J2 with a capacitor of 0.26 F |
| The upper rotor could not be lowered safely over the last millimeters (3) | Three jack screws with 50 mm of travel, index pin |
| The rotors could not be balanced (3) | They are joined once on the bench without the stator, checked and marked |
| The self-made hub had three critical errors (3) | Dropped, one finished product replaces it |

## Still open from all audits

1. All physical tests: drop test of the windows, overspeed, 8 hours of free running, glue joint, nozzles under pressure, tests J1 to J13.
2. Values that are only estimates: efficiency of the water wheel 65 %, cooling of the rotor, bearing drag, stiffness of the plastic under the nuts, strength of the glue joint, power of the water valves.
3. The bore of the motorized valve is not published. A bore of 15 mm would cost 1.3 m of drop.
