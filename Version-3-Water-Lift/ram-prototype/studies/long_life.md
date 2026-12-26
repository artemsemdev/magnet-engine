# Which pipe lasts 10 years, which valve lasts 1 year?

Labels: `[CALC]` formula, `[SIM]` script, `[MEASURED]` by others, ESTIMATE. Nothing was built or tested by us. Script: [long_life.py](long_life.py), all numbers: [long_life.json](long_life.json). Input: the module as it was on December 26, 2026.

> [!NOTE]
> **What we changed after this study.** The high peaks of model B below were a mistake of the calculation: they grew with every finer step, and vanish when the soft rubber is counted ([e5_module.json](../proof/e5_module.json)). The tube around the rod became 14 x 2 in place of 12 x 1.5, because [our second calculation](../proof/e4d_valve_hit.py) still found 24 MPa. And the discs no longer shut together: the starter magnet lets valve 1 shut last. This valve now takes the hard hit alone, so its rod is changed every 6 months.

## Question

The ram beats 81 times a minute. That is 43 million beats a year and 430 million in 10 years. At the fastest setting it is 570 million. Which drive pipe survives 10 years, and which valve parts survive 1 year, without making the module much more expensive?

## Hypotheses

1. The thin PVC pipe is strong enough for one beat, but not with a clear margin for 430 million.
2. A stiffer pipe pumps more.
3. The rubber is the weak point of the valve, not the steel.
4. The hit is small if all four discs shut together.
5. Zinc paint is enough for a lid that is always wet.

Results: 1 is right. 2 is wrong. 3 is only half right, **the stem and the printed cage break before the rubber**. 4 is right but cannot be relied on. 5 is wrong.

## What is known

**Pipes**

| Source | What it says | Ends at |
|---|---|---:|
| PIPA POP101, rule for PVC | PVC-U may swing by 0.38 of its nominal pressure, the same from 2.5 to 10 million beats. PVC-O 0.41, PVC-M 0.25. Fittings are weaker, tees worst | 10 million |
| PIPA POP010A, rule for PE | PE100 may swing by 0.68 at 10 million and 0.57 at 50 million | 50 million |
| Thesis, Cape Town 2008 | How fast cracks grow in PVC-U. Quotes a pipe maker with a limit of 5 MPa | 0.4 million |
| Whittle and Teo, summary | Cracks in PVC-U and PVC-M do not grow below a threshold of about 0.3 MPa√m at 20 °C, tested by bending a turning bar | not told |
| Samat and others 2008, summary | The threshold of PVC-U is the same from 1 to 20 beats a second, and higher in water. So a fast test is fair | |
| Warwick TR13 | A plastic drive pipe needs 3 x the delivery pressure as nominal pressure | rule of thumb |
| Barnett, home-made ram | PVC drive pipe of 1½ inch in use for 12 years. Beats not counted | one case |

**No source goes to 430 million beats.** Every pipe needs a guess beyond the data: x 11 for PE, x 57 for PVC. For GRP and PP we found no usable numbers.

**Rubber in real rams.** Nobody publishes a test with counted beats. We have statements of builders:

| Source | Life of the rubber |
|---|---|
| Warwick WP33, 1991, design aim | "steel components have a 10 year life and rubber components last approximately 6 months" |
| Warwick TR12, demand on a good delivery valve | 6 months at least |
| Lowimpact.org | "maybe every couple of years", sooner with sand |
| German well forum | a narrow metal edge crushed the ring in a very short time |

**What Warwick learned the hard way** (TR12, TR14): washers cut into the rubber. Stems wore and wobbled until a second guide was added. Over-tightened bolts split the rubber. A second locknut did not hold well. In the delivery valve two layers of 3 mm pumped best. The parts that failed were rubber discs and valve stems.

## How we tested it

`[SIM]` The ram model ran with five pipes, 18 random draws each. We used two models of the closing disc, because nobody knows which one is right. **A:** the disc sweeps through the water. It fits two measured rams better. **B:** the disc also pushes water. It obeys the law of volume, but shuts too slowly compared with the measured rams. Every result below shows both, A first.

`[CALC]` The hit becomes a force in two ways: a formula, and step by step in time. The second way knows the rubber, the water in the last gap, the bending disc and the stem.

| Check | Ours | Should be |
|---|---:|---:|
| Example of the thesis, beats to break | 41,024 | 41,000 |
| Example of the PE rule at 2 million beats | 0.82 | 0.8 |
| Hit without losses, step by step against formula | 1,789 N | 1,789 N |

This checks our formulas, not the ram.

## Result

![Pipe and valve against their limits](long_life.png)

### The pipe

Hoop stress = swing x (outside - wall) / (2 x wall). The swing runs from -3 m to the peak when all discs shut at once at a gap of 5 mm. That is the hardest case.

| Pipe | Delivers `[SIM]` | Swing, bar | Hoop, MPa | Allowed after 10 years, bar | Margin |
|---|---:|---:|---:|---:|---:|
| PVC-U 4.2 mm, PN 10, today | 0.70 / 0.77 L/s | 2.83 / 3.27 | 3.6 / 4.1 | 0.38 x 10 = 3.80 | 1.34 / 1.16 |
| **PVC-U 6.6 mm, PN 16** | 0.73 / 0.75 | 3.22 / 3.94 | 2.5 / 3.1 | 0.38 x 16 = 6.08 | **1.89 / 1.54** |
| PE100 6.6 mm, PN 10 | 0.68 / 0.75 | 2.57 / 2.80 | 2.0 / 2.2 | 0.436 x 10 = 4.36 | 1.70 / 1.56 |
| PE100 10 mm, PN 16 | 0.70 / 0.73 | 2.83 / 3.26 | 1.4 / 1.6 | 0.436 x 16 = 6.98 | 2.47 / 2.14 |
| Stainless 2 mm | 0.76 / 0.84 | 3.59 / 4.62 | 10 / 13 | not clear, see below | |

- In normal beats the PN 16 pipe has a margin of 3.0 / 1.9.
- **Stiffness hardly changes the water.** It raises the peaks. A stiff pipe loads lid and concrete more.
- **Scratches count.** The thesis assumes a flaw of 0.3 mm in every new PVC pipe. If we take only half of the published threshold, 0.15 MPa√m, a flaw of 0.27 to 0.37 mm grows in the PN 10 pipe. In the PN 16 pipe it must be 0.45 to 0.67 mm.
- **The whole 10 years rest on this threshold.** Without it even the PN 16 pipe would last only 11 to 22 million beats. The rule of PIPA and the measured threshold say that it exists.

**Side effect of the thicker pipe:** the usual peak rises by 7 / 16 %. The lid keeps a margin of 1.59 / 1.38 at a gap of 7 mm, but only 1.49 / 1.19 at 5 mm. We ask for 1.35. So **keep the magnet gap at 7 mm or more.** For the concrete the margin falls from 1.33 / 0.87 to 1.24 / 0.75. Below 1 a crack may come after years, and the steel bars have to carry. In model B this is already a problem with today's pipe.

### The hit

**The disc that shuts last takes nearly everything**: 3.5 / 2.2 J, at the hardest 3.8 / 2.7 J. The other discs are already shut, so all the water rushes to the last one. If all four shut together it is 2.1 / 0.7 J. The 0.3 J from the other assumption is too kind.

| Hardest hits | Today | New | Allowed |
|---|---:|---:|---:|
| Energy | 3.8 / 2.7 J | 4.2 / 3.0 J | |
| Force on the rubber | 3,800 to 4,800 N | 3,100 to 4,500 N | |
| Pressure in the rubber | 2.9 to 3.7 MPa | 1.6 to 2.4 MPa | nobody knows |
| Squeeze | 20 to 25 % | 13 to 18 % | nobody knows |
| **Stem M8, swing** | **43 to 67 MPa** | **15 to 20 MPa** | 27 if all hits are alike, 15 if they are mixed |
| Disc of POM, swing | 22 to 29 MPa | 13 to 18 MPa | 27 |
| **Printed cage** | **5 to 14 MPa** | **1.2 to 2.9 MPa** | 4, ESTIMATE |

By hand: a rubber ring 75 / 63 x 5 mm has 3,420 N/mm. Force = √(2 x stiffness x energy). 4.2 J give 5,360 N, 0.3 J give 1,430 N.

- **Today's stem has no tight joint.** The rubber lies inside the clamp, so the thread carries the whole pull. The design curve of Eurocode 3 gives it 0.3 to 1.3 million beats, that is **3 to 11 days**. The curve is careful, a real stem may last some weeks. It will not last a year.
- **The new stem is tight, steel on steel.** The tube around it takes 58 % of the pull. It passes for equal hits. It does not pass the stricter limit for mixed hits. So new rods every year, they cost little.
- **Are our stiffness values right?** With the rubber up to 2.5 times stiffer in a hit and the plastic 20 % softer or stiffer, today's stem sees 30 to 85 MPa, the new one 11 to 30 MPa. Today's stem fails in every case. The new one just misses the limit of 27 in the worst case.
- **Today's cage** has only 3 mm of rubber when a valve opens. Printed ASA broke at 8 MPa after 1 million bends `[MEASURED]`.
- **Guide:** one bush of 20 mm feels 6.6 N for each N at the disc. Two bushes feel 3.0 N. Wear about 0.08 and 0.03 mm a year in clean water, ESTIMATE. Sand can multiply it.
- **The delivery valves** are hit with only 0.15 J. Their stems see 17 MPa today and 7 MPa when tight.

**What limits the hit?** A wider seat works: 80 instead of 75 mm lowers the energy per cm² by a quarter and costs no water. A shorter stroke works too, but at 12 mm a fifth of the water is lost (earlier run, not in the script). A lighter disc helps little, a third of the moving mass is water. The cushion of water in the last 0.1 mm takes up to a fifth of the force.

### The lid

ISO 12944-5 asks for a total of 360 µm of zinc primer and epoxy for "high" life under fresh water, and 500 µm for "very high". Epoxy without zinc primer needs 400 and 600 µm. Water-based paint is not suitable. Zinc paint alone does not meet that. Hot-dip zinc loses 10 to 18 µm a year in lakes and locks and far more in a stream, so 85 µm last perhaps 5 to 8 years.

Without paint the steel has no endless limit any more. In the best case the lid lasts 3 years at 2.6 bar and 11 years at 1.75 bar `[CALC]`. Rust pits make it shorter.

## Ideas we rejected

| Idea | Why |
|---|---|
| Stainless pipe 114.3 x 2 | 69.30 EUR a meter, five times the price. Highest peaks. The weld seam allows 14.6 MPa in the worst class, the hoop alone has 13 |
| PVC-O pipe | Good rule (0.41), but it cannot be glued |
| GRP and PP pipe | No numbers found that go far enough |
| Stem M10 | The nut does not fit through the ring magnet |
| Discs of 85 mm | Only a little gentler for the rubber, 0.19 instead of 0.22 J per cm², but heavier hits. And only 8 mm left to the wall of the chamber |
| 10 mm of rubber on top of the hub | The magnet could not come closer than 12 mm |
| Four discs tied together | Smaller hits, but the highest peaks, and one stone between disc and seat stops all four |
| Trust in equal tuning | Already 5 % of difference brings the full hit back `[SIM]`, earlier run |

## Decision and why

**CHANGE THE PIPE, THE FOUR WASTE VALVES AND THE PAINT.** About 130 EUR more, 15 % of the module. Half of that is for paint and blasting.

| Part | New | Extra cost | Expected life |
|---|---|---:|---|
| Drive pipe | PVC-U 110 x **6.6 mm, PN 16**. Same outside size, so couplers and form stay. Best as one 5 m length without joints | 16 EUR in pieces, 6 EUR plus freight in one length | 10 years, likely |
| First joint | 250 mm **outside** the block, so the pipe can be changed without breaking concrete | 0 | |
| Waste discs | POM **80 x 12 mm** instead of 75 x 10 | 4 EUR, ESTIMATE | 2 years, then look |
| Rubber | **Two layers of 5 mm NR/SBR with fabric**, 65 Shore | 27 EUR for 1 m², enough for many years | 6 to 24 months |
| Stem | M8 stays. **Tube 12 x 1.5** as sleeve, and a second piece of it **through disc, rubber and rubber washer**, 0.5 mm shorter than this stack. Holes 12.2 mm. Tighten to about 8 Nm, ESTIMATE. One lock nut with thread lock instead of two nuts | 6 + 6 EUR, ESTIMATE | 1 year, then new rods |
| Under the washer | a washer of rubber between steel washer and valve rubber | 0 | |
| Guide | hub 40 mm higher, **two bushes** 12 / 14 x 20 | 8 EUR, ESTIMATE | 2 years, then measure |
| Soft stop | **5 mm of rubber below the steel washer**, 3 mm on top as today. Drill the steel washer to 12.5 mm | 0 | 1 year |
| Cage | ribs 12 mm wide and 30 mm high instead of 8 and 21. ASA | 0 | 1 year, spare on the shelf |
| Plates | blasted, then **two-part epoxy for steel under water, 500 µm** | 40 + 25 EUR | 5 to 10 years, look every year |
| Gap | 7 mm or more | 0 | |

Delivery valves: only the tight stem and the rubber washer. Keep disc and cage.

**Why PVC and not PE?** PE has the better evidence and the lowest peaks. But it costs 148 EUR more instead of 16, and it needs a clamp coupling. **PE100 110 x 6.6 is plan B.** Take it if the first pressure reading shows usual peaks above 2.1 bar, because then concrete and lid need the softer pipe.

**One year for the rubber is not proven.** Change it after 6 months, until you have your own numbers. A set costs about 2 EUR.

## Two cheap tests

**Pipe, 6 weeks, about 40 EUR, ESTIMATE.** Cut three rings, 40 mm wide, from the real pipe: one plain, one with a razor cut 1 mm deep inside, one with a glued coupler. An eccentric on a motor of 1,400 rpm squeezes the ring under water by 0.47 mm more and less, 70 N. Keep it always a little squeezed, and put the cut under the plate. That gives 4.0 MPa, more than the 2.5 to 3.1 MPa of the ram.
- 2 million beats a day, 85 million in 6 weeks.
- The crack in the cut ring is pushed twice as hard as a normal flaw in the ram. That counts like 10 times as many beats `[CALC]`. If it does not grow, the threshold is real for this pipe.
- **If the plain or the glued ring cracks, stop the PVC plan and take PE.** If only the cut ring cracks, repeat it with a cut of 0.3 mm. That is like service.

**Rubber, 8 weeks, in the ram itself, no cost.** Fit the four waste valves differently: NR/SBR and EPDM, one layer and two. Change places every week, because the last disc to shut gets the hits. A phone film in slow motion shows which one it is. Each week measure the depth of the groove and weigh the dry rubber to 0.01 g. After 8 weeks and 6.5 million beats draw a line to 43 million. **Pass: less than 1 mm of groove after 1 year on that line, and no crack.** A line is a guess, rubber can fail suddenly. So go on looking every month.

**Faster:** a cam that throws one valve against a plate 10 times a second, under water, at 3 to 4 m/s. 43 million hits take 50 days. About 60 EUR, ESTIMATE.

## How sure are we?

| Statement | How sure |
|---|---|
| Stiffness of the pipe hardly changes the water | Likely, both models agree |
| PN 16 is safer than PN 10 | Certain |
| PN 16 lasts 430 million beats | Likely, but beyond all published tests |
| Today's stem breaks within weeks | Likely, if the hits have more than 1 J. At 0.3 J it would hold with 18 MPa |
| New stem lasts a year | Likely |
| Printed cage lasts a year | Open. Our limit is an ESTIMATE |
| Rubber lasts a year | Open, the largest gap |
| Peaks and hits | A factor of 1.6 between our two models. **Measure the peak pressure first** |
| Wear of the guide | Weak, the wear constant is an ESTIMATE |

## Sources

Opened and read, unless marked. Prices with VAT, December 26, 2026.

Pipes
- [PIPA POP101, PVC pipes under changing pressure, 2018](https://pipa.com.au/wp-content/uploads/2020/10/PIPA-POP101-PVC-Pressure-Pipes-Design-for-Dynamic-Stresses-Issue-1.4.pdf)
- [PIPA POP010A, PE pipes under changing pressure, 2010](https://pipa.com.au/wp-content/uploads/2020/10/PIPA-POP010A-Part1-Polyethylene-Pressure-Pipes-Design-for-Dynamic-Stresses-Issue-5.1.pdf)
- [PE100+ Association on fatigue](https://www.pe100plus.com/PE-Pipes/Technical-guidance/model/Design/Pressure/fatigue-loading-i246.html)
- [Whittle and Teo, PVC-U and PVC-M in cyclic fatigue](https://pe100plus.com/PPCA/Resistance-of-PVC-U-and-PVC-M-to-Cyclic-Fatigue-p782.html): *only the summary, the full paper could not be opened*
- [Samat, Whittle, Hoffman, 2008](https://www.scientific.net/AMR.41-42.183): *only the summary*
- [von Zwiklitz, thesis, Cape Town 2008](https://open.uct.ac.za/server/api/core/bitstreams/8b521f72-bf7c-475f-be80-f282cae086ea/content)

Rams
- Warwick University: [TR12](https://warwick.ac.uk/fac/sci/eng/research/grouplist/structural/dtu/pubs/tr/lift/rptr12/tr12.pdf), [TR14](https://warwick.ac.uk/fac/sci/eng/research/grouplist/structural/dtu/pubs/tr/lift/rptr14/tr14.pdf), [TR13](https://ftpmirror.your.org/pub/misc/cd3wd/1001/_wa_uwwkdtu_tr13_en_152630_.pdf), [WP33](https://ftpmirror.your.org/pub/misc/cd3wd/1001/_wa_uwwkdtu_wp33_en_153000_.pdf)
- [Barnett, PVC ram](https://rodneybarnett.net/ram.php), [Lowimpact](https://www.lowimpact.org/categories/main/hydraulic-ram-pumps/), [German well forum](https://brunnen-forum.de/viewtopic.php?t=653)

Materials
- [Eurocode 3, part 1-9, fatigue of steel](https://www.phd.eng.br/wp-content/uploads/2015/12/en.1993.1.9.2005-1.pdf)
- [Hostaform POM manual](https://s3.amazonaws.com/static.entecpolymers.com/v3/uploads/pdfs/POM-Hostaform-Product-Manual.pdf), figure 24, read from the curve: ±21 MPa at 10 million, ±17 MPa at 100 million bends. Our 27 MPa follows with a tensile strength of 60 MPa, ESTIMATE
- [Printed ASA, fatigue](https://pmc.ncbi.nlm.nih.gov/articles/PMC12845617/)
- [igus, plain bearings under water](https://www.igus.eu/plain-bearing/materials/special-areas-of-application/iglidur-uw-material-data): no wear number in the text
- Stiffness of rubber from its hardness: formula of Gent, 1958, *from memory, not opened*. The factor 1.5 for fast hits is an ESTIMATE
- [ISO 12944-5, 2018](https://www.dunalakk.ro/wp-content/uploads/2022/05/ISO_12944-5_2018en.pdf), table C.6; [zinc in water](https://galvanizeit.org/uploads/default/Appendix-Water-Corrosion-Data.pdf)

Prices
- PVC-U 110 x 6.6 PN 16: [15.83 EUR for 1 m, 84.73 EUR for 5 m with socket](https://www.pvc-welt.de/PVC-U-Rohr-110-x-66mm-PN-16), freight extra. Second shop: [16.67 EUR](https://www.mcm-systeme.de/PVC-Rohr-110-mm-PN-16-1-m)
- PVC-U 110 x 4.2 PN 10: [12.71 EUR](https://www.mcm-systeme.de/PVC-Rohr-110-mm-PN-10-1-m). Glue coupler 7.66 EUR, same shop
- PE100 110 mm, 10 bar, 6 m: [169.40 EUR](https://www.mcm-systeme.de/PE-Rohr-110-mm-fuer-Trinkwasser-10-bar-nach-DIN-8074-8075-Stange-6-m). Clamp coupling: [64.65 EUR](https://www.kulano.store/de/pe-kupplung-klemme-x-klemme-110mm-x-110mm.html)
- Stainless 114.3 x 2: [69.30 EUR for 1 m](https://edelstahlrohre.info/edelstahlrohr-aussen-o-1143-x-20-mm-innen-o-1103-mm-l-1000-mm)
- NR/SBR 5 mm with fabric, 1 m²: [27.00 EUR](https://www.gummimatte-shop.de/gummiplatten/5-0-mm/303/gummiplatte-5mm-nr/sbr-mit-einlage-1-2m-breite-schwarz)
- Two-part epoxy for steel under water: [24.90 EUR for 0.55 kg](https://bajo-coatings.de/produkt/2k-epoxi-protect/), two needed
- Bushes 12 / 14 x 20: about 1.5 EUR each, *search result only*
