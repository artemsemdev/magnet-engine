# Flow simulation of the test wheels

**Question.** Does the water in the printed wheels do what our simple strip model says? The strip model misses published tests by about 13 points, and that is as much as the new nozzle promises.

**Method** `[SIM]`. OpenFOAM v2512, solver interFoam: water and air, gravity, turbulence (k-omega SST), the wheel really turns inside the housing. The outlines come from the model of the [test rig](../test-rig/README.md).

Nothing on this page has been built or measured by us.

## Rule fixed before the results

First wheel A, because others have built and measured it: 220 L/min, 2.3 m, six speeds (Jurnal Polimesin 22-6, 2024). We use three of them.

| Speed | Measured torque |
|---:|---:|
| 411 rpm | 0.71 Nm |
| 495 rpm | 0.64 Nm |
| 787 rpm | 0.26 Nm |

- **Within 15 % at 411 and 495 rpm, and torque falls with speed as measured:** the simulation may be used to compare wheel A and wheel B.
- **Otherwise:** we say so, look for the reason, and draw no conclusion about wheel B.

## Step 1: a slice through the middle of wheel A

The slice is flat. Water that leaks sideways and friction at the side walls are not in it. All torques are mean values of the last whole turn.

| Speed | Turns | Torque, simulated | Measured | Difference |
|---:|---:|---:|---:|---:|
| 411 rpm | 7 | 0.83 Nm | 0.71 Nm | +17 % |
| 495 rpm | 7 | 0.75 Nm | 0.64 Nm | +18 % |
| 787 rpm | 4 | 0.44 Nm | 0.26 Nm | +66 % |

**Result: the rule is not met.** After four turns the first two rows stood at +14 % and +13 %, which would have passed. The torque was still rising, so we let the wheel turn on until it was steady.

The authors of the measurement also simulated their wheel. Their simulation was 40 % above their own test.

## Step 2: is the calculation too rough?

Wheel A at 495 rpm. Each run started from the steady state of step 1.

| Change | Torque | Difference to the measurement |
|---|---:|---:|
| Cells 1.5 times larger (10,239) | 0.76 Nm | +19 % |
| As in step 1 (22,935 cells) | 0.75 Nm | +18 % |
| Cells 1.5 times smaller (50,461) | 0.78 Nm | +23 % |
| Time steps about 3 times smaller | 0.79 Nm | +23 % |

**Result: no.** A finer calculation moves away from the measurement, not toward it. So something real is missing.

## Step 3: does water slip past the wheel?

**Hypothesis.** The housing leaves 1 mm between each disc of the wheel and the side wall. Water can slip through there without pushing a blade. The real nozzle also widens from 45 to 80 mm just before the wheel. The slice knows neither.

**Test.** Half of wheel A in three dimensions, with the disc, the slit and the widening nozzle ([make_half.py](make_half.py)), 158,360 cells, five turns.

**Result: wrong.** 8.4 % of the water does leave past the discs, and about half of it comes back. But the torque is 0.76 Nm, +19 %, the same as in the slice with equal cells.

## Step 4: how much do the unknowns of the old test matter?

We read the nozzle opening from a printed drawing, about 0.5 mm accurate. The roughness of the printed walls is not published. Slice with 10,239 cells, 495 rpm:

| Change | Torque | Difference to the measurement |
|---|---:|---:|
| None | 0.76 Nm | +19 % |
| Nozzle opening 0.5 mm larger | 0.73 Nm | +15 % |
| Nozzle opening 0.5 mm smaller | 0.80 Nm | +26 % |
| Rough walls, grain of 0.2 mm | 0.70 Nm | +10 % |

**Result: enough to explain much of the gap.** Rough walls are the strongest candidate. The friction of bearings and seals in the old test is not published either. We may not simply pick the values that fit. The rule stays not met.

## What we conclude

- **The simulation cannot decide between wheel A and wheel B.** It shows more torque than the only good measurement, and we do not know for certain why.
- **We did run a slice of wheel B:** 586 rpm, 3.30 L/s, 1.16 Nm, at a head of 2.9 m. By our own rule these numbers are no evidence, neither for B nor against it.
- **Only the [test rig](../test-rig/README.md) can answer the question.** Its rules and its expected readings stay as they are.

**Two hints for the rig:**

1. **Smooth walls may be worth a lot.** In the slice, walls with a grain of 0.2 mm cost wheel A 6 points of efficiency. Sand the nozzle and the blades. If you have time, measure wheel A once before and once after sanding.
2. **Look at the water flow of wheel B first.** We expect 3.30 L/s at 2.00 m. The slice needs 2.9 m for the same water. If this is true, B passes only about 2.7 L/s at 2 m and gives less power. A larger wheel or a wider nozzle would then be needed.

| Wheel A: part of the water travels around with the wheel | Wheel B: the sheet wraps the wheel, the right side stays dry |
|---|---|
| ![Flow in wheel A](images/flow_A.png) | ![Flow in wheel B](images/flow_B.png) |

## Files

| File | What it does |
|---|---|
| [results.csv](results.csv) | All runs with torque, head and difference |
| [make_case.py](make_case.py) | Writes the slice as a ready case for OpenFOAM, with options for opening and roughness |
| [make_half.py](make_half.py) | Writes the half wheel in three dimensions |
| [read_case.py](read_case.py) | Reads torque, power, head and water; draws the flow |

To repeat a run you need Docker, the image `opencfd/openfoam-default:2512` and the Python packages in [requirements.txt](../../Magnetic-Generator/requirements.txt). Write a case, then start its `run.sh` inside the container with the case folder mounted as `/case`. One slice takes about an hour on two cores, the half wheel about two hours on six.
