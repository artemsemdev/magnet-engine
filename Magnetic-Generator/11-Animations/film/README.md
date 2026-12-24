# The film

`../magnet-engine-film.mp4`, 72 seconds. It explains the system for people who have never heard of it. An illustration from the 3D models and the simulation, **not a test**.

## Rebuild

Run from the folder `Magnetic-Generator`. `$B` is `/Applications/Blender.app/Contents/MacOS/Blender -b`, `$W` any empty folder inside the repository. The pictures take about one hour on an Apple M1 Max.

```
.venv/bin/python -B 04-Calculations/hypothesis/magnet_motor_hypothesis.py     # torque of the simulated magnet motors, then copy a_v_gate.csv to $W
$B 08-Blender/anker_system.blend -P 11-Animations/film/shots_system.py -- <shot> $W/r/<shot> 1600 16 1 <frames> 1
$B 08-Blender/MG-40.blend -P 11-Animations/film/shots_generator.py -- <shot> $W/r/<shot> 1920 24 1 <frames> 1
.venv/bin/python -B 11-Animations/film/sound.py $W                            # voice, music and sounds: $W/mix.wav
.venv/bin/python -B 11-Animations/film/build_film.py $W                       # titles, charts, captions, video, cover pictures
```

Shots and their number of frames are in the table `LENGTH` of both shot scripts. `build_film.py $W still 12.4 58` draws single pictures.

## Files

| File | Content |
|---|---|
| `narration.json`, `narrate.py` | Text of the narration and the request that speaks it |
| `words.json` | When each word is spoken, in seconds of the film. Captions and pictures follow it |
| `film.html` | Draws titles, charts and captions for any point in time |
| `audio/` | Voice, music and sounds |

## Where the numbers come from

| Number | Source |
|---|---|
| Energy of the magnet motor over one turn, 417 mJ up and back to 0 | `04-Calculations/hypothesis`, design (a) |
| 11 m, 2.1 L/s, 100 W | `05-Simulations/stream_map.json` |
| 37 %, 15 %, 52 % of 3,500 kWh a year | `05-Simulations/anker_house.json` |
| Switches within 10 ms | data of the battery maker |

## Voice, music, sounds

The film itself falls under the [Magnet Engine License](../../LICENSE): name Magnet Engine, designed by Artem Semenov, wherever you show it.

The voice is synthetic: Google `gemini-3.8-flash-tts`, voice `en-us-milo`. The music was generated for this film with ACE-Step 1.5. The sounds are from freesound.org, all CC0 1.0 (public domain):

| File | Original |
|---|---|
| `water.opus` | [Ambiance_Waterfall_Small_Close_Loop_Stereo](https://freesound.org/s/637082/) |
| `birds.opus` | [Morning Birds](https://freesound.org/s/342462/) |
| `fridge.opus` | [Refrigerator Hum](https://freesound.org/s/413566/) |
| `switch.opus` | [Light Switch Click On and Off](https://freesound.org/s/423512/) |
| `powerdown.opus` | [Bass Power Down](https://freesound.org/s/369520/) |
| `impact.opus` | [Low impact](https://freesound.org/s/430978/) |
| `swoosh.opus` | [Fast Swoosh](https://freesound.org/s/171321/) |
