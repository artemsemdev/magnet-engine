# The film of the wind version

`wind-film.mp4`, 68 seconds. It explains the wind generator for people who have never heard of it. An illustration from the 3D models and the calculations, **not a test**.

## Rebuild

Run from the folder `Version-2-Wind`. `$P` is `../Magnetic-Generator/.venv/bin/python -B`, `$W` any empty folder inside the repository.

```
$P film/sound.py $W                      # voice, music and sounds: $W/mix.wav
$P film/build_film.py $W                 # titles, charts, map, captions, video, cover pictures
$P film/build_film.py $W still 5.6 46.3  # single pictures
```

The pictures of the 3D model go to `$W/r/<shot>/f_0001.jpg`, see [scene](../scene). The shot `water` is the shot `hero` of [version 1](../../Magnetic-Generator/11-Animations/film).

## Files

| File | Content |
|---|---|
| `narration.json` | Text of the narration. Spoken with `narrate.py` of version 1 |
| `words.json` | When each word is spoken, in seconds of the film. Captions and pictures follow it |
| `film.html` | Draws titles, charts, map and captions for any point in time |
| `audio/` | Voice, music and sounds |

## Where the numbers come from

| Number | Source |
|---|---|
| 59.3 % | Limit for every wind rotor in open flow, A. Betz, 1920 |
| 16 rotors, kWh a year, force in a storm | `calculations/rotor_family.json`. Mean of five weather stations, 20 years, at the buffer battery |
| 162 km/h | Gust of 45 m/s, `calculations/structure.md` |
| 58 million hours, 271 stations, gains of the regions | `where/report.md`, middle of each region, open land |
| About 100 kWh near Munich | `where/report.md` |
| 64 % from October to March | `where/report.md` |

## Voice, music, sounds

The film itself falls under the [Magnet Engine License](../../LICENSE): name Magnet Engine, designed by Artem Semenov, wherever you show it.

The voice is synthetic: Google `gemini-3.8-flash-tts`, voice `en-us-milo`. The music was generated for this film with ACE-Step 1.5. The wind is calculated from noise in `sound.py`. The other sounds are from freesound.org, all CC0 1.0 (public domain):

| File | Original |
|---|---|
| `switch.opus` | [Light Switch Click On and Off](https://freesound.org/s/423512/) |
| `powerdown.opus` | [Bass Power Down](https://freesound.org/s/369520/) |
| `impact.opus` | [Low impact](https://freesound.org/s/430978/) |
| `swoosh.opus` | [Fast Swoosh](https://freesound.org/s/171321/) |

Wind data: Deutscher Wetterdienst, CC BY 4.0, processed. Borders: BKG, dl-de/by-2-0.
