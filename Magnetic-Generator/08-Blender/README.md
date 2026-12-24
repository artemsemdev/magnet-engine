# Blender models

Two scenes, both built by script from the project data. They show the design. They prove nothing: nothing has been built or tested.

| File | What | Scale |
|---|---|---|
| `anker_system.blend`, `anker_system.glb` | The whole system: 4 solar modules, magnet generator at the stream, connection box, battery in the house, loads, energy flow | 1 unit = 1 m |
| `MG-40.blend`, `MG-40.glb` | Magnet generator with water drive, every part as its own object from the CAD files | 1 unit = 1 mm |

Made with Blender 5.3. Objects are named after the parts, sorted in collections, with physically based materials.

## Rebuild

Run from the project root. `$B` is `/Applications/Blender.app/Contents/MacOS/Blender -b`.

```
# system with the battery
.venv/bin/python 08-Blender/prepare_anker.py             # data/anker_scene.json: every size and every number in one place
$B -P 08-Blender/build_anker.py                          # anker_system.blend, anker_system.glb, anker_check.json
$B 08-Blender/anker_system.blend -P 08-Blender/render_anker.py -- 08-Blender/data/anker 1920 160 all
.venv/bin/python 08-Blender/compose_anker.py             # labels and numbers, writes 10-Renders/12 to 17
$B 08-Blender/anker_system.blend -P 08-Blender/animate_anker.py -- <frame folder> 1280 32 1 420
.venv/bin/python 08-Blender/compose_anker_clip.py <frame folder>     # 11-Animations/11_anker_energy_flow.mp4

# generator
.venv/bin/python 08-Blender/prepare_data.py              # data/scene.json and meshes: CAD, field and simulation data
$B -P 08-Blender/build_model.py                          # MG-40.blend, MG-40.glb, model_check.json
$B 08-Blender/MG-40.blend -P 08-Blender/render_stills.py -- 10-Renders 1920 128 cycles all            # 10-Renders/01 to 11
$B 08-Blender/MG-40.blend -P 08-Blender/animate.py -- <clip> <frame folder>/<clip> 1280 32            # frames without text, once for each clip
.venv/bin/python 08-Blender/compose_videos.py <frame folder>                                          # 11-Animations/01 to 07, 09, 10
```

`build_anker.py` loads the generator from `MG-40.blend`, so build the generator first. Names of the clips for `animate.py`: assembly, start, rotation, magnets_coils, field, current, load, slow_motion. Clip 02 is clip 01 backward. There is no clip 08.

**Only a number changed?** Run `prepare_anker.py`, `compose_anker.py` and `compose_anker_clip.py` without a folder. The text lies on top of the stored pictures in `data/anker/`, so nothing is rendered again.

## Helper files

`mg40_lib.py` (camera, materials, display modes of the generator) and `anker_lib.py` (sky, sunlight, solids, cables, arrows, views of the system).

Display modes: `anker_lib.set_mode(name)` with `system`, `battery`, `box`, `flow`, `generator`, `backup`. `mg40_lib.set_mode(name)`: assembled, without housing, transparent, section, exploded, rotor, stator, magnets, electrical, printed parts, water.

## For the web page

The page reads three things from `anker_system`. Keep their names:

- curves `path <name>` in the .blend file: the routes of the arrows,
- the properties `kind` and `tag` of the `flow_<name>` objects,
- the scene property `anchors`: points for labels.

## Checks

`anker_check.json` and `model_check.json`: number of parts, sizes against the data, closed meshes, materials, scale. `anker_check.json` also checks that every arrow lies on its route. Both pass.

## Pictures and clips

| File | Shows |
|---|---|
| `10-Renders/01` to `11` | The generator: assembled, without housing, transparent, section, exploded, rotor, stator, magnets, electrical, printed parts, water drive |
| `10-Renders/12_anker_system.png` | Whole system: modules, stream, generator, house |
| `10-Renders/13_anker_battery.png` | Battery with its four solar inputs, socket and backup side |
| `10-Renders/14_connection_box.png` | Connection box at the generator, cover removed |
| `10-Renders/15_energy_flow.png` | Where the energy goes, with the result for one year |
| `10-Renders/16_generator_at_stream.png` | Generator, valves and pipe at the stream |
| `10-Renders/17_night_or_power_cut.png` | Power cut at night: only the backup circuit runs |
| `11-Animations/01` to `07`, `09`, `10` | The generator: assembly, disassembly, start, running, magnets and coils, field, current, speed with and without load, slow motion |
| `11-Animations/11_anker_energy_flow.mp4` | Day, night and power cut |

The clips are illustrations, not tests. Water turns the generator in all of them.

## Where the numbers come from

Numbers of the system are collected in `data/anker_scene.json`, numbers of the generator in `data/scene.json`.

| Number | Source | Evidence |
|---|---|---|
| Energy per year, share, range by place | `05-Simulations/anker_house.json` | [SIM] |
| Hours in a power cut, full battery and 30 % reserve | the same file | [CALC], the full battery is rounded down; losses are an ESTIMATE |
| Water, speed and drop at 100 W | `05-Simulations/stream_map.json` | [CALC] |
| Speed, voltage, current and torque in the clips | `05-Simulations`, by `prepare_data.py` | [SIM] |
| Parts in the connection box | `06-Electronics/anker/anker-netlist.csv` | design |
| Size of the battery | user guide of the Anker SOLIX Solarbank 4 E5000 Pro | maker's data |

## What is simplified

System:

- **The drop is not to scale.** It is drawn about 2 m high. The pipe has a break symbol; the picture names the real drop.
- The house is cut open. Its front wall, left wall and part of the roof are left out.
- The battery has the real outer size, but a neutral shape without logo. The places of plugs and light bar are approximate.
- Place of the house, modules, stream and cables is an example. Cable routes are not an installation plan.
- The real cabinet is 400 x 300 x 150 mm of steel; bridge, thyristor and trip resistor sit on an aluminum sheet on its side wall. The picture shows them next to each other for a clear view. The push button at the box is not drawn.
- Sizes of valve drives, resistor, fuse holder, isolator, 24 V supply and the small box for arrester and damper are usual sizes. ESTIMATE.
- The concrete slabs show the number from the parts list. Wind load is not calculated here.
- The arrows show the direction of the energy, not its amount. Clip 11 shows the principle, not a run of the simulation.

Generator:

- Every part of the generator comes from the CAD. Cables, cable glands, the roofs in the system scene and the open connection box in picture 09 are drawn for the view and are not CAD parts.
- The water jets show direction and nozzle size. They are not a flow simulation.
- Clip 09 shows about 43 V without load, from `05-Simulations/system_sim.json` with 8.8 m net head. The safety calculation uses the full 11 m of static drop and gets 50 V. Use the 50 V for safety.
