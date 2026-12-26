# Find the hidden power use of your house

[Deutsche Fassung](README.de.md)

Some devices take electricity day and night, even while you sleep. In 74 measured German houses this was about a third of all electricity. You can find it with your meter, for free, before you spend money on solar modules or a generator.

**[Open the page, type two meter readings, see watts and money](https://artemsemdev.github.io/magnet-engine/Cheap-Energy/1-Hidden-Power-Use/)**. It works on a phone, in English and German, and sends nothing. Prefer paper? [Print the sheet](sheet/sheet-en.pdf), two pages.

![Half of 74 measured German houses take 121 to 203 W in a quiet night, the middle one 161 W](images/homes-en.svg)

| Less, day and night | In a year | At 0.33 EUR per kWh |
|---:|---:|---:|
| 10 W | 88 kWh | 29 EUR |
| 40 W, from the middle house to the best quarter | 351 kWh | 116 EUR |
| 60 W | 526 kWh | 174 EUR |

## Step 1: measure three quiet nights

| Disc and figures | Digital, before the PIN | Digital, after the PIN |
|---|---|---|
| ![Old meter with a turning disc](images/meter-disc-en.svg) | ![Digital meter with whole kWh only](images/meter-digital-locked-en.svg) | ![Digital meter with watts](images/meter-digital-open-en.svg) |

Your meter shows only whole kWh? Read the note below the list first.

1. In the evening, let nothing big run any more: washing machine, dishwasher, car charger, water boiler.
2. Last thing before bed, write down the meter reading and the time.
3. In the morning, before anybody switches something on, write them down again. If electricity heats your water: also before anybody uses hot water.
4. The morning reading minus the evening reading is the kWh of the night. **Watts = kWh x 1,000 / hours.** Example: 1.2 kWh in 8 hours is 150 W. 7 hours 45 minutes are 7.75 hours.

Do it on three nights and use the **lowest**. One night alone is often too high.

- **Your meter shows only whole kWh?** One night is too short for it. Ask the company that runs your meter for the PIN, usually free. In German it is the Messstellenbetreiber, mostly the local network company, and its name is on your bill. Or read the meter right before and right after at least two days away from home.
- **Your meter shows watts, marked with P?** Read them at night, a few times within an hour, and use the value in the middle: for 160, 165 and 230 W this is 165 W. The meter also knows the past: the lowest day of your last vacation shows the base load. [How to find it](technical.md#your-meter).
- **You have solar modules and no battery?** Read the meter before it gets light. Use the value 1.8.0 (from the grid), not 2.8.0 (fed in).
- **You have a house battery?** Then the meter stands still at night. Read the use of the house in the app of the battery.

## Step 2: find the devices

- **With a plug-in power meter** between socket and device. Consumer advice centers (Verbraucherzentrale) lend them, often free. Measure a fridge or freezer for several days.
- **With the watts on your meter:** read, pull one plug, wait a few seconds, read again.
- **Still something missing?** Read [what must stay on](#what-must-stay-on) first. Then switch off one circuit breaker after the other and watch the watts on the meter. Often hidden: heating pump, ventilation, doorbell, garage door, antenna amplifier.

Write everything into the [page](https://artemsemdev.github.io/magnet-engine/Cheap-Energy/1-Hidden-Power-Use/) or the [sheet](sheet/sheet-en.pdf). It shows how many watts are still hidden.

## Step 3: change what pays

| Find | What to do | What it brings |
|---|---|---|
| TV, receiver, console with several watts in standby | power strip with a switch | 10 W for 20 hours a day: 24 EUR a year |
| Old heating pump, over 200 kWh a year | new one, 300 to 400 EUR with installation. In a rented home, ask the owner | from 300 kWh a year: paid back after about 4 years |
| Hot water circulation pump that runs day and night | timer. Ask your installer about the hours, because of the hygiene of the water | depends on the pump: 30 W all year cost 87 EUR |
| Fridge or freezer that still works | keep it. 7 °C and minus 18 °C are enough | a new one pays only above 460 kWh a year (fridge), 560 (fridge-freezer), 570 (freezer) |
| Router and Wi-Fi | switch Wi-Fi off at night in its menu, if nobody needs it | measure it |

Then measure three nights again. That is the proof.

## What must stay on

- Medical devices, alarm systems, pumps against flooding, frost protection.
- Ventilation: ask first, it may protect the house from mold. The router may carry the phone, the emergency number 112 and a personal alarm button.
- Before you switch off a breaker: shut computers down. Switch the freezer back on after a few minutes. Do not unscrew old screw-in fuses.
- Never open the meter or anything with a seal. Work on the wiring is for an electrician.

## How sure is this?

| | |
|---|---|
| Night use of 74 houses | **Measured** by a field test in 2010, evaluated for this project. All are in one region, apartments are not included |
| Money, payback | Calculated. Your own price and your own watts decide |
| Page and script | Tested against each other and against sums done by hand |
| A house measured before and after with this guide | **Not yet.** [Send us yours](https://github.com/artemsemdev/magnet-engine/issues/new?template=measured-house.yml) |

**Want more?** [Technical details](technical.md): how to enter the PIN, log your meter automatically, accuracy, the script, what a watt is worth with solar modules, all sources.
