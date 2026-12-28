# How to make the music of a film, and how to put a voice on it

## The three commands
```
python ads/music_story.py midnight out          # out/midnight/music.wav (48 kHz, 24 bit), sound.png, report.txt      add "stems" for every layer alone
python ads/voice_mix.py voice/midnight.json out/midnight/music.wav out/midnight/sound.wav
python ads/listen.py out/midnight/sound.wav picture.png 3,7,15        # measure any sound; the last part = lines in the picture
```
Only numpy, Pillow and ffmpeg are needed. A push to `music/**` makes all scores in the cloud (artifact "music"). The recordings are fetched once into `DIALED_SOUNDS`
(a folder; without it: the temp folder). All recordings are CC0: free, also in ads. **Voices are never committed: this repo is public.**

## A new score: copy `midnight.py` or `suit.py`
`score(Story)` gives back one `M`. Times are seconds in the film, so a cut and a note can stand on the same moment.
| line | what it does |
|---|---|
| `M = Story(24.0, loud=-18)` | length and loudness of the music alone. If the report says the last limiter takes more than 1 dB, go lower or make the hits softer |
| `M.play(inst, at, 'Ab2 Eb3', secs, dB, ...)` | notes together. dB = loudness of one note alone, so layers can be weighed on paper. `attack`, `release`, `wide` (left to right), `spread` (one after the other), `send` (hall, dB), `tone` (darker above), `swell` |
| `M.line(inst, at, 'C4:1.5 Bb3:1.5 -:0.5', dB)` | a melody that sings: the notes hold hands |
| `exact=True` | for everything that belongs to a cut. Without it a note is a few ms loose, like a person |
| `back=True` | played backwards, it ENDS at `at`: the breath before a light or a hit |
| `M.strength((0, 0), (14.9, -3), (15.0, 1.5), ...)` | the big arc. A small breath just before the great moment makes it greater |
| `M.end(20.0, 23.95)` | from here it goes away, darker and darker, to nothing. Give it at least 3 seconds; `curve=2.4` falls more evenly (short films), 3.2 stays longer and falls later. NEVER stop suddenly |
| `M.halls['near'] = (seconds, first echo ms, bright, wide)` | another room. There are `hall`, `room`, `cave`, `studio` |

**Instruments (recorded):** cello violas violins trem violin solo (one player, like a solo cello) bass bassflat pizz horn tuba clarinet harp upright piano (dark and soft with `vel=.1, tone=1500` = felt) vibes bowed chimes bells glock wine sax.
**One hit:** drum drum2 drumroll frame cymbal cymbalup gong ocean click clack pedal. **By code:** sub pad glass boom heart breath rise room vinyl fire engine brush tap tick.
A new one: add a line in `ads/sounds.py`, then `python ads/sounds.py check name` (are the octave and the tuning right?).

## What the owner wants to hear
1. One great moment where the music picks up: 7 to 9 LU louder than just before (midnight: -22 to -14; the reel "One touch": -19 to -10).
2. The music never falls while a word is spoken. The mixer never turns it down, so the SCORE must not fall there either: look at "the music by itself just before and under". Few notes under words, but the level stays or grows.
3. No holes on a phone: the line "the same on a phone" (nothing under 230 Hz) may not drop 10 dB in the middle of the film. A deep tone needs a friend at 250-800 Hz.
4. The end: about 6 dB less each half second, the last half second under -55 dB, true silence at the last sample.
5. Deep notes: one at a time under A2, or a fifth or an octave. The report writes LOOK where two fight or where notes stand a half step apart.
6. One brand: a deep warm bottom, one glass or bell as the last light, the same halls. Different in each film: the key, the tempo, the leading instrument, the room.

## The voice plan (a json beside the takes, not in this repo)
`{"loud": -15.5, "say": [["the words", "raw/take.mp3", from, to, place in the film, own dB], ...]}`. Start with own = 0; use +1 or +2 only for the name.
The mixer measures the voice (pitch, chest, clearness, sharp s) and corrects only what is missing or too much, for women and men. It prints how far the words stand over the music (4.5 dB or more in the
strong part, 7 or more in the quiet part), the proof that the music did not move (within 1 dB), and what the last limiter did (2 dB at most, for a moment).
Then let a machine listen: `python hear.py sound.wav`, once with the file as it is and once with only 300-9000 Hz, like a phone.
