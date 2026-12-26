# Printed propeller turbine with guide vanes and draft tube

Labels: `[CALC]` formula, `[SIM]` script, `[MEASURED]` by others, ESTIMATE, UNVERIFIED. Nothing was built. Script: [propeller.py](propeller.py), numbers: [propeller.json](propeller.json).

## Question

Can a small printed propeller replace the printed cross-flow wheel? Can it sit on the generator shaft without a belt? Does it open places with only 0.8 to 1.5 m of drop?

## Hypothesis

A propeller uses the whole drop, because the draft tube also uses the height below it. It should need 20 to 40 % less water at 2 m and make 1 m usable.

## What is known

| Test | Size and drop | Result | How far we trust it |
|---|---|---|---|
| Shinshu University, 2022, **printed** runner | 143 mm, about 0.5 m, 27 L/s (both worked out by us, not printed in the paper) | **78.5 %** between the pressure taps, gap 0.5 mm `[MEASURED]` | Good: torque, speed, flow and pressure were logged. Intake and draft tube are not included |
| Tribhuvan University, Nepal, 2014 | 135 mm, 25.3 L/s, design drop 1 m | 106.6 W on the shaft, free-running 1,058 rpm `[MEASURED]` | Power yes, efficiency no |
| Karlsruhe, 2009, abstract read | 1.5 to 2 m, 75 L/s | 55 %, after changes to the blades 74 % `[MEASURED]` | Good, but larger |
| Korea, 2019 | 380 mm, 2 m, 250 L/s | 70 % `[MEASURED]` | 35 times our power |
| BRIN Indonesia, 2025 | 130 mm, 3 blades | 72 % water to electricity | **Not used** |

**The Nepal contradiction.** 106.6 W at "57.6 %" means 185 W of water power. That is a drop of 0.745 m, not 1 m. The abstract calls the machine a "model of 185 W", so the authors may have divided by the design power. The paper never states a measured drop. Against the full 1 m it is **43 %**. The table also does not fit together: our rebuild of their design rules gives 71° for the guide vanes of both machines, the table says 71° and 77°.

**Is 72 % possible in the Indonesian test?** Hardly. With a generator of 80 % (ESTIMATE) the turbine would need 90 %. With very smooth blades we get at most 85 %, so 68 % electric `[CALC]`. The stronger argument: speed and flow grew in step, so power should have grown 3.6 times. It grew 1.55 times. At the lowest flow the same rule leaves 104 W of water power, but 174 W of electricity are reported. One reading must be wrong.

## How we tested it

`[SIM]` The model follows the water through guide vanes, runner and draft tube at 5 to 9 radii. A vortex model gives the turning by thin curved blades. Losses: friction, blunt edges, side walls, shock at the front edge, tip gap, leftover swirl, draft tube. Known cases come out right: flat plate within 1.4 %, no losses gives exactly 100 %, the energy balance closes.

![Model against two tests](propeller.png)

| Check | Deviation |
|---|---|
| Shinshu, efficiency in the working range | 3.3 points too low, nothing fitted |
| Shinshu, speed without load | 4 % too high (212 against 203, carried on from the last points) |
| Shinshu, very slow | about 18 points too high: blades stall, model not valid |
| Nepal, speed without load at the same flow | 7 % too high |
| Nepal, torque at measured flow and speed | **2.3 times too high**, and the model would need 1.5 m of drop. With the published dimensions this test cannot be reproduced |

**Two cases.** Hopeful: the machine is as good as the model. Cautious: it is as far below the model as Nepal against 1 m, a factor of 0.67. Both use a gap of 0.8 mm, openings of at least 12 mm and the same 6 % intake loss as the reference.

## Result

100 W into the battery `[SIM]`:

| Drop | Reference wheel | Propeller, cautious | Propeller, hopeful | Drive (cautious) | Tube, speed (cautious) |
|---:|---:|---:|---:|---|---|
| 0.8 m | 58 L/s, 1.3 m wide | 35 L/s | 23 L/s | direct | 160 mm, 760 rpm |
| 1 m | 43 L/s, 0.8 m wide | 27 L/s | 18 L/s | direct | 140 mm, 1,000 rpm |
| 1.5 m | 26 L/s | 18 L/s | 14 L/s | direct | 130 mm, 930 rpm |
| **2 m** | **19 L/s** | **15 L/s** | **11 L/s** | belt 1 : 0.67 | 110 mm, 1,300 rpm |
| 3 m and more | 12 L/s | none found | none found | | openings too narrow or blades too steep |

From the upper to the lower water the turbine reaches 45 to 46 % (cautious) or 62 to 70 % (hopeful). Water to battery at 2 m: 34 or 46 %, reference 27 %.

**Direct drive.** Up to 1.5 m it works with the unchanged winding: 16 to 23 V, coil 54 to 63 °C. Without load 1,365 to 1,760 rpm and at most 54 V; limits 1,814 rpm and 57 V. At 1 m only 3 % of speed is left. A new winding does not help: below 700 rpm it gives less than 100 W (82 W at 600 rpm). At 2 m the propeller wants 1,300 rpm and would run free at about 2,350. Only a belt that slows it down solves that.

**A trap.** Nepal measured 1,058 rpm at fixed flow. A stream has a fixed drop. There the same runner would reach about 1,490 rpm at 1 m `[SIM]`. Scaled to our power that is about 3,100 rpm at 2 m, not 2,200.

**Other checks** `[CALC]`

| | |
|---|---|
| Cavitation | no danger: 6.5 to 8.7 m of pressure reserve |
| Thrust | 60 to 200 N, at most 290 N. The printed end plate of the generator would sag 1.3 mm under 200 N over years, the clearance is 1.4 mm. **The runner must not hang on the generator.** It needs its own thrust bearing and a sliding coupling |
| Seal | none, if the shaft leaves the open water at the top; a water-lubricated bush below |
| Tip gap at 2 m | 1.5 mm costs 5 to 7 points of efficiency, 3 mm costs 16 to 22 |
| Draft tube cone | brings 3 to 6 points at 2 m, 6 to 7 at 1 m |
| Plain sheet blades | cost only 1 point |
| 10 % less water | 82 to 90 W |
| Half the water, same parts | the level falls, **8 to 9 W are left**. A second runner with vanes brings about 50 W in the 1 m designs; none was found for the cautious 2 m machine |

**Money.** All water parts are ESTIMATES: 800 to 940 EUR in place of 690.

| | Cost | House gains | EUR per yearly kWh | Payback |
|---|---:|---:|---:|---:|
| Reference, 2 m, 19 L/s or more | 2,205 EUR | 506 kWh | **4.4** | 17 years |
| Propeller, 2 m, enough water | 2,370 EUR | 506 kWh | **4.7** | 19 years |
| Reference, 2 m, only 12 L/s | 2,205 EUR | 321 kWh | 6.9 | 33 years |
| Propeller, 2 m, only 12 L/s, cautious to hopeful | 2,370 EUR | 411 to 506 kWh | 5.8 to 4.7 | 26 to 19 years |
| Reference, 1.5 m, only 15 L/s | 2,205 EUR | 287 kWh | 7.7 | 40 years |
| Propeller, 1.5 m, only 15 L/s | 2,315 to 2,370 EUR | 417 to 506 kWh | 5.6 to 4.7 | 25 to 19 years |
| Propeller, 1 m, 27 L/s (cautious) | 2,375 EUR | 506 kWh | 4.7 | 19 years |
| Propeller, 1 m, only 15 L/s | 2,315 to 2,375 EUR | 273 to 418 kWh | 8.7 to 5.5 | 53 to 25 years |

Solar modules stay far cheaper at 1.2.

## What decides it

**The efficiency of a home-printed turbine from upper to lower water.** At 2 m with a belt, 35.5 % needs as much water as the reference. Below that the propeller loses. In 200,000 random draws it needs less water in 94 %, but the ranges are ours. No efficiency makes it cheaper where water is plentiful.

**Weakest point of this study:** the only test the model reproduces has a specific speed of 163. The 1.5 and 2 m designs have 97 to 111, with blades up to 83° from the shaft direction. There the losses are untested. The cautious factor rests on one badly documented test.

**At home:** printing is possible, the Shinshu runner was printed. Harder are a round throat with a 0.8 mm gap, a fine screen against leaves, sand in the bush, 0.4 to 0.5 m of water above the vanes and a pool below that covers the outlet by 0.35 m. Stop and drain it in hard frost. Noise was not studied. Permit and fish protection as for the reference. One US patent on a similar turbine is listed as expired, no European member seen; this was no full patent search.

## Decision and why

**TEST, for places below 1.5 m or with too little water. Do not change the 2 m design now. REJECT from 3 m on.**

It saves 21 to 42 % of the water at 2 m, but costs 165 EUR more and is hard to run with half the water. Its real value is 1 m of drop, where the cross-flow wheel would have to be 0.8 m wide.

**The test:** print the Shinshu runner and vanes at 100 mm with a gap of 0.5 mm, add a draft cone, run it at 0.5 m of drop with 13.5 L/s from a rented pump between two tanks. Brake with a cord and a scale: about 49 W at 835 rpm would equal the original. About 200 EUR, ESTIMATE. **Stop if** less than 40 % arrives from upper to lower water, or if it runs free more than 2.4 times as fast as at its best speed at the same drop.

## Sources

Opened and read, unless marked.

- [Morii and Iio, 2022, printed propeller runner](https://iopscience.iop.org/article/10.1088/1742-6596/2217/1/012060/pdf), CC BY 3.0: the blade table may be used with credit. Hub diameter taken from the drawing
- [Adhikari et al., Nepal, 2014](https://nepjol.info/index.php/JIE/article/view/10669/8651), points read from the vector charts
- [Subekti et al., Indonesia, 2025](https://mev.brin.go.id/mev/article/download/1111/pdf), points read from the vector charts
- [Tran and Kim, Korea, 2019](https://koreascience.kr/article/JAKO201917659637625.pdf)
- [Singh and Nestmann, 2009](https://www.osti.gov/biblio/21212899), abstract only
- [US 11,002,242 B2](https://patents.google.com/patent/US11002242B2/en), summary and status only
- Faulkner, Canterbury, 1991, simplified propeller turbine, 62 % at best: *search result only*, the site refuses automated access
- Loss formulas (Howell, friction line, 2 % of work for 1 % of gap): textbook values, UNVERIFIED for this size
