# Magnet and machine technologies: what to use in this project

**Recommendation:** an axial-flux generator with a coreless stator between two magnet rotors on steel disks. Use N42 or N45 magnets in a plain alternating N-S pattern and standard shielded ball bearings. Leave out Halbach arrays, magnetic bearings, and magnetic gears.

Baseline of this study: rotor diameter 160-220 mm, 300-1200 rpm, 20 to 60 W. The final machine has 200 mm, 822 to 865 rpm and 40 to 100 W.

Labels: `[CALC]` is arithmetic in this document. `ESTIMATE` is engineering judgment that has not been checked. Nothing here has been tested physically. Sources are listed at the end.

## 1. Summary

| Technology | Decision | Main reason |
|---|---|---|
| NdFeB, N42 or N45 | **Use** | Good field, 80 °C rating, common sizes |
| NdFeB, N52 | Do not use | Slightly more field, but only a 60-65 °C rating |
| NdFeB, H or SH grades | Only if magnets run above about 70 °C | Same field, better heat margin |
| Alternating N-S poles, opposite poles facing | **Use** | Simplest pattern that drives flux straight through the stator |
| Halbach array | Do not use in the first prototype | More magnets and hard assembly; steel disks do the same job |
| Passive magnetic bearings | Do not use | Cannot be stable alone; ball bearings already lose almost nothing |
| Magnetic coupling | Optional | Useful for a sealed water drive or overload protection |
| Magnetic gear | Do not use | Many magnets and precise iron parts; a belt is simpler |
| Separate flywheel | Do not use | The steel rotor disks already smooth the speed |
| Shielded deep groove ball bearings | **Use** | Cheap, replaceable, very low loss |
| Axial flux | **Use** | Flat shape, and flat coils that can be made at home |
| Radial flux | Do not use | Needs a curved air gap and usually a laminated core |
| Coreless stator | **Use** | No cogging, no core loss, no pull between rotor and stator |
| Dual rotor, single stator | **Use** | Better field in a large air gap |
| Multi-stage | Later option | A modular way to add power if one stage falls short |
| Skewing and other cogging measures | Not needed | A coreless stator has no cogging |

## 2. NdFeB grades

Nominal values from the Arnold catalog [1]:

| Grade | Br (T) | HcB (kA/m) | HcJ (kA/m) | (BH)max (kJ/m³) | Max. temperature (°C) |
|---|---|---|---|---|---|
| N35 | 1.210 | 860 | 955 | 282.5 | 80 |
| N42 | 1.315 | 860 | 955 | 334 | 80 |
| N45 | 1.350 | 860 | 955 | 350 | 80 |
| N48 | 1.400 | 836 | 875 | 374 | 80 |
| N50 | 1.425 | 836 | 875 | 390 | 80 |
| N52 | 1.450 | 836 | 875 | 406 | **60** |
| N42H | 1.300 | 955 | 1353 | 330 | 120 |
| N45H | 1.350 | 971 | 1353 | 354 | 120 |
| N48H | 1.390 | 1011 | 1273 | 378 | 120 |
| N35SH | 1.210 | 876 | 1592 | 282.5 | 150 |
| N42SH | 1.310 | 955 | 1592 | 330 | 150 |
| N45SH | 1.350 | 979 | 1592 | 354 | 150 |

The retailer supermagnete gives slightly different figures: N42 at 1.29-1.32 T and 318-334 kJ/m³, and N52 at 1.42-1.47 T and up to 65 °C [2]. Use the data sheet of the magnets actually bought. The simulations in `01-physics-and-hypothesis.md` use 1.30 T, a slightly conservative value for N42.

- **Heat:** the standard grades lose about 0.12 % of Br per °C [1]. From 20 to 80 °C that is about 7 % `[CALC]`. This part returns on cooling.
- **Permanent loss:** magnets that stay well inside their safe range show no significant change, even after many years. Pushed too far by heat or an opposing field, they lose magnetization until they are remagnetized [3].
- **The rating depends on shape.** Thin magnets demagnetize at lower temperatures than thick ones, so the listed maximum is not a guarantee [2].
- **N52 against N42:** 10 % more Br `[CALC]`, in exchange for a lower temperature limit and lower coercivity.

**Decision:** N42 or N45 with nickel or epoxy coating. Keep the magnets below about 60 °C, which printed parts will probably require anyway (`ESTIMATE`; see the materials study).

## 3. Polarity patterns

| Pattern | Use here |
|---|---|
| N-S-N-S around each disk, with N facing S across the gap | **Use.** Flux crosses the stator straight and links the coils |
| N facing N across the gap | Do not use. The flux has to turn inside the stator, which needs an iron core |
| All poles the same way | Do not use. Coils see little change in flux, so little voltage |
| Unequal rotor and stator counts | Use for the coils, for example 16 poles with 12 coils. It gives balanced phases, not free torque |

A pattern of 16 poles and 12 coils worked in a measured coreless prototype [4]. At 600 rpm, 16 poles give 80 Hz `[CALC]`.

## 4. Halbach arrays

A Halbach array turns the magnetization step by step so that the field concentrates on one side. The air-gap field is close to sinusoidal, and back iron is not essential because the array shields itself [5]. A recent review of coreless machines reports higher torque density, at higher cost and with harder manufacturing [6].

**For this project:** possible, but not first. It needs at least twice as many magnet pieces. Neighboring pieces push each other out of position while the glue sets, and a printed disk would have to hold them without steel support. Steel back iron gives a strong field with simple parts. Reconsider it only if rotor weight becomes a problem. The gain has not been calculated for our dimensions.

## 5. Passive magnetic bearings

Fixed magnets alone cannot hold a rotor stably [7]. A ring pair that centers the shaft pushes it away along the axis, twice as strongly. Real systems add mechanical support, active control, or moving conductors.

**For this project:** do not use. The possible saving is tiny:

- Two 608 ball bearings with 50 N of load each lose about 0.07 W at 600 rpm `[CALC, with ESTIMATE for grease drag]`.
- That is under 0.2 % of 40 W. A magnetic bearing would still need a mechanical stop and would add stray fields and cost.

## 6. Magnetic couplings

Two magnet disks can pass torque through a gap or a sealed wall. A synchronous coupling turns without slip up to its limit, then slips, which protects against overload. A larger gap lowers the limit. Disk types tolerate sideways misalignment well [8].

**For this project:** optional, not in the baseline. It suits a water turbine, because the shaft needs no rotating seal. At 40 W and 600 rpm the shaft torque is about 0.85 N·m, assuming 75 % overall efficiency (`ESTIMATE`). The two disks attract each other, so the bearings must carry that axial pull. A coupling transfers energy. It does not add any.

## 7. Magnetic gears

A concentric magnetic gear has two magnet rings with different pole counts and a ring of steel pieces between them. NASA reports that designs above 99 % efficiency are possible [9]. Simulations in the original 2001 paper gave more than 100 kN·m/m³ [10].

**For this project:** do not use. It needs dozens of extra magnets, a precise steel ring, and tight gaps, which are hard to reach with printed parts. If the source turns too slowly, use a toothed belt or more poles.

## 8. Flywheels

A flywheel stores E = ½Jω² and smooths short dips. It does not create energy.

Two steel rotor disks, 200 mm across and 6 mm thick, weigh about 1.48 kg each (the final discs are 4 mm thick, so two thirds of these values) `[CALC]`:

| Speed | Stored energy | Time at 40 W |
|---|---|---|
| 300 rpm | 7.3 J | 0.18 s |
| 600 rpm | 29 J | 0.73 s |
| 1200 rpm | 117 J | 2.9 s |

**For this project:** the steel disks are enough, because the water flows steadily. The battery covers longer gaps. A heavy printed flywheel would only add a burst hazard.

## 9. Low-friction bearings

JTEKT gives a friction coefficient of 0.0010-0.0015 for deep groove ball bearings [11]. Contact seals (2RS) add drag compared with metal shields (ZZ), but keep water and dirt out better.

**For this project:** use standard deep groove ball bearings with ZZ shields in a dry module, and 2RS near water. Ceramic bearings are not worth the cost, because bearing loss is already small. The final size depends on shaft load and belongs in the mechanical design.

## 10. Axial flux and radial flux

| | Axial flux | Radial flux |
|---|---|---|
| Shape | Flat disk | Cylinder |
| Coils | Flat, wound on a simple former | Usually in the slots of a laminated core |
| Air gap | Flat, set with spacers | Curved, set by part accuracy |
| Main drawback | Strong pull between the rotors, so the disks must be stiff | Core is hard to make at home |

Axial-flux machines suit applications that need high torque in a short axial length [12]. Radial flux is more common in industry, but that advantage comes from production tooling we do not have.

**Decision:** axial flux.

## 11. Coreless stator

**Benefits:** no cogging, low rotational losses, and no iron loss [6]. The coils can be cast in resin in a printed mold.

**Costs:**
- The magnetic gap is large because it includes the full coil thickness, so more magnet material is needed.
- The field passes through the copper and causes eddy currents there. Use thin or stranded wire [6].
- Most of the heat is made in the coils, which cool poorly inside resin.

Evidence that it works: a coreless prototype at Durham University with 16 poles, 12 coils, and NdFeB magnets delivered more than 1 kW at 300 rpm, with electrical efficiency above 90 % in load tests [4]. It was 446.5 mm across, about twice our size, and the figure excludes bearing and air losses. **Our generator should not be assumed to reach 90 %.**

Hugh Piggott, who publishes plans for home-built versions, finds them easy to build and very efficient at part load. They are less efficient at full load and overheat if overloaded [13]. This is a reason to size the coils with margin above 40 W.

**Decision:** use.

## 12. Dual rotor, single stator

Magnets on both sides of the stator hold up the field across the wide gap. The two steel disks close the flux path. In a review of coreless axial-flux machines, more than 65 % used this layout [6].

The rotors attract each other strongly. The spacers and shaft carry this force, not the bearings, as long as both disks sit on the same shaft. Assembly needs jacking screws and a written safety procedure.

**Decision:** use.

## 13. Multi-stage machines

N stators can be stacked between N + 1 rotors to raise power at the same diameter [6]. Each stage adds cost, magnets, and alignment work.

**Decision:** build one stage. Keep the shaft and spacers extendable, so a second stage can be added if the prototype misses its target.

## 14. Cogging reduction

Cogging is the pull between magnets and iron teeth. Common fixes are skewed slots or magnets, slot and pole counts with a high least common multiple, and shaped poles [14]. Our simulation shows the count effect: 5 magnets against 7 give 35 small steps per turn and a peak of only 0.006 N·m, against 0.8-1.1 N·m in the other two layouts `[SIM]`.

**Decision:** nothing extra is needed, because a coreless stator has no teeth. Keep steel screws and brackets away from the moving magnets, since any fixed steel there brings cogging and drag back.

## 15. Not verified

- Prices, stock, and exact magnet data for a chosen supplier.
- The field gain of a Halbach rotor at our dimensions.
- The pull between the rotors, the coil temperature, and the generator efficiency. These belong to the detailed design and simulation stages.
- Sources marked "search result" below were read only as search extracts.

## Sources

All accessed 2026-12-23.

1. Arnold Magnetic Technologies, *Neodymium Iron Boron Magnet Catalog*, rev. 210607. https://www.arnoldmagnetics.com/wp-content/uploads/2019/06/Arnold-Neo-Catalog.pdf
2. supermagnete, physical magnet data. https://www.supermagnete.de/eng/data_table.php
3. Arnold Magnetic Technologies, *Magnetization Losses in Rare Earth Permanent Magnets*, 2022. https://www.arnoldmagnetics.com/wp-content/uploads/2022/06/AMT-Whitepaper-Magnetization-Losses-220629.pdf
4. R. Martin, *Axial Flux Permanent Magnet Machines for Direct Drive Applications*, PhD thesis, Durham University, 2007, chapter 7. https://etheses.durham.ac.uk/id/eprint/2567/1/2567_578.pdf
5. Z. P. Xia, Z. Q. Zhu, D. Howe, *IEEE Transactions on Magnetics* 40 (2004). https://eprints.whiterose.ac.uk/867/1/zhuzq9.pdf
6. M. Vatani, D. D. Lewis, J. F. Eastham, D. M. Ionel, review of coreless axial-flux machines, 2025. https://sparklab.engr.uky.edu/sites/spark/files/2026-01/2025%20IEEE%20Trans%20TTE%20UK%20SPARK%20Review%20Coreless%20Axial%20Flux%20Permanent%20Magnet%20Machines%20Electric%20Aircraft%20Propulsion.pdf
7. R. F. Post et al., Lawrence Livermore National Laboratory, 1997. https://www.osti.gov/servlets/purl/632846
8. *Machine Design*, "Torque by magnetic pull". https://www.machinedesign.com/archive/article/21827271/torque-by-magnetic-pull
9. J. J. Scheidler, V. M. Asnani, T. F. Tallerico, NASA Glenn Research Center, 2018. https://ntrs.nasa.gov/api/citations/20180005333/downloads/20180005333.pdf
10. K. Atallah, D. Howe, "A novel high-performance magnetic gear", *IEEE Transactions on Magnetics* 37 (2001) (search result). https://ieeexplore.ieee.org/document/951324/references
11. JTEKT (Koyo), bearing friction coefficients, table 8-1. https://www.jtekt.co.jp/products/bearing/en/support/bearing-knowledge/8-4000.html
12. F. Nishanth, J. Van Verdeghem, E. L. Severson, review of axial-flux machines, 2021. https://www.osti.gov/servlets/purl/1825650
13. H. Piggott, Scoraig Wind blog. https://scoraigwind.co.uk/page/8/
14. "Cogging torque", Wikipedia (search result). https://en.wikipedia.org/wiki/Cogging_torque
