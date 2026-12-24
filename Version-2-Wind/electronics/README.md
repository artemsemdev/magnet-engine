# Connection box, buffer battery and controller

Nothing here has been built or tested. All values are calculated `[CALC]` or simulated `[SIM]`.

![Schematic](schematic.png)

## Why a buffer battery and a converter

- The wind changes every second. The buffer battery holds the voltage steady, so the rotor always finds a load and runs near its best speed. No electronics have to search for the best power.
- The converter is isolated and limits its current to 12 A. The Anker sees a steady 24 to 28 V, like a small solar module. Set it by phone as a **power supply with 28.0 V**, not as a charger. **The 60 V limit of the Anker cannot be reached.**
- The battery takes in more than one full charge a day. A lead battery would be worn out in less than a year, LiFePO4 is made for it.
- **Not confirmed:** Anker describes its inputs for solar modules only. A steady source with a current limit is close to the laboratory supply of the published tests, see version 1. Test W3 decides before you buy the generator parts.

## Protection, step by step

| What goes wrong | What happens | Highest voltage `[SIM]` |
|---|---|---:|
| Anker and buffer are full | The dump load takes the energy, the rotor stays loaded | 28.7 V |
| Dump load fails too | Above 29 V the controller closes the brake | 29.5 V |
| The management of the buffer battery disconnects | The voltage jumps. Within microseconds the trip board loads the generator with 1 ohm, then relay K3 closes the brake. Without the battery the controller has no power, so the brake stays closed until you press the button | 31 V, set |
| Controller hangs or has no power | No power: the brake closes by itself. It hangs: the trip board acts at 31 V | 31 V, set |
| The brake does not close after a trip | Fuse F3 blows within seconds, so the trip resistor cannot start a fire. Only the tail limits the rotor now | |
| No wind for many days | A small mains supply keeps the buffer battery at 25.6 V, so the controller never runs out of power | |
| Cable between generator and box breaks | The rotor runs free. Only the tail limits it now: up to 780 turns a minute in steady wind, 962 in a storm. Blades and discs are calculated for 1,200 | none in the box |
| Storm of 22 m/s | The tail turns the rotor out of the wind | 28.7 V |

22 cases were simulated in gusty wind with a step of 10 ms, with the resistance of the cable to the house: `controller_sim.py`. Apart from the trip board, which is taken as acting at its set value, no case went above 29.5 V or 25 °C at the coil.

## Build the box

1. Steel cabinet IP66, 400 x 300 x 150 mm, at the foot of the mast, in the shade. Screw a 3 mm aluminum sheet to the inside of a side wall. On it: bridge D1, diode D4, trip resistor R2, thyristor Q2. **Fuse F3, 10 A slow, sits in front of R2.** Check F3 and D4 every year. Use insulating pads where a part has a live back.
2. Wire the box as drawn. `netlist.csv` names every connection. Phases with 4 mm², battery side with 10 mm².
3. The dump load R15 hangs outside in a cage of perforated steel, on stone or steel, at least 50 cm from anything that burns. Two wire-wound tube resistors of 5 ohm and 300 W, side by side. **They get hotter than an oven, up to about 300 °C.** Do not use flat resistors that need a heat sink: 318 W make every simple plate too hot.
4. Set the trip board before the generator is connected: laboratory supply with a current limit of 0.5 A at the capacitors, raise the voltage slowly, turn RV1 until the thyristor fires at 31.0 V. Repeat three times, 30.7 to 31.3 V is good. Switch the supply off after every firing.
5. **Order the brake contactor without the Auto-On-Off lever** (Finder 22.34.0.024.4620, not 4640). In the position ON the lever holds the contacts open, and there is no brake at all. The brake has two contactors with their closed contacts in parallel, because up to 85 A flow for a fraction of a second. A resistor of 220 ohm with a capacitor of 2,200 µF in front of each coil saves energy: full voltage to switch, half of it to hold.
6. After every firing K3 must hold the brake closed until you press the button S1.
7. Controller, relays and lamp get their 24 V from the small converter U5, not from the battery. The LOGO! allows at most 28.8 V, the battery can reach 29.5 V.
8. In the house, next to the battery: mains supply U6, set to 26.0 V before it is connected, then diode D8 and fuse F4. It hangs on the backup socket of the Anker. Fuse F1 sits at the plus pole of the battery.
9. **First connection to the generator:** the three phases are joined at the mast foot. Wire the box, leave its power off: now K2 also joins them. Only then remove the joint at the mast foot. Never open both.
10. Steel cabinet, mast and generator frame go to an earth rod. An electrician decides. Plus and minus are never earthed.

## Settings of the controller

LOGO! 12/24RCE. The battery voltage comes through 33 and 10 kohm: 1 V at the input stands for 4.76 V.

| Rule | Input | On | Off |
|---|---|---|---|
| Q1 converter | I7 voltage | above 27.0 V (5.67 V) for 1 min | below 25.8 V (5.42 V) for 10 s |
| Q2 dump load | I7 voltage | above 28.2 V (5.93 V) at once | below 27.0 V (5.67 V) for 30 s. The cable to the battery adds up to 1 V; with a small gap the relay would chatter |
| Q3 brake open | | as long as no rule below closes it | |
| close: voltage | I7 | above 29.0 V (6.09 V) for 1 s | |
| close: broken input | I7 | below 22 V (4.62 V) for 5 s | |
| close: speed | I4 pulses | above 45 pulses a second (340 rpm) for 2 s | |
| close: heat | I8 and I1 | above 4.05 V (85 °C) or below 0.03 V (broken sensor). At -30 °C a good sensor still gives 0.04 V | |
| open again | | after 30 min; after the 4th brake in 24 h only with the button S1 | |
| Q4 lamp | | **blinks slowly when all is well** | dark or steady: look after it |

The lamp blinks on purpose. If the controller hangs, the lamp stands still, and you notice it.

**After a loss of power the brake stays closed until somebody presses the button.** Program it with the start flag of the LOGO!. Look at the machine first, then press.
