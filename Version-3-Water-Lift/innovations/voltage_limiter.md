# Voltage limiter: may the winding work at 40 V in place of 20 V?

Design study only, nothing was built. Do not use the circuit before the bench tests at the end.

## Question

Without load the wheel runs twice as fast and the voltage doubles. The battery input allows 60 V and tracks from 16 to 50 V (data sheet), so our winding works at about 20 V. A limiter burns surplus power in a resistor; a short-circuit switch is the last stage. Does that allow a better winding, or replace the flap?

**A correction.** The flap is not the only protection today. The connection box has a trip board: at 57.5 V a thyristor connects 1 ohm.

## Hypothesis

A limiter lets the winding work at 40 V. Half the current saves about 5 % of the water.

## What is known

**The paper (Scotta, Maidana, Leite, 2021)** `[MEASURED]`:

| Item | Value |
|---|---|
| Set-up | Water wheel, 3.5 m, 40 L/s, belt or gear 1 : 5, generator of 300 W; also a motor test bench |
| Grid failure | 35 to 37 V rose within about 1 s and stayed at 46.8 to 47.2 V |
| Highest power shown in the resistor | **about 104 W** (read from the chart), not 300 W. 300 W is the design value |
| Short-circuit switch | Set for 48 V, fired at 47.2 V; 18 A; stays on until a person resets it |

**What failed or is missing:** one inverter tried several times and did not connect. The switch fired at the voltage at which the resistor worked in other tests, so the stages have no gap. The scope was too slow for short peaks. No temperatures, long runs or broken parts.

**Not new:** PowerSpout sold the same two stages in 2011. Its manual says: "Eventually, voltage regulators do fail."

**Field data:** at 24 plants in Nepal the controller board had failed at about 42 % of the sites within a year, the ballast heater at 38 % `[MEASURED]`, read from a chart. Those plants are much larger.

## How we tested it

`[SIM]` Every current pulse: three phases with resistance and inductance, diodes, capacitors, limiter (from 46 V, 10 ohm), trip board, torque line of the wheel, inertia, flap. A second model follows the coil temperature for 6 hours.

| Check | This script | Known |
|---|---:|---:|
| Limiter of the paper, power in the resistor at six voltages | 16 to 95 W, on average 24 % too high | 12 to 104 W `[MEASURED]` |
| Open voltage, worst machine | 51.5 V at 1,694 rpm | 52.8 V at 1,730 rpm |
| Coil when running free, 35 °C air | 55 °C | 55 °C |
| Trip board fired, water on | 477 rpm, 78 °C | 478 rpm, 81 °C |
| Tracker, lowest, middle, highest | 32, 67, 100 % | 32, 67, 100 % |
| Energy that appears or vanishes | at most 0.1 % | 0 |

Only the first line is a measurement. The paper gives no value for its resistor; its formula with 50 V and 300 W gives 8.3 ohm, our assumption. Then it burns about 135 W at 48 V `[CALC]`; 300 W needs 51 V, and the switch fires before that.

## Result

**1. The gain is small** `[SIM]`. Same water (18.9 L/s at 2 m), same copper, 25 m of cable:

| Winding | Open, worst | Diodes | Cable | Coils | More power | Water for the same power at 1.5 / 2 / 3 / 4 m |
|---|---:|---:|---:|---:|---:|---|
| **21 V, today** | 53 V | 8.0 W | 2.0 W | 5.1 W | | 26.3 / 18.9 / 12.1 / 8.9 L/s |
| 30 V | 75 V | 5.8 W | 1.0 W | 5.3 W | 3.4 W | 25.4 / 18.3 / 11.7 / 8.6 |
| 35 V | 86 V | 5.1 W | 0.8 W | 5.4 W | 4.3 W | 25.2 / 18.1 / 11.6 / 8.5 |
| 40 V | 99 V | 4.4 W | 0.6 W | 5.4 W | 5.2 W | 24.9 / 17.9 / 11.5 / 8.4 |
| 45 V | 112 V | 3.9 W | 0.5 W | 5.5 W | 5.9 W | 24.8 / 17.8 / 11.4 / 8.4 |
| **Today, MOSFET bridge** | **53 V** | 0.3 W | 2.1 W | 5.5 W | **7.8 W** | 24.3 / 17.4 / 11.2 / 8.2 |

The coils save nothing: more turns need thinner wire. A better bridge gives more than any higher voltage. 45 V is not usable: a strong machine in the cold works at 49 V, inside the limiter.

The tracker gains nothing. If the input holds 16 V, that floor catches a misled tracker near our best point: 95 % on average today, 81 % with 40 V.

**2. It works while every part works.** The limiter holds 47.9 V, also with a jammed flap.

![Voltage and coil temperature](voltage_limiter.png)

**3. When parts fail** `[SIM]`, worst machine:

| Failure | Today, 21 V | 40 V winding |
|---|---|---|
| Limiter open: transistor, resistor, fuse or sense wire | does not matter | Trip board fires at 57.5 V after 0.3 s. Machine stands until somebody comes |
| Limiter shorted | does not matter | Battery safe, but it gets nothing. 94 W of heat day and night |
| No supply | does not matter | It feeds itself from the generator. Not tested below 0 °C |
| Wet board | trip board may fire or be blind | the same, but now it matters |
| Cable to the battery breaks | runs free, at most 53 V | limiter takes over |
| Cable to the box breaks | runs free | runs free, up to 99 V on open wire ends near water |
| **Limiter and trip board both dead** | **53 V, battery lives** | **60 V after 0.4 s, up to 86 V although the flap closes at once. Far above the limit of the battery** |

Today no part has to work to keep the battery alive. With 40 V one of two boards must work whenever the battery is full, about 53 times a year. The flap would have to close in 0.8 s; it needs 5.

**4. A short circuit does not replace the flap** `[SIM]`. The wheel does not stop. It creeps, with almost twice the normal torque in the coils and little cooling. Air 35 °C, coil limit 65 °C:

| Water keeps running | Generator | 65 °C after | In the end |
|---|---:|---:|---:|
| Short at the three phases | 115 rpm | 9 min | 179 °C, magnets 100 °C |
| Short behind the bridge, as in the paper | 213 rpm | 10 min | 122 °C |
| Trip board of today, 1 ohm | 479 rpm | 19 min | 78 °C |
| Limiter | 1,052 rpm | never | 53 °C |

A broken cable or a dead limiter still needs the water to stop. **The flap stays.**

**5. Surplus.** Beside 4 solar modules 16 kWh a year are left over (12 to 23 by place), in 192 hours, on up to 22 days in a row `[SIM]`. As warm water they are worth 2 to 5 EUR. The resistor takes 100 W and gets about 190 °C hot (ESTIMATE). Running free, as today, costs nothing.

**6. Money** `[CALC]`

| Extra parts | EUR |
|---|---:|
| Transistor 200 V, driver, chip, board, spare | 30, ESTIMATE |
| Tube resistor 10 ohm, 300 W | 58, search result only |
| Steel cage and stone plate | 35, ESTIMATE |
| Second, independent trip board | 25, ESTIMATE |
| Capacitors for 160 V | 15, ESTIMATE |
| Fuse, temperature switch, glands | 25, ESTIMATE |
| **Together** | **188** |

| Machine | Cost | House | EUR per yearly kWh | EUR per extra kWh | Payback |
|---|---:|---:|---:|---:|---:|
| Reference | 2,205 EUR | 506 kWh | 4.4 | | 17 years |
| Careful: 30 V | 2,393 EUR | 522 kWh | 4.6 | 11.4 | 20 years |
| 40 V | 2,393 EUR | 531 kWh | 4.5 | 7.3 | 19 years |
| Hopeful: 40 V, thinner cable saves 60 EUR | 2,333 EUR | 527 kWh | 4.4 | 6.0 | 19 years |
| MOSFET bridge (60 EUR, ESTIMATE), winding of today | 2,265 EUR | 544 kWh | 4.2 | 1.6 | 16 years |

Limiter rows include 10 EUR a year more for spare parts. With a MOSFET bridge already fitted, 40 V adds only 1.7 W: 23 EUR per extra kWh.

**Later correction:** the [study of the rectifier](mosfet_rectifier.md) found shop prices and comes to 102 EUR for the MOSFET bridge, not 60. That is 2.7 EUR per extra kWh. It stays better than the limiter, but cheap Schottky diodes are better still.

**Risk** `[CALC]`: the gain is worth 8 EUR a year, the battery 1,499 EUR. One lost battery in 180 years eats it. With one limiter failure in 10 years and a dead second stage in 7 % of them (ESTIMATE) it is one in 143.

## What decides it

- **Money: the length of the cable.** 40 V reaches 4.4 EUR per extra kWh at about 100 m, and with a MOSFET bridge in both machines only at 150 to 200 m.
- **Need: how fast the wheel runs free,** test L2. At 2.0 times the best speed no limiter is needed. At 2.6 times the present winding would work at 16 V, the lower end of the input. The limiter would then help the voltage, not the magnets.

**At home:** solderable with standard parts. The chip must stand frost, the board must be sealed. Noise, leaves, sand and permit do not change.

## Decision and why

**REJECT.** 40 V brings 5 W for 188 EUR and makes the 1,499 EUR battery depend on electronics. A better bridge brings 8 W and leaves the safety as it is. On the winding of today a limiter adds 0.6 kWh a year.

**What we keep:** the trip board with its 1 ohm, never a dead short. When it fires, the flap must close within 15 minutes.

**If a long cable reopens the question,** these tests come first, never with the battery:

| Bench test | Stop if |
|---|---|
| Limiter from -10 to 50 °C, up to 150 W | it ever passes 52 V |
| Load thrown off 200 times at full power, scope faster than 0.1 ms | any peak passes 55 V |
| Trip board, cold and warm, 50 times | it fires outside 57.0 to 58.0 V, or while the limiter works |
| Every single fault: resistor off, transistor open and shorted, each sense wire cut, board sprayed with water | one fault passes 58 V |
| Resistor at 100 W for 48 hours in its cage | anything that burns gets above 80 °C |
| Trip board fired, drill keeps turning for 15 minutes | a coil passes 65 °C |

**Weak points:** nobody has measured this generator. Inertia, heat capacity and failure rates are ESTIMATES. How the battery switches off is unknown.

## Sources

Opened and read, unless marked *search result only*.

- [Scotta, Maidana, Leite: Overvoltage protection for grid-connected pico-hydro generation, 2021](https://revistas.udea.edu.co/index.php/ingenieria/article/view/340689/20816356)
- [PowerSpout technical manual, February 2011, sections 3.4, 3.5 and 4.1](https://opendesignengine.net/attachments/download/39/Power_Spout-tech-manual-Feb-2011.pdf)
- [Butchers, thesis, Bristol 2023, figure 4.8](https://research-information.bris.ac.uk/ws/files/283662352/Final_Copy_21_03_23_Butchers_J_PhD_Redacted.pdf)
- [TL494 data sheet, sections 7.3.2 to 7.3.5](https://www.ti.com/lit/ds/symlink/tl494.pdf)
- [Data sheet of the battery: 60 V maximum, tracking 16 to 50 V](https://www.dns-solar.de/media/0e/e7/63/1778914813/Anker_Datasheet_Solarbank4.pdf)
- Tube resistor: [DigiKey, same series](https://www.digikey.de/en/products/detail/ohmite/C300K5R0E/1124876), *search result only*; prices of version 1 and 2 parts lists
- Calculation: [voltage_limiter.py](voltage_limiter.py), 25 s, results in [voltage_limiter.json](voltage_limiter.json)
