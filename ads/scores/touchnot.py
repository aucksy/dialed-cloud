"""Do not touch. 23.4 seconds, F sharp minor that ends in A major. A small waltz on tiptoe, one bar = one swing, and it slows down as it comes nearer.
Bars: 0.0 1.2 2.4 | 3.6 5.0 | 6.4 7.8 | 9.2 (slower) | 11.0 the candle dies | 11.0-12.8 black: a held breath | 12.8 the great moment, a wide waltz 12.8 14.45 16.1 17.75 | 19.4 the end
Chords:  F#m  F#m(maj7)  F#m7 | F#m6  Dmaj7 | Bm9  G#m7b5 | C#7sus  C#7 ...held... | (12.8) Dmaj9  C#m7  Bm9  E13sus | (19.4) Amaj9
One voice inside slides down by half steps all the way, F# E# E D# D, like a finger that comes nearer. A music box teases, plucked strings answer; from 12.8 the strings sing."""
CUTS = [0, 1.2, 3.6, 6.4, 9.2, 11, 12, 12.8, 14.45, 16.1, 17.75, 19.4, 21, 23.4]
#        start, beat, bass, the sliding voice, the chord, the music box (beat, note)
BARS = [(0.0, .4, 'F#2', 'F#3', 'A3 C#4', [(0, 'C#5'), (1, 'F#5'), (2, 'A5')]),
        (1.2, .4, 'F#2', 'E#3', 'A3 C#4', [(0, 'G#5')]),
        (2.4, .4, 'F#2', 'E3', 'A3 C#4', [(1, 'A5'), (2, 'C#6')]),
        (3.6, 1.4 / 3, 'F#2', 'D#3', 'A3 C#4', [(0, 'B5'), (1, 'A5'), (1.5, 'B5'), (2, 'F#5')]),
        (5.0, 1.4 / 3, 'D2', 'D3', 'A3 C#4', [(0, 'A5'), (2, 'C#6')]),
        (6.4, 1.4 / 3, 'B1', 'D3', 'A3 C#4', [(0, 'B5'), (1, 'D6'), (2, 'C#6')]),
        (7.8, 1.4 / 3, 'G#1', 'D3', 'F#3 B3', [(0, 'B5'), (1, 'G#5'), (1.5, 'F#5'), (2, 'G#5')]),
        (9.2, .6, 'C#2', 'C#3', 'F#3 B3', [(0, 'F#5'), (2, 'E#5')])]


def score(Story):
    M = Story(23.4, bpm=60, loud=-18.5, human=.008); p = M.play; M.tilt = (-1, 3); M.mark(3.6, 6.4, 9.2, 11.0, 12.8, 19.4); ex = dict(exact=True)
    M.halls['salon'] = (1.5, 14, .7, .6); near = dict(hall='salon')
    box = lambda t, n, v, d=2.0, s=-3: (p('bells', t, n[:-1] + str(int(n[-1]) - 2), d, v, vel=.15, release=.5, pan=.22, send=s, tone=7000, cut=350, layer='box', **near), p('glass', t, n, d, v - 9, release=.5, pan=.3, send=s, layer='box', **near), p('harp', t, n, d, v - 3, release=.4, pan=.15, send=s, layer='box', **near))

    # (the recorded bells sound two octaves above their name in sounds.py, measured; so here they are written two octaves lower)

    # 0.0-11.0  the small waltz
    p('pad', -.3, 'F#3 A3 C#4', 1.7, -33, attack=.35, release=.4, wide=.6, send=-8, **ex)
    for i, (t, q, b, s, c, tune) in enumerate(BARS):
        v = i * .6; d = 3 * q; soft = 0
        p('pizz', t, b, d, -23.5 + v, vel=.3, release=.25, tone=3000, send=-8, **near); p('sub', t, b, d - .04, -31 + v, attack=.05, release=.1, send=-30, **ex)
        p('harp', t, b[:-1] + str(int(b[-1]) + 1), d, -29 + v, release=.3, pan=-.25, send=-5, **near)
        for k in (1, 2):
            p('pizzmid', t + k * q, c, .5, -31 + v - 1.5 * (k == 2) - 2 * soft, vel=.2, release=.2, wide=.3, send=-6, layer='steps', **near); p('harp', t + k * q, c, .8, -34 + v - 2 * soft, release=.25, wide=.3, send=-5, **near)
        p('cello', t - .08, s, d + .1, -27.5 + v, attack=.2, release=.25, pan=-.15, send=-6, tone=2000)                     # the finger
        p('violas', t - .1, c, d + .12, -32.5 + v, attack=.25, release=.3, wide=.45, send=-5, tone=2600, layer='strings')
        if i: p('pad', t - .1, s + ' ' + c, d + .1, -33 + v, attack=.2, release=.3, wide=.6, send=-8)
        for k, n in tune: box(t + k * q, n, -33.5 + v * .6, 1.0)
    for t, n in ((2.4 - .2, 'C#5'), (3.6 - .2, 'E5'), (5.0 + 1.5 * 1.4 / 3, 'E5'), (6.2, 'F#5'), (7.55, 'A5'), (9.0, 'D5')): p('pizzhigh', t, n, .5, -29, vel=.2, release=.2, pan=.4, send=-4, layer='answer', **near)

    # 11.0-12.8  black. Nobody breathes: a glass and the low strings stay, and lean forward
    lean = [(0, 0), (.3, 1), (.7, 3), (1, 5)]
    for inst, n, v in (('cello', 'C#3 G#3', -28.5), ('violas', 'E#3 B3', -30), ('pad', 'C#3 E#3 B3', -31)): p(inst, 10.9, n, 1.86, v, attack=.35, release=.07, wide=.35, send=-6, tone=2600, swell=lean, layer='held', **ex)
    p('sub', 11.0, 'C#2', 1.72, -30, attack=.2, release=.05, send=-30, swell=lean, **ex)
    p('wine', 10.7, 'G#5', 2.05, -32, attack=.7, release=.1, send=-3, swell=lean, layer='held', **ex); p('glass', 11.0, 'C#6', 1.9, -37, attack=.1, release=.2, send=1, layer='held', **ex)
    box(11.0, 'C#5', -32, 1.4); p('breath', 11.5, None, 1.3, -47, send=-6, **ex)
    p('chimes', 12.8, 'C#6', 1.5, -36, back=True, grow=2.4, send=-4, tone=4500); p('violin', 12.42, 'A4', .42, -27, attack=.25, release=.12, send=-5, hall='hall', tone=5000, layer='violin', **ex)

    # 12.8  every stone shines. The waltz is wide now and the strings sing
    Q = .55; M.strength((0, 0), (9.1, 0), (9.6, 2), (10.6, 2), (11.2, 0), (12.6, 0), (12.76, -1), (12.8, .5), (18.2, .5), (19.3, -.5), (19.7, 2), (20.5, 4), (23.4, 4))
    for i, (t, b, c, v, h) in enumerate(((12.8, 'D2', 'A2 F#3', 'A3 C#4', 'E4 A4'), (14.45, 'C#2', 'G#2 E3', 'G#3 B3', 'E4 G#4'), (16.1, 'B1', 'F#2 D3', 'A3 C#4', 'F#4 B4'), (17.75, 'E2', 'B2 F#3', 'A3 C#4', 'F#4 B4'), (19.4, 'A1', 'A2 E3', 'G#3 C#4', 'E4 B4'))):
        first, end = i == 0, i == 4; d = 4.0 if end else 1.65; a = .1 if first else .28; r = 1.4 if end else .3; s = -.5 * end
        p('boom', t, b, 1.8, (-20 if first else -23) + s, send=-15, **ex); p('sub', t, b, d - .05, -20 + s, attack=.05 if first else .12, release=.8 if end else .12, send=-30, **ex)
        p('pizz', t, b, d, -19.5 + s, vel=.5, release=.35, tone=3500, send=-8, **ex); p('bass', t - .04, b, d + .04, -23.5 + s, attack=.12, release=r, tone=1200, send=-9, **ex)
        p('cello', t - a / 2, c, d + .1, -22 + s, vel=.3, attack=a, release=r, wide=.35, send=-6, tone=3600); p('violas', t - a / 2, v, d + .1, -23 + s, attack=a, release=r, wide=.45, send=-5, tone=5500, layer='strings')
        p('violins', t - a / 2, h, d + .1, -26.5 + s, attack=a * 1.2, release=r, wide=.55, send=-3, tone=9000, layer='strings'); p('pad', t - .1, c + ' ' + v, d + .12, -26 + s, attack=.12, release=r, wide=.65, send=-8, bright=750)
        for k in (1, 2):
            if not end: p('pizzmid', t + k * Q, v, .6, -26 - k, vel=.4, release=.25, wide=.35, send=-5, layer='steps')
        n = (c + ' ' + v + ' ' + h).split()
        for k, m in enumerate(n): p('harp', t + (k * .06 if first else k * Q / 2), m, 3.5 if end else 1.65 - k * (.06 if first else Q / 2), -25.5 - k * .5 + s * 2, release=.9 if end else .25, pan=-.45 + .18 * k, send=-2, tone=10000)
    for k, n in enumerate('A5 C#6 E6 C#6 A5'.split()): box(13.15 + k * .16, n, -37 - (k > 2), .6, 0)          # the light jumps from stone to stone
    for t, n in ((15.55, 'B5'), (17.2, 'C#6'), (18.85, 'D6')): box(t, n, -33, .8, 0)
    song = 'F#5:1.1 E5:.55 G#5:1.1 F#5:.275 E5:.275 F#5:1.1 C#5:.55 B4:.55 C#5:.55 F#5:.55 E5:4.0'; low8 = 'F#4:1.1 E4:.55 G#4:1.1 F#4:.275 E4:.275 F#4:1.1 C#4:.55 B3:.55 C#4:.55 F#4:.55 E4:4.0'
    M.line('violins', 12.8, song, -18, vel=.3, attack=.13, release=.22, pan=.05, send=-4, tone=9000, last=1.3, layer='song')
    M.line('violin', 12.8, song, -23, vel=.2, attack=.12, release=.2, pan=-.1, send=-4, tone=6000, last=1.3)
    M.line('cello', 12.8, low8, -20.5, vel=.3, attack=.13, release=.22, pan=-.2, send=-5, tone=4500, last=1.3, layer='song')

    # 19.4  the music box has the last word
    for t, n, v in ((20.6, 'C#6', -29), (21.2, 'B5', -29), (21.8, 'E6', -27)): box(t, n, v, 2.2, 1)
    M.end(19.8, 23.35, dark=1800, curve=1.9)
    return M
