# Tests of the wind version

**None of these tests has been run.** Do them in this order. The first three cost little and decide whether you should buy the rest.

## Before you buy the generator

| No. | Test | Passed when |
|---|---|---|
| W1 | **Wind at your place.** A simple wind meter on a pole, as high as you can, for at least 8 weeks in winter. Compare its mean with the nearest weather station for the same weeks | The yearly mean at 8.5 m is at least 4.5 m/s. With 4.0 to 4.5 build it only for the winter energy, below 4.0 do not build it |
| W2 | **Answers in writing.** Building office: height, distance, noise. Network operator: a wind generator that feeds the Anker battery. Insurance. Neighbors | No refusal. Rules by state: [rules.md](rules.md) |
| W3 | **Converter and Anker.** Buffer battery, converter, one input of the Anker, 4 hours | The Anker takes at least 200 W without a break. The converter stays below 60 °C and does not switch off |

If W3 fails: stop. Ask Anker and the maker of the converter. The generator would have no use.

## In the workshop

| No. | Test | Passed when |
|---|---|---|
| W4 | **Voltage of the generator**, no load, turned by a drill at 200 rpm | 21.5 V to 26 V AC between two phases (calculated 24.5 V), the three phases within 3 % of each other |
| W5 | **Turning by hand** with two phases joined | Hard and jerky. Without the bridge it turns freely, nothing scrapes |
| W6 | **Every blade:** clamp the root, hang 61 kg at 800 mm for one minute, then 19 kg at 1,000 mm for one minute | No crack, no lasting bend. A blade that cracks here would have broken in a storm |
| W7 | **Balance** of the finished rotor on its hub | It stays in every position. Weights of at most 10 g at the tip are left over |
| W8 | **Trip board** with a laboratory supply | Fires at 30.7 to 31.3 V, three times. The brake closes and stays closed until the button is pressed |
| W9 | **Controller** with a laboratory supply in place of the battery | Every rule from [electronics](electronics/README.md) acts at its value. Pull the power plug: the brake closes |

## On the mast

| No. | Test | Passed when |
|---|---|---|
| W10 | **Mast without the generator.** Tilt it up and down three times. Pull test of every anchor with the load from structure.md | Nothing bends or moves. You know every step |
| W11 | **Tail, in the workshop:** clamp the head upright, as it stands on the mast. Swing the tail by hand through its whole travel. Then weigh it as the [guide](guide/README.md#6-tail) says | It falls back from every position. 4.8 kg under the middle of the vane |
| W12 | **First day, wind below 6 m/s.** Somebody stays at the brake | The rotor charges. The brake stops it within a few seconds |
| W13 | **First fresh wind, 6 to 10 m/s** | The tail begins to turn. The current stays below 15 A on average over 10 minutes, the coils below 85 °C |
| W14 | **Noise** at the nearest window, at night, brake closed and open | Below the limit of your area |
| W15 | **30 days without a person** | No blocked tail, no loose bolt, no lamp that stands still. Then tilt the mast down and check every bolt and every blade |

**Stay out of the plane of the turning rotor. Never stand under the mast. Close the brake and wait until the rotor stands before you touch a wire.**

## Write down

Date, wind speed, voltage, current, speed, temperature. The file [test-log.csv](test-log.csv) is empty on purpose. Please publish your measurements, also the bad ones.
