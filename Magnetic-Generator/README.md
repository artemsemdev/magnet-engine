# Version 1: water. Project files

What the project is, what it gives and what it costs: [front page](../README.md). The wind version: [Version 2](../Version-2-Wind/README.md). This page is for people who want to check, change or rebuild something.

**Nothing has been built or tested.** Labels in all documents: `[CALC]` formula, `[SIM]` script that was run, `ESTIMATE` assumption, `UNVERIFIED` not confirmed.

## Folders

| Step | Folder | Content |
|---|---|---|
| Understand | [01-Research](01-Research) | Physics, why magnets alone give no energy, magnet technology |
| | [02-Concepts](02-Concepts) | Tested energy ideas, 7 generator concepts |
| Calculate | [04-Calculations](04-Calculations) | Generator model, materials, proof and tests of the magnet-only idea |
| | [05-Simulations](05-Simulations) | Energy for the house, solar input, water, magnetic field, heat, strength |
| Design | [03-Engineering](03-Engineering) | System design, generator layout, one parameter file `design_params.json` |
| | [06-Electronics](06-Electronics) | Schematic, netlist, rules of the valve controller |
| | [07-CAD](07-CAD) | CAD by script, drawings, checks |
| Build | [13-Bill-of-Materials](13-Bill-of-Materials) | Parts lists with prices and links |
| | [09-3D-Printing](09-3D-Printing) | STL, 3MF, STEP, print settings |
| | [14-Assembly-Guide](14-Assembly-Guide) | Installation and assembly |
| Check | [15-Testing](15-Testing) | Test protocols and empty log |
| | [16-Engineering-Audit](16-Engineering-Audit) | Audits made inside the project and the answers to them |
| Show | [12-Interactive-HTML](12-Interactive-HTML) | The interactive page and its source |
| | [08-Blender](08-Blender), [10-Renders](10-Renders), [11-Animations](11-Animations) | 3D models, pictures, videos. How the film was made: [11-Animations/film](11-Animations/film/README.md) |
| Decide | [17-Final-Report](17-Final-Report/final-report.md), [PROJECT_STATUS.md](PROJECT_STATUS.md) | Summary, open questions and decisions |

## Run the models

Python 3.12. The libraries need about 1.7 GB, most of it for the CAD. Blender 5.3 is needed only for the 3D scenes, Google Chrome only for the test of the page. From this folder:

```
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Then for example:

```
.venv/bin/python -B 05-Simulations/anker_house.py                  # energy for the house, 20 years, all ideas, 12 s
.venv/bin/python -B 05-Simulations/stream_map.py                   # power, water and winding for every drop
.venv/bin/python -B 05-Simulations/anker_mppt.py                   # can a solar tracker hold the generator, 15 s
.venv/bin/python -B 06-Electronics/anker/make_anker_schematic.py   # schematic, netlist, check of the trip board
.venv/bin/python -B 06-Electronics/anker/controller_check.py       # rules of the water valves in 20 cases
.venv/bin/python -B 13-Bill-of-Materials/build_bom_anker.py        # parts list and payback
```

Every script says in its first lines what it reads and writes. The page is rebuilt and tested with `.venv/bin/python 12-Interactive-HTML/build.py --check`.

## Rules for changes

- Do not invent specifications, prices or results. Mark what was not looked up as `ESTIMATE` or `UNVERIFIED`.
- Nothing may be labeled as tested before somebody has built and measured it.
- Generator dimensions live only in `03-Engineering/design_params.json`, written by `make_params.py`.

## License

[Magnet Engine License](LICENSE), © 2026 Artem Semenov. It covers the magnet generator and the whole system: the engineering, CAD and print files, schematic, scripts, 3D models, pictures, videos, page and documents.

You may use, build and change everything free of charge for your own home. Commercial use is free for up to 10 machines in total; for more you need a written agreement with the author first (section 6 of the license). You must name the author everywhere: on every machine, in every document, file, picture and video, also when you use only a part. You may not present it as your own or under your own brand. The exact words of the credit are in section 4 of the license.

Parts made by others keep their own licenses:

| Part | License |
|---|---|
| Weather data in `05-Simulations/weather/`: Deutscher Wetterdienst | CC BY 4.0 |
| Electricity prices in `05-Simulations/weather/`: Bundesnetzagentur, SMARD.de | CC BY 4.0 |
| three.js inside the page | MIT, © three.js authors |
| Font Sofia Sans inside the page and the film | SIL Open Font License 1.1 |
| Sounds of the film, see [11-Animations/film](11-Animations/film/README.md) | CC0 1.0 |

Anker, SOLIX and other product names belong to their owners. This project has no connection with them.
