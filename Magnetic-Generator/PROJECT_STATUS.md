# Project status

Updated: 2026-12-24. **Nothing has been physically built or tested.** All results are calculations or simulations.

**Concept:** solar modules and a magnet generator charge an Anker battery, the battery supplies the house. See [anker-system.md](03-Engineering/anker-system.md).

| Part | State |
|---|---|
| Stage 1: Anker SOLIX Solarbank 4 E5000 Pro with 4 modules | designed and simulated, parts list with prices, ready to buy after questions 1, 2 and 4 and the answer of Anker about the reserve |
| Stage 2: magnet generator MG-40 | design, CAD, print files, guide and test protocol ready; **wait for tests J1 to J4 and J12 before buying** |
| Connection box, trip board, automatic water stop | designed and calculated, not built |
| Interactive page, renders, animations | ready |
| Audits made inside the project | done; answers in `16-Engineering-Audit/` |
| Physical tests | **none done** |

## Open questions for your house

1. Which Anker battery do you have or want?
2. Does the house have a normal mains connection?
3. Is there a stream? Height in meters, liters per second, and may you use it?
4. What must run during a power cut, and for how long?

## Open technical points

| Point | How it is closed |
|---|---|
| Does the Anker input accept a generator? The maker names solar modules only | Written question, then bench test J2 |
| What does the input do below 16 V? | Test J3 |
| May the backup socket use the reserve set in the app? | Written question, then test J9 |
| Power of the open water valves, 5 W ESTIMATE | Test J12 with one valve |
| Registration of a water generator: not named in the simple form | Network operator, in writing |
| Efficiency of the water wheel, 65 % ESTIMATE | Test of the finished generator |
| Voltage of the finished generator | Test J5, before it touches the Anker |
| Burst guard windows and stator clamp are calculated, not proven | Tests in `15-Testing/test-protocol.md` |
| Ballast for the module frames | Table of the frame maker or a wind calculation |
| Generator housing is not weatherproof | Small roof, in the parts list |

## Decisions

| Decision | Reason |
|---|---|
| Magnets are not an energy source, something has to turn the shaft | Net work per turn is zero, by proof and in three simulations |
| Anker battery instead of self-made electronics | One finished product replaces charger, battery, inverter and changeover |
| Solarbank 4 E5000 Pro instead of Solarbank 3 E2700 Pro | 81 kWh a year more, twice the time in a power cut |
| Solar first, water second | Solar works everywhere; the generator needs a stream and a permit |
| 24 turns of 10 strands, at most 11 m of static drop | Stays below 60 V even in the worst case |
| Reserve of 30 % for power cuts | The battery stands at its lower limit for 71 % of the year; costs 37 kWh a year |
| Trip board and automatic valves | Second and third barrier for the Anker, no person needed |
| No water tank | Far too large and expensive for the energy it stores |
| No wind drive | 62 to 189 kWh a year with a 1.5 m rotor do not justify a mast |
