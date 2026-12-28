# A new film = one JSON file here

1. Write `ads/stories/<name>.json` (copy `midnight.json`).
2. On the laptop: `python ads/need.py <name> "D:/Apps/WearOS Apps/WatchFaces/_work/wardrobe/faces"`. It copies only the small pictures the faces need at these times. Run it again after each change of a face, colour or clock time. It never copies scripts or keys.
3. `ads/job.json`, then push to a branch `ads/<something>`.
   - look (10 to 15 minutes): `{"machines": 14, "samples": 48, "percent": 50, "stories": [{"name": "midnight", "frames": [10, 66, 125]}]}` or `"step": 20` for each 20th picture. Out: `<name>-test-<frame>.jpg` with the words on it, and `<name>-sheet.jpg`.
   - full: `{"machines": 32, "samples": 80, "percent": 100, "stories": [{"name": "midnight"}]}`. Also `"wide": true` in the line of the story: 1920 x 1080 (words left, watch right; its own run).
   - only new words, card or sound (4 minutes, nothing is drawn): add `"again": <run id of the full run>, "cut": true`.
   - only some shots new: `"again": <run id>` and `"from": 210, "to": 450` in the line of the story.
4. Sound: put `music/<name>.wav` (as long as the film) and cut again. No file: the film is silent.

Out (artifact `films`): `dialed-<name>.mp4`, `<name>-square.mp4`, `<name>-sheet.jpg`, `<name>-cover.jpg`.

## Values
Each value is one of three: `5` (stays), `[5, 3]` (from, to, over the shot), `[[3.0, 1], [3.4, 0]]` (at these seconds **of the film**, soft between, rests at the ends).

## The film
| key | what |
|---|---|
| `name`, `length` | seconds; 30 pictures a second |
| `still` | from this second nothing moves: the last picture stands (saves machines). Put it after the last move |
| `clock` | the time on all watches at second 0; it runs on. `date`: default 2026-06-17 |
| `shots`, `words`, `end`, `cover` | below |
| `style` | leave it out. 1 = as in "After midnight" (even room, lamps may show in the glass); without it the room is light above and black below, and no lamp lies as a stain on the glass |
| `square_y` | moves the square cut down by so many points |

## A shot
| key | default | what |
|---|---|---|
| `from`, `to` | `to` = start of the next | seconds of the film |
| `face`, `conf` | , `{}` | `GT`, and its settings, e.g. `{"tone": 2}` |
| `clock`, `seconds` | runs on; day yes, night no | own time for this shot; does the second hand run. `speed`: 60 = one minute of the watch in one second of the film |
| `night` | false | true: the lamp is off, the paint glows, only a thin light on the metal |
| `in`, `in_time` | cut | `dark` (out of the black, 0.45 s), `dissolve` (0.7 s), `iris` (new dial opens on the same watch) |
| `out`, `out_time` | | `dark`: goes into the black (0.2 s) |
| `case`, `strap` | graphite, night; then as in the shot before | graphite steel gold; night tan cream navy forest wine |
| `light` | `lamp` | `lamp` (warm, at the bed), `candle` (low, small, alive), `moon` (cold), `studio` (the light of the first films). `boxes`: own boxes, see `LAMPS` in story.py |
| `lamp` | 1, at night 0 | strength of that light. It takes the dial, the wall and the metal with it; a lamp that dies becomes red |
| `lume` | 0, at night 1 | how much the paint glows. Day to night in one shot: `"lamp": [[3, 1], [3.4, 0]], "lume": [[3.6, 0], [6, 1]]` |
| `rest` | 0.30 | at night: all that is not paint (small dials, numbers), 0 to 1 |
| `near` | 0.5 | how much the glow lights the dial round it. `haze` 1: soft light round the paint |
| `edge`, `edge_at` | night 0.9, 0 | the thin light on the metal, and where: about -1 to 1, let it walk |
| `aura` | colour of the paint | colour of the thin light |
| `halo`, `halo_k`, `night_halo`, `wall` | from the lamp, 0.07, 0.45 | colour of the light on the wall, its strength by day and by night, how wide it is (small: black before the edges) |
| `run` | | `[16.4, 18.6]`: one soft box runs over the glass. Also `{"from", "to", "power", "color", "size"}`: power 0.6 and size [2.4, 8] is a soft veil, more is a bar |
| `pool` | | a low lamp whose light lies on the dial and grazes it, so each thread and stitch stands up (cloth, wood, engraving): `{"x": [-0.9, 0.2], "y": 0.4, "size": 0.9, "dark": 0.16, "graze": 1, "from": 150, "threads": 0.5}`. `from`: where the lamp stands, in degrees (0 right, 90 above). `threads`: fine threads for very near cloth, 0 for the rest. `round` 0 to 1.5: flat things on a black dial (a snake, a leaf) get a round body |
| `room` | from the lamp | how much of the room the metal sees. 0.014 at night: gold stays black between its lights |
| `wrist` | 0 | `{"yaw", "pitch", "roll"}` in degrees: the watch itself turns |
| `tilt` | from the camera | the hand moves: faces that answer to it, -45 to 45 |
| `cam` | below | or `"go on"`: the move, light and metal of the shot before go on (new faces on one long move) |
| `ease` | line | `line` (best with cuts), `soft`, `settle`, `gather` for all `[from, to]` of the shot |
| `wide` | | for the wide film: `{"sx": 0.19, "sy": 0.004, "zoom": 0.86}` |

`cam`: `az` (left -, right +), `el` (from above +, from below -), `dist` (7 = whole watch, 4 = the dial, 2.2 = the hands), `lens` 88, `x` `y` (looks at this point, the dial has radius 1), `fx` `fy` (sharp here; as `x` `y`), `sx` `sy` (moves the picture, `sy` -0.13: below the words), `roll`, `blur` 0.05.

## Words, last card, cover
- `words`: `{"from": 8, "to": 12.6, "lines": [[0, "First line"], [1.8, "second line"]]}`; the number is how many seconds after `from` the line starts. One or two lines. Also `size` (long lines become smaller by themselves), `slow` 0.05 (seconds a letter), `y`, `veil` 0.9 (how dark the picture gets behind). They stand between 14% and 65% of the height.
- `end`: `{"at": 20.5}`: DIALED on the dark dial. Bring the paint or lamp to 0 just before, and the camera to `dist` 6.9, `x` 0, `y` 0, `sy` 0.06. `"free": false` for the store.
- `cover`: `{"at": 16.2, "lines": ["One line."]}`: the picture of that second.

## The shortest story
```json
{"name": "one-moon", "length": 12, "still": 11, "clock": "22:10:30",
 "shots": [{"from": 0, "face": "Selene", "light": "moon", "case": "steel", "strap": "navy", "cam": {"az": [-20, -8], "dist": [5, 4.4]}},
           {"from": 5, "face": "Selene", "night": true, "in": "dissolve", "lume": [[8, 1], [9, 0]], "cam": {"az": [[5, 14], [11, 0]], "dist": 6.9, "sy": [[7, -0.13], [9, 0.06]]}}],
 "words": [{"from": 0.6, "to": 4.6, "lines": [[0, "Tonight, one moon"], [1.4, "looks at us both."]]}],
 "end": {"at": 8.8}, "cover": {"at": 3, "lines": ["One moon."]}}
```

## What makes it look expensive
Black must be black: one lamp, no second light "to help". Slow moves, one direction in a shot. Near shots: let the sharp point lie on the hands. No more than two cuts a second. Look at the test pictures full size before the full run.
