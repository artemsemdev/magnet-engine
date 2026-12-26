# The artificial stream: can several rams feed our own waterfall?

A ram lifts water without electricity. So why not put several of them under a pond, lift the water into a tank at 10 m, let it fall through pipes past wheels and generators, and start again? We calculated this plant completely, looked for what is missing, and turned it into a version that works.

> [!IMPORTANT]
> **In a circle it stops after about three minutes. With a real stream the same plant gives 87 W day and night with one ram.** Everything here is calculated `[CALC]` or simulated `[SIM]`. Nothing was built.

![The circle and the version with a stream](scheme.png)

## The idea as a hypothesis

The ram works for free. With enough rams, a tank at 10 m, and wheels on the way down that also drive pumps, the water comes back up and energy is left for the battery.

**The hidden mistake:** the ram needs no electricity, but it is not free. It pays with water. With 4 m of drop it takes 6.13 L/s, lifts 1.74 L/s, and lets 4.40 L/s run out below. In a stream nobody has to bring these 4.40 L/s back. In a circle somebody must.

## Test 1: how many rams?

The pond is 4 m above the rams, the tank at 9.8 m, the generators stand at the bottom `[SIM]`. Losses in the pipes to and from the tank are not counted, which favors the idea.

| Rams | Water | Pond empty after | Into the battery |
|---:|---:|---:|---:|
| 1 | 1 m³ | 163 s | 4.0 Wh |
| 1 | 10 m³ | 27 minutes | 40 Wh |
| 3 | 10 m³ | 9 minutes | 40 Wh |
| 10 | 10 m³ | 163 s | 40 Wh |
| 10 | 100 m³ | 27 minutes | 400 Wh |

**More rams only empty the pond faster.** The energy stays the same, because it was in the pond from the beginning: 10.9 Wh in 1 m³. If the generators stand at the height of the pond and their water runs back, 100 L become 28, then 8, then 2.

## Test 2: wheels on the way down that drive pumps

All energy goes into the pumps, nothing into the battery. To run at all, more than 100 L of 100 would have to come back `[CALC]`

![Liters that come back](result.png)

- **With real parts the best plant brings back 43 L of 100,** with very good industrial parts 76 L.
- **More wheels do not help.** Five wheels one below the other share the same height. Each gets a fifth.
- **The funnel does not help either.** Turning water has its energy from the same height.
- **Without any losses exactly 100 L come back,** and the battery has got nothing.

200,000 random plants with other heights, up to four rams in a row, and the wheel anywhere between the ground and the tank: at best 78 % with losses, 100 % without any, never more.

**Why it can never be more.** 100 L that fall 4 m give 3,924 J. To bring 100 L back up 4 m takes 3,924 J. Pipes, rams, wheels and pumps between them can only take something away.

## Test 3: what exactly is missing?

For one ram, so that the circle keeps running `[CALC]`

| | |
|---|---:|
| Power that the water needs to come back up | 241 W |
| The same with a small real pump, 45 % (ESTIMATE) | 535 W |
| What the generator gives | 88 W |

So the circle needs an outside source six times as strong as itself. Even without rams, with a pump straight into the tank, 371 W would go in and 88 W come out. Two sources can bring water up for free: **a stream,** where rain and sun have already done it, and **solar modules.** We looked at both.

## The version that works: with a stream

The pond is filled by a stream, and the waste water runs on. Nothing has to go back up.

**The drop does not have to be in one place.** A pipe along a gentle slope collects it. This is the real artificial stream `[CALC]`:

| Slope of the ground | One ram, 6.1 L/s | Two rams, 12.3 L/s |
|---:|---|---|
| 2 % | 217 m of DN 160 | 219 m of DN 200 |
| 3 % | 142 m of DN 160 | 143 m of DN 200 |
| 5 % | 89 m of DN 125 | 89 m of DN 160 |
| 10 % | 44 m of DN 110 | 43 m of DN 160 |

At its end stay 4 m of drop. The losses in the pipe and 0.1 m for the screen are counted.

**The plant** `[SIM]`

| | One ram | Two rams |
|---|---:|---:|
| Drop | 4 m | 4 m |
| Stream, day and night | 6.1 L/s | 12.3 L/s |
| Water at 0.96 bar, as strong as from 9.8 m | 1.74 L/s | 3.47 L/s |
| Drive pipe, one for each ram | 110 mm, 10.4 m | 110 mm, 10.4 m |
| Generators | 1 | 1, with [cooled coils](../ram-prototype/studies/more_watts.md) |
| **Into the battery** | **87 W** | **161 W** |
| House gains in a year | 458 kWh | 800 kWh |
| Parts, without the supply pipe | 2,401 EUR | 3,658 EUR |
| Parts pay back after | 24 years | 18 years |

**The tank at 10 m is not needed.** The air vessel of the ram holds the same pressure at ground level. A tank would store very little: 1 m³ at 9.8 m brings 14 Wh into the battery, about one phone charge. For one night with 100 W it would take 85 m³.

**If a hill of 10 m is there already,** a small open tank on it has one advantage: when it is full, it runs over, and the pressure cannot rise. Then the pipe down matters:

| Pipe down, 1.74 L/s | Steep, 60° | 30° | 15° | 5° |
|---|---:|---:|---:|---:|
| 50 x 4.6 mm, height left of 9.8 m | 9.3 m | 8.9 m | 8.0 m | 4.4 m |
| **63 x 5.8 mm** | 9.6 m | 9.5 m | 9.2 m | 8.0 m |

**There is no magic angle.** Only the height counts. A flat pipe is longer and loses more by friction, so take the shortest way and 63 mm.

**One generator is enough for one ram** `[SIM]`: one gives 88 W, two side by side 88 W, two one below the other 81 W, three 75 W, because every further machine loses about half a meter of height. More machines share the same water.

## With the same stream there is something cheaper

| 4 m of drop | Rams | [Wheel with belt](../concept.md) |
|---|---:|---:|
| 6.1 L/s | 87 W, 2,401 EUR | 71 W, 1,486 EUR |
| 12.3 L/s | 161 W, 3,658 EUR, 18 years | 140 W, 1,624 EUR, **8 years** |

The ram is ready to build. The wheel still needs drawings and its [test](../test-rig/README.md). From about 12 L/s the wheel is clearly the better machine.

## Without a stream

The sun can lift the water, and then the circle really runs. But the detour costs four fifths of the electricity. The same four extra solar modules `[SIM]`, [20 years of weather](../calculations/loop_sim.py):

| | House gains in a year |
|---|---:|
| Pump, tank of 1 m³, generator | 134 kWh |
| **Straight into the battery** | **624 kWh** |

**So without a stream: modules and battery, no water.** 760 EUR, paid back after 4 years.

## The check from outside

A separate check took the side of the inventor. It built its own simulation, before it saw ours, and tried to get more than 100 % back. It did not succeed: at best 65 % with real parts, 88 % with industrial ones, exactly 100 % without losses. The 65 % belong to a plant that lifts the water only a little above the pond, which is of no use for a generator.

It also found small faults in our scripts. We recalculated and corrected them:

| Fault | Before | Now |
|---|---:|---:|
| Loss in the pipe that brings the water back was missing | 44 L | 43 L |
| Wheel without a ram was counted too weak, 40 in place of 70 % | 22 L | 36 L |
| Wheel for comparison got rounded water, 4 m, one ram | 70.5 W | 70.9 W |
| Ten rams on 1 m³: their pipes alone hold 0.77 m³ | | now 10 m³ |

None of them changes the result.

## Decision

1. The circle is rejected. It is not a question of better parts or more rams.
2. With a stream and 4 m of drop, also collected along a slope: build [one ram module](../ram-prototype/README.md) and measure it, or wait for the drawings of the wheel.
3. Without a stream: four more solar modules.

## Try it yourself

For about 28 EUR a check valve, a ball valve, a hose and two buckets show it at home. From 10 kg of water 2 to 3 kg come back after the first round, about 0.7 kg after the second. [How to do it](../ram-prototype/studies/closed_loop.md#try-it-yourself)

## How sure are we?

| Statement | How sure |
|---|---|
| The circle cannot run by itself | Certain. Conservation of energy |
| How fast the pond is empty | Likely, our own ram model |
| 87 W with one ram at 4 m | Likely, 77 to 95 W, but no ram of this kind was ever built and measured |
| Length and size of the supply pipe | Likely for a straight pipe. Every bend, leaf and air bubble costs a little more |
| Prices | Mostly ESTIMATES |

A stream needs a permit in Germany before anything is built.

## Files

[plant.py](plant.py) circle, pipes, generators, version with a stream, results in [plant.json](plant.json). [wheels.py](wheels.py) wheels that drive pumps, results in [wheels.json](wheels.json). [pictures.py](pictures.py) draws both pictures. Together about 15 seconds. The 88 W of the tests are counted at the generator box, the 87 W of the plant at the battery, after the cable.

© 2026 Artem Semenov, [Magnet Engine License](../../LICENSE)
