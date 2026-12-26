# Technical details

[Deutsche Fassung](technical.de.md) | [Back to the guide](README.md)

[Your meter](#your-meter) | [Log it automatically](#log-the-meter-automatically) | [The script](#the-script) | [Accuracy](#how-exact-is-it) | [With solar modules](#what-a-watt-is-worth-with-solar-modules) | [New devices](#when-does-a-new-device-pay) | [Sources](#sources)

## Your meter

| Meter | What it shows | Error of one night of 8 hours | Best way |
|---|---|---:|---|
| Old, with a disc | kWh with one decimal | up to 12.5 W | two readings, or time the disc |
| Digital, no PIN | whole kWh | up to 125 W | get the PIN, or two days away from home: up to 21 W |
| Digital, with PIN | watts (P), own counter (E) with one decimal | up to 12.5 W with E | set E to zero in the evening |
| Smart meter with a gateway | the same, and values in a portal or an app | depends on the portal | use the values every 15 minutes |

This is why the common advice "read the meter in the evening and in the morning" fails with many new meters: they show whole kWh, and a quiet house needs 5 to 10 hours for one kWh. Digital meters replace the old ones in all homes step by step until 2032.

**Time the disc.** Watts = 3,600,000 / (turns per kWh x seconds for one turn). With 75 turns per kWh this is 48,000 / seconds. One turn in 300 s is 160 W. The number of turns is printed on the meter.

**Digital meter, flashlight.** Shine on the light sensor. Short means under 2 s, long means over 5 s. Some meters have a button that does the same. Menus differ a little, so use the manual of your meter.

| To do | How |
|---|---|
| Enter the PIN | two short flashes, "PIn" appears. Flash briefly again and again until the first figure is right, wait 3 s, next figure. Wrong entries do not lock the meter |
| See the watts | P, the power of the whole house. A minus means that you feed in |
| Count one night | flash briefly until E with CLr appears, then one long flash and another long flash: E is zero. Read it in the morning. On a meter for both directions this also resets the own counter for feed-in, not the billing |
| Do not delete | HIS: the daily values of the last two years |
| See old days | 1 d, 7 d, 30 d, 365 d. Look for the lowest day of your last vacation: kWh x 1,000 / 24 is the base load, exact to about 4 W. Not with solar modules |
| Send all values to a reading head | InF, long flash, "on" |

After you enter the PIN, everybody who can see the meter can read these values. Turn the PIN on again if the meter hangs in a shared hallway.

## Log the meter automatically

A reading head sits on the infrared port at the front of a digital meter, held by its own magnet. It only listens. Nothing is opened, no wire is touched, and no electrician is needed. It costs about 40 to 80 EUR, ESTIMATE from a market overview.

> [!IMPORTANT]
> We did not test this part with a real head. The settings come from the documents linked below. The logging program was tested with a program that answers like the head.

1. Enter the PIN and set InF to "on". Without it many meters send only whole kWh and no watts.
2. Buy a head for the infrared port with Wi-Fi and Tasmota, with the smart meter interface built in. The standard Tasmota program does not contain it.
3. In Tasmota open Tools, Edit Script, paste this, tick "Script enable" and save. It suits many German meters that send SML at 9600 baud:

   ```text
   >D
   >B
   =>sensor53 r
   >M 1
   +1,3,s,16,9600,SML
   1,77070100010800ff@1000,Used,kWh,Total_in,4
   1,77070100020800ff@1000,Fed in,kWh,Total_out,4
   1,77070100100700ff@1,Power,W,Power_curr,0
   #
   ```

4. No values? Turn the head by 180 degrees, check the PIN and InF, then look for your meter in the Tasmota list.
5. Write the values down with any computer in the same network. Take the address from your router:

   ```text
   python3 meter.py log http://192.168.1.50 -o before.csv
   ```

The head needs no internet. We make no printed holder: the magnet holds the head, and we found no reliable dimensions of the port.

Never leave a head on a meter that is not yours, and do not glue anything to it. The meter belongs to the company that runs it. Your load curve shows when you are at home, so keep the file to yourself.

## The script

[tools/meter.py](tools/meter.py) needs Python 3.8 or newer and nothing else. It works without the internet.

| Command | What it does |
|---|---|
| `python3 meter.py base readings.csv` | lowest and middle night, cost, comparison with the 74 houses, mean day, parts of the night |
| `python3 meter.py base readings.csv --picture day.svg` | the same with a picture of the mean day |
| `python3 meter.py compare before.csv after.csv` | the saving, and whether it is larger than the spread of the nights |
| `python3 meter.py devices devices.csv` | list of changes, the fastest payback first. The page saves such a file |
| `python3 meter.py log http://192.168.1.50` | writes the values of a Tasmota head into a file |

Add `--price 0.29` for your own price. The answers are in English. The file needs a column `time` and a column `kwh` or `watt`. German files with semicolons and decimal commas work too. Try it with [sample-readings.csv](tools/sample-readings.csv) and [sample-devices.csv](tools/sample-devices.csv).

With watts at least every 90 seconds, the script also splits the night into what never stops and what switches in a rhythm, such as a fridge. It names a device only when the runs are regular and the parts add up to what the meter counted.

## How exact is it?

**What counts as a quiet night?** For the 74 houses: the mean from 1 to 5 am, and of all nights of the year the lowest tenth. An ordinary night is higher because somebody is awake or a machine runs.

| 74 houses | 10% below | 25% below | Middle | 25% above | 10% above |
|---|---:|---:|---:|---:|---:|
| Quiet night | 93 W | 121 W | 161 W | 203 W | 236 W |
| Ordinary night | 128 W | 162 W | 214 W | 273 W | 341 W |
| Quiet night all year, share of the yearly use | 20% | 25% | 31% | 39% | 44% |

**How many nights?** We drew nights in a row from every house and took the lowest. Compared with its real quiet night the result was too high by:

| Nights | Middle case | One case in ten, more than |
|---:|---:|---:|
| 1 | 29% | 142% |
| 3 | 14% | 82% |
| 7 | 6% | 57% |

The people in these houses did not know about our three rules. If nothing big runs, the result is better.

- **The data are from 2010.** Newer fridges and televisions need less, more devices are always online. Nobody published newer measured values that we could find. One [energy company](https://www.inexogy.com/blog/grundlast-versteckter-stromfresser/) names 300 to 400 W for a house, without a source.
- **Is the evaluation right?** It gives the numbers that the study itself prints: 4.7 MWh as the mean, and about 52 W per MWh at the lowest point of the mean day.
- **Plug-in meters:** some cannot measure below 2 W. Stiftung Warentest checks this.

Do it yourself: [measured_homes.py](calculations/measured_homes.py), result in [measured_homes.json](calculations/measured_homes.json).

## What a watt is worth with solar modules

Modules already supply a part of the devices that always run, so a saved watt brings a little less. House with 3,500 kWh a year, 0.33 EUR per kWh, hour by hour over 20 years at 14 weather stations, simulated:

| House | 10 W less | 30 W less | 60 W less |
|---|---:|---:|---:|
| No modules | 29 EUR | 87 EUR | 174 EUR |
| 1 kWp, no battery | 26 EUR | 79 EUR | 157 EUR |
| 2 kWp, no battery | 24 EUR | 71 EUR | 141 EUR |
| 2 kWp, battery 2.7 kWh | 25 EUR | 75 EUR | 149 EUR |
| 4 kWp, battery 5 kWh | 20 EUR | 58 EUR | 112 EUR |

For comparison: 58 W less bring the house as much in a year, about 506 kWh, as our [water generator](../../Magnetic-Generator/README.md), whose parts cost about 2,000 EUR. That is why this guide comes first. Calculation: [value_of_a_watt.py](calculations/value_of_a_watt.py).

## When does a new device pay?

**Heating pump.** Old use = watts on the label x hours. The mean is about 5,000 hours a year, or 14 a day. A new pump takes about 40 kWh. At 0.33 EUR per kWh and 350 EUR with installation:

| Old pump | Saves a year | Paid back after |
|---:|---:|---:|
| 200 kWh (40 W) | 53 EUR | 6.6 years |
| 300 kWh (60 W) | 86 EUR | 4.1 years |
| 400 kWh (80 W) | 119 EUR | 2.9 years |
| 600 kWh (120 W) | 185 EUR | 1.9 years |

First try a lower step on the pump you have, and switch it off in summer. That costs nothing. The state pays 15% when the heating is also balanced; check the rules before you order.

**Fridge and freezer.** The German Environment Agency (Umweltbundesamt) compared keeping and replacing over 10 years:

| Working device | A new one saves money above | A new one helps the climate above |
|---|---:|---:|
| Fridge | 460 kWh a year | 240 kWh a year |
| Fridge-freezer | 560 kWh a year | 340 kWh a year |
| Freezer | 570 kWh a year | 430 kWh a year |

**Standby.** In the EU, devices sold since 2013 may take 0.5 W in standby, or 1 W with a display, since May 2025 0.8 W with a display. Devices that wait for the network may take more. If a device takes several watts, it is old, or it is online.

**The price counts too.** The mean price for homes was about 37 cents per kWh at the start of 2026, while new customers paid about 23. A new contract can bring more than all changes in this guide.

## Checks

- [test_meter.py](tools/test_meter.py): 31 checks, with sums done by hand, a made-up house whose devices are known, missing values, German files, and logging.
- [test_page.py](tools/test_page.py): 80 checks. Page and script give the same result, both languages are complete, four window sizes, no request to the internet.
- The script gave the same nights as an independent calculation for three of the measured houses. This test also showed that an earlier version named devices that did not exist. We corrected it.
- Open: no real reading head was tested, and no house was measured before and after. [Send us your measurement](https://github.com/artemsemdev/magnet-engine/issues/new?template=measured-house.yml).

## Sources

All pages were opened in December 2026.

- **74 houses:** Tjaden, Bergner, Weniger, Quaschning: Representative electrical load profiles of residential buildings in Germany, [HTW Berlin](https://solar.htw-berlin.de/elektrische-lastprofile-fuer-wohngebaeude/), CC BY-NC 4.0. Measured by IZES
- **Meters:** [Verbraucherzentrale](https://www.verbraucherzentrale.de/wissen/energie/vertraege-und-anbieterwechsel/stromzaehler-analog-und-digital-vernetzt-und-intelligent-38447), manuals of [Stromnetz Berlin](https://www.stromnetz.berlin/files/globalassets/dokumente/zahler/bedienungsanleitung_moderne_messeinrichtungen_emh_iskra.pdf), [DZG](https://cdn-matterhorn.swk.de/assets/download/DZG_DVS76_DWS76_Handbuch.pdf) and [a network company with free PIN](https://assets.ctfassets.net/xytfb1vrn7of/5wq7XgMdnqWKWcEKgQ0sA0/177bed3e451fbbd36f63cc9b89d38d45/moderne-messeinrichtung-bedienungsanleitung.pdf), PIN also in [Utopia](https://utopia.de/ratgeber/versteckte-funktion-am-stromzaehler-so-kannst-du-sie-per-pin-freischalten)
- **Reading head:** [Tasmota smart meter interface](https://tasmota.github.io/docs/Smart-Meter-Interface), [Tasmota commands](https://tasmota.github.io/docs/Commands), [example of evcc](https://docs.evcc.io/en/meters/tasmota-sml-ir-reader-for-smartmeters-e-g-hichi), [raspberry.tips](https://raspberry.tips/?p=9749)
- **Plug-in meters:** [free loan in Hamburg](https://www.vzhh.de/themen/bauen-immobilien-energie/energieberatung-hamburger-energielotsen/beratung-energiesparen-stromfresser-finden-geld-sparen), [Stiftung Warentest](https://www.test.de/Strommessgeraete-im-Test-1781202-0/)
- **Heating pump:** [Umweltbundesamt](https://www.umweltbundesamt.de/umwelttipps-fuer-den-alltag/elektrogeraete/heizungsumwaelzpumpe), [co2online](https://www.co2online.de/modernisieren-und-bauen/heizungspumpe/heizungspumpe-tauschen/). Hot water: [co2online](https://www.co2online.de/energie-sparen/wasser-sparen/warmwasserbereitung/zirkulationspumpe-warmwasser/)
- **Fridge and freezer:** [Umweltbundesamt](https://www.umweltbundesamt.de/umwelttipps-fuer-den-alltag/kuehlschrank-kleinen-tipps-unnoetigen), [Verbraucherzentrale](https://www.verbraucherzentrale.de/wohnen/kuehlen-und-gefrieren-10573)
- **Standby rules:** [European Commission](https://energy-efficient-products.ec.europa.eu/product-list/standby-networked-standby-and-mode_en)
- **Price:** [co2online](https://www.co2online.de/energie-sparen/strom-sparen/strom-sparen-stromspartipps/stromverbrauch-berechnen/)
