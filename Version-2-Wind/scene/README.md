# 3D scene and film pictures of version 2

The wind generator on its mast in the open field, four solar modules, the battery and the house. Everything is built by script. The pictures show the design. They prove nothing: **nothing has been built or tested.**

| File | What |
|---|---|
| `wind_system.blend` | The whole scene for Blender 5.3, 1 unit = 1 m |
| `wind_system.glb` | The same scene for a web page: flat colors, fewer triangles, no grass |
| `build_scene.py` | Builds both files and writes `scene_check.json` |
| `wind_lib.py` | Colors, joints of the machine, dark stage, field, sky, weather |
| `shots.py`, `outside.py` | The eight shots of the film |
| `pictures.py`, `labels.py` | The six pictures `01` to `06` in `../images`, first the raw picture, then the text |

The parts of the machine come from `../cad/wind_generator.glb`, their places from `../cad/parts_manifest.json`, the sizes from `../design_params.json`. House, battery and modules come from version 1, whose files are only read.

## Joints

| Node | Turns about | Range |
|---|---|---|
| `head` | its z axis | any angle; carries generator, rotor and tail |
| `rotor` | its x axis | negative angle = working direction, clockwise seen from the wind |
| `tail` | its z axis, the inclined hinge | 0 in normal wind, to -112 degrees in a storm |

These are axes in Blender. A GLB file has y up: Blender z is y there, Blender y is -z. The places for labels are in the scene property `anchors`, in Blender axes.

## Rebuild

Run in this folder. `$B` is `/Applications/Blender.app/Contents/MacOS/Blender -b`. `<raw>` and `<frames>` are folders outside the project files.

```
$B ../../Magnetic-Generator/08-Blender/anker_system.blend -P build_scene.py
$B -P pictures.py -- <raw> 1920 96 field rotor exploded blade storm system battery head
python labels.py <raw>
$B -P shots.py -- hero <frames>/hero 1920 48 1 150 1
```

| Shot | Frames | Width | Samples |
|---|---:|---:|---:|
| spiral (seamless loop) | 60 | 1920 | 48 |
| hero | 150 | 1920 | 48 |
| print | 150 | 1920 | 48 |
| generator | 130 | 1920 | 48 |
| end | 240 | 1920 | 48 |
| field | 145 | 1600 | 40 |
| storm | 300 | 1600 | 40 |
| winter | 150 | 1600 | 40 |

30 frames per second. Every frame depends only on its number, so a part of a shot can be made again alone.

## What is simplified

- Speeds are slowed down for the eye. In the storm the rotor would be a blur.
- The ropes are drawn 13 mm thick instead of 8 mm. Print layers are drawn thicker than 0.2 mm.
- The spiral rotor is a generic shape, not the product of a maker.
- The generator shot and picture `03` leave out screws, sleeves and the resin around the coils. In the shot, the front steel disc moves away so that the coils can be seen.
- The lines of current in the coils show the order of the three phases, not a measured current.
- Buffer battery, converter, connection box and heater are plain boxes of a usual size, ESTIMATE.
- The mast stands about 21 m from the house wall as an example. The cable lies on the ground to be seen. In the ground it is better protected.
- The winch and the gin pole for tilting the mast are not drawn.
- The house is cut open. Trees stand 110 m and more away: the machine needs open land.
