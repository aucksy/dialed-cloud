"""She does not hurry. 23 seconds, 56 a minute in slow threes, D phrygian that ends in D major.
The bars begin at 2.0 5.2 8.4 11.6 14.8 18.0: 8.4 = the tail, 14.8 = the great moment. 19.6 = the name.
Chords:  Dm7 | Ebmaj7 | Gm9 | Am7b5 | (14.8) Bbmaj9  (16.4) Gm9 | (18.0) Ebmaj7  (19.6) D add9, major: the gold comes last
The bass goes up D Eb G A Bb and comes back the same way: Bb G Eb D. The song winds round one note and never jumps; a low clarinet sings it alone in the dark,
from 14.8 one violin sings it an octave higher. Harp and plucked bass are her steps, a skin drum with the palm is her heart."""
import re
CUTS = [0, 2, 5.2, 8.4, 11.6, 13.6, 14.8, 16.4, 18, 19.6, 21, 23]
E = 1.6 / 3            # the eighth: six in a bar
BARS = [2.0, 5.2, 8.4, 11.6]


def score(Story):
    M = Story(23.0, bpm=56.25, loud=-18.5, human=.010); p = M.play; M.tilt = (-1, 3.5); M.mark(1.4, 6.0, 9.4, 14.8, 19.6)
    M.halls['night'] = (4.2, 30, .45, .8); ex = dict(exact=True)

    # 0.0  out of the black: one low tone, air, and the clarinet that is there before you notice it
    p('sub', -.2, 'D2', 2.15, -31, attack=1.0, release=.15, send=-30, **ex)
    p('cello', -.2, 'D3', 2.3, -30, attack=.9, release=.4, tone=1500, pan=-.2, send=-5, **ex)
    p('pad', -.2, 'D3 F3 C4', 2.4, -31, attack=.9, release=.5, wide=.6, send=-6, **ex)
    p('breath', .1, None, 2.1, -50, send=-6, **ex); p('breath', 12.7, None, 2.1, -46, send=-6, **ex)
    p('wine', .2, 'D5', 2.6, -38, attack=1.2, release=.9, send=0, **ex)

    # the four slow bars. Each one a little nearer
    bass = ['D2', 'Eb2', 'G1', 'A1']; low_ = ['D3', 'Bb2', 'Bb2', 'A2']; mid = ['F3 C4', 'G3 D4', 'D3 F3', 'G3 C4']
    harp = ['D3 F3 C4 F4', 'Eb3 G3 D4 G4', 'G3 D4 F4 A4', 'G3 C4 G4 C5']
    for i, t in enumerate(BARS):
        v = i; d = 3.2 if i < 3 else 3.0
        p('sub', t, bass[i], d - .05, -29 + v, attack=.25, release=.15, send=-30, **ex)
        p('pizz', t, bass[i], 2.6, -26 + v, vel=.25, release=.4, tone=2200, send=-9, **ex); p('pizz', t + 4 * E, bass[i], 1.0, -31 + v, vel=.2, release=.3, tone=1800, send=-9)
        p('cello', t - .2, low_[i], d + .3, -29.5 + v, attack=.6, release=.5, pan=-.25, send=-6, tone=1700 + 200 * i)
        p('violas', t - .2, mid[i], d + .3, -32.5 + v, attack=.7, release=.5, wide=.45, send=-5, tone=1900 + 300 * i, layer='strings')
        p('pad', t - .15, low_[i] + ' ' + mid[i], d + .3, -32 + v, attack=.5, release=.5, wide=.65, send=-7)
        h = harp[i].split()
        for k, n, w in ((0, 0, 0), (1, 1, -3), (3, 2, -1.5), (5, 3, -3)): p('harp', t + k * E, h[n], d - k * E, -31 + v + w, release=.3, pan=(-.3, -.05, .2, .4)[n], send=-3, tone=3800)
        for k, w in ((0, 0), (3, -5)):
            p('heart', t + k * E, bass[i], .9, -26 + v + w, send=-14, layer='heart', **ex); p('frame', t + k * E, None, .6, -36 + v + w, release=.2, tone=900, send=-6, shift=-5, layer='heart', **ex)

    # her song. Bb A G F | G A Bb C | D C Bb A | Bb D Eb, and a breath
    sing = dict(vel=.2, pan=.06, send=-3, hall='night', tone=3200, attack=.2, release=.35, layer='clarinet')
    p('clarinet', .45, 'A3', 1.65, -29, **{**sing, 'attack': .9, 'release': .2}, **ex)
    M.line('clarinet', 2.0, f'Bb3:{E} A3:{2*E} G3:{E} F3:{2*E} G3:{2*E} A3:{E} Bb3:{2*E} C4:{E}', -26, **sing)
    M.line('clarinet', 8.4, f'D4:{3*E} C4:{E} Bb3:{E} A3:{E} Bb3:{E} D4:{E} Eb4:{3.4*E}', -24.5, last=.35, **sing)
    p('violin', 11.6, 'D5', 2.9, -36, attack=1.8, release=.25, pan=.3, send=0, hall='night', tone=5000, **ex)          # far away the violin wakes
    p('chimes', 14.8, 'D5', 1.8, -36, back=True, grow=2.4, send=-4, tone=3500)
    p('cymbalup', 12.4, None, 2.32, -42, attack=.7, release=.1, send=-6, shift=-5, layer='air', **ex)

    # 14.8  she is all there: wide, warm, golden
    M.strength((0, 0), (5.6, 0), (6.1, 1.8), (6.7, 1), (7.2, 0), (9.0, .3), (9.5, 3), (10.3, 2.5), (10.9, .5), (13.2, .5), (14.0, 1), (14.72, 0), (14.8, 1), (19.6, 1), (20.0, 2.5), (20.9, 4), (23, 4))
    # (the clarinet is weak on some notes: at 6.0 and 9.5 the whole music leans forward a little, so it never sinks under a word; the same at 19.6, against the end that begins)
    for t, d, b, c, v, h, ar, s in (
        (14.8, 1.6, 'Bb1', 'Bb2 F3', 'A3 D4', 'F4 C5', 'Bb2 F3 A3 D4 F4 C5', 0),
        (16.4, 1.6, 'G1', 'G2 D3', 'F3 D4', 'D4 F4', 'G2 D3 F3 C4 D4 A4', 0),
        (18.0, 1.6, 'Eb2', 'Bb2 G3', 'G3 D4', 'G4 D5', 'Eb3 G3 D4 F4 G4 D5', 0),
        (19.6, 3.4, 'D2', 'A2 D3', 'F#3 A3', 'E4 A4', 'D3 A3 D4 F#4 A4 E5', -1)):
        first, end = t == 14.8, t == 19.6; a = .1 if first else .3; r = 1.4 if end else .35
        p('boom', t, b, 2.2, (-19.5 if first else -20.5) + s, send=-15, layer='heart', **ex); p('frame', t, None, .9, (-29 if first else -33) + s, release=.3, tone=1100, send=-5, shift=-6, layer='heart', **ex)
        if not end: p('heart', t + 2 * E, b, .9, -28, send=-14, layer='heart', **ex)
        p('sub', t, b, d - .05, -19.5 + s, attack=.05 if first else .15, release=.8 if end else .12, send=-30, **ex)
        p('pizz', t, b, d, -20 + s, vel=.5, release=.4, tone=3000, send=-9, **ex)
        p('bass', t - .05, b, d + .05, -23 + s, attack=.15, release=r, send=-9, tone=1200, **ex)
        p('cello', t - a / 2, c, d + .1, -21.5 + s, vel=.3, attack=a, release=r, wide=.35, send=-6, tone=3400)
        p('violas', t - a / 2, v, d + .1, -22.5 + s, attack=a, release=r, wide=.45, send=-5, tone=5500, layer='strings')
        p('violins', t - a / 2, h, d + .1, -26 + s, attack=a * 1.3, release=r, wide=.55, send=-3, tone=12000, layer='strings')
        p('pad', t - .1, c + ' ' + v.split()[1], d + .15, -25 + s, attack=.15, release=r, wide=.65, send=-8, bright=750)
        n = ar.split()
        for k, m in enumerate(n): p('harp', t + (k * .07 if first else k * E / 2), m, (3.2 if end else d - k * (.07 if first else E / 2)), -25 - k * .5 + s * 2, release=.8 if end else .25, pan=-.45 + .18 * k, send=-2, tone=10000)
    for k, m in enumerate('D5 F5 A5 C6'.split()): p('chimes', 15.25 + k * .2, m, 1.9 - k * .2, -37 + k, pan=-.4 + .27 * k, release=.7, send=1, tone=8000, layer='light', **ex)      # the light runs over the gold

    song = f'D5:{2*E} C5:{E} Bb4:{1.5*E} A4:{1.5*E} G4:{2*E} A4:{E} F#4:3.4'
    down = re.sub(r'(\d):', lambda m: f'{int(m[1]) - 1}:', song)          # the same an octave lower
    p('violin', 14.27, 'C5', .55, -26, attack=.25, release=.15, pan=-.05, send=-4, tone=5000, **ex)
    M.line('violin', 14.8, song, -18.5, vel=.2, pan=-.05, send=-4, hall='night', tone=6000, last=1.3, attack=.13)
    M.line('clarinet', 14.8, down, -20.5, last=1.3, **sing)
    M.line('solo', 14.8, down, -23, vel=.2, pan=-.15, send=-5, tone=3500, last=1.3)

    # 19.6  the last light
    p('chimes', 19.62, 'F#5', 3.2, -32, send=3, tone=4500, layer='light', **ex); p('glass', 20.7, 'D6', 2.2, -36, send=3, layer='light', **ex); p('chimes', 21.2, 'A5', 1.7, -34, send=3, tone=4000, layer='light', **ex)
    M.end(19.8, 22.95, dark=1800, curve=2.1)
    return M
