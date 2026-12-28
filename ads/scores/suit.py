"""Made to measure. 23.4 seconds, 66 a minute, G minor that ends in B flat major. A trio in a small room, at night, after eight.
The bars begin at 1.09 4.73 8.36 12.0 15.64, so the full moment at 12.0 is the first beat of a bar. 0.18 is the beat before the first bar.
Chords:  Gm9 | Ebmaj9 | Am7b5  D7b9 | (12.0) Gm9  Ebmaj9 | Cm9 F13 (17.45) Bbmaj9, and it rings
Double bass plucked, brushes on a snare, one warm piano, dry and near. From 12.0 the cellos are under it."""
CUTS = [0, 1.1, 4.7, 8.4, 10.2, 12, 13.8, 15.6, 17.4, 19, 20.5, 23.4]
B = 60 / 66


def score(Story):
    M = Story(23.4, bpm=66, loud=-18.0, human=.009); p = M.play; M.tilt = (-1.5, 3); M.mark(1.09, 4.73, 8.36, 12.0, 15.64, 17.45); at = lambda bar, beat: 12.0 + ((bar - 4) * 4 + beat - 1) * B
    M.halls['near'] = (.55, 5, .6, .5); near = dict(hall='near', send=-9)
    p('room', -.3, None, 23.4, -55, send=-30, hall='near')

    # the bass: two notes a bar, then it walks to the full moment
    for t, n, v, d in ((.18, 'D2', -24, .8), (at(1, 1), 'G1', -23, 1.7), (at(1, 3), 'D2', -26, 1.5), (at(1, 4.5), 'F2', -29, .4), (at(2, 1), 'Eb2', -26, 1.7), (at(2, 3), 'Bb1', -25, 1.5), (at(2, 4.5), 'Bb1', -29, .4),
                       (at(3, 1), 'A1', -25, .85), (at(3, 2), 'C2', -23, .85), (at(3, 3), 'D2', -23, .85), (at(3, 4), 'F#1', -23, .8)):
        p('pizz', t, n, d, v, vel=.3, release=.18, tone=3500, **near)
    for t, n, v, d in ((at(4, 1), 'G1', -17, 1.75), (at(4, 2.5), 'G1', -23, .4), (at(4, 3), 'Eb2', -20.5, 1.6), (at(4, 4.5), 'Bb1', -23, .4), (at(5, 1), 'C2', -18, .88), (at(5, 2), 'F1', -18, .88), (at(5, 3), 'Bb1', -18, 2.4)):
        p('pizz', t, n, d, v, vel=.6, release=.3, tone=4500, **near); p('sub', t, n, min(d, 1.6), v - 9, attack=.03, release=.25, send=-30, hall='near', exact=True)

    # the brushes: a slow circle on each beat, a small stroke on two and four
    for k in range(-1, 26):
        t = 1.09 + (k - 0) * B; t = at(1, 1) + k * B
        if t > 17.5: break
        full = t > 11.9; p('brush', t - .10, None, .98, (-34 if full else -38) - (k % 2) * 1.5, pan=-.18 if k % 2 else .18, send=-14, hall='near', layer='brushes')
        if k % 2: p('tap', t, None, .2, -31 if full else -36, pan=.1, send=-11, hall='near', layer='brushes')
    p('cymbal', 12.0, None, 3.5, -38, release=1, cut=300, send=-10, hall='near', pan=.3); p('brush', 17.45, None, 2.2, -41, send=-10, hall='near', layer='brushes')

    # the piano: a chord, and then it waits
    warm = dict(tone=5000, release=.35, spread=.013, wide=.3, **near)
    for t, n, d, v in ((at(1, 1), 'F3 Bb3 D4', 3.4, -27), (at(2, 1), 'G3 Bb3 D4 F4', 3.5, -27), (at(3, 1), 'G3 C4 Eb4', 1.75, -26), (at(3, 3), 'F#3 C4 Eb4', 1.75, -25)): p('piano', t, n, d, v, vel=.4, **warm)
    for t, n, d, v in ((at(4, 1), 'F3 Bb3 D4 A4', 1.8, -22.5), (at(4, 3), 'G3 Bb3 D4 F4', 1.8, -23.5), (at(5, 1), 'Eb3 Bb3 D4 G4', .92, -23.5), (at(5, 2), 'Eb3 A3 D4 G4', .92, -23.5)): p('piano', t, n, d, v, vel=.45, **{**warm, 'tone': 7000})
    for t, n, d, v in ((at(1, 3), 'F3 Bb3 D4', 1.7, -31), (at(2, 3), 'G3 Bb3 D4 F4', 1.7, -30), (at(4, 2.5), 'Bb3 D4 A4', .6, -30), (at(4, 4.5), 'Bb3 D4 F4', .4, -30)): p('piano', t, n, d, v, vel=.2, **warm)        # the hand comes back, softer
    # the warmth of the room between the notes: nothing falls into a hole under a word
    for t, n, d, v in ((-.3, 'A3 D4', 1.5, -36), (at(1, 1), 'Bb3 D4 F4', 4 * B, -35), (at(2, 1), 'Bb3 D4 G4', 4 * B, -34), (at(3, 1), 'G3 C4 Eb4', 2 * B, -31), (at(3, 3), 'F#3 C4 Eb4', 2 * B - .1, -30),
                       (at(4, 1), 'Bb3 D4 A4', 2 * B, -29), (at(4, 3), 'Bb3 D4 G4', 2 * B, -29), (at(5, 1), 'Bb3 D4 G4', B, -29), (at(5, 2), 'A3 D4 G4', B, -29), (at(5, 3), 'A3 D4 F4', 5.6, -26)):
        p('pad', t - .08, n, d + .1, v, attack=.35, release=1.4 if t > 17 else .25, wide=.6, send=-8, hall='near', bright=900)
    for t, n, d, v in ((.18, 'A4', 1.2, -25), (at(1, 3.67), 'D5', .5, -29), (at(1, 4.33), 'C5', .5, -30), (at(2, 4.5), 'A4', .5, -29), (at(3, 1), 'C5', .9, -27), (at(3, 2), 'Eb5', .9, -26), (at(3, 3), 'A4', .9, -26), (at(3, 4), 'C5', .75, -26),
                       (at(4, 1), 'D5', 1.8, -24), (at(4, 4.6), 'F5', .5, -27), (at(5, 1), 'D5', .92, -26), (at(5, 2), 'A4', .92, -26)): p('piano', t, n, d, v, vel=.4, tone=6500, release=.3, pan=.12, **near)

    # 12.0  the low cellos come in under the trio
    for t, d, n, v in ((12.0, 2 * B, 'G2 D3', -23), (at(4, 3), 2 * B, 'Bb2 G3', -24), (at(5, 1), B, 'G2 Eb3', -23.5), (at(5, 2), B, 'A2 Eb3', -23.5), (at(5, 3), 5.5, 'Bb2 F3', -24.5)):
        end = t > 17; p('cello', t - .06, n, d + .08, v, vel=.3, attack=.14, release=1.5 if end else .22, wide=.35, tone=4000, send=-7, hall='near', exact=True)
        p('violas', t - .06, {12.0: 'Bb3', at(4, 3): 'Bb3', at(5, 1): 'Bb3', at(5, 2): 'A3'}.get(t, 'A3 D4'), d + .08, v - 4, attack=.2, release=1.6 if end else .22, tone=3000, send=-6, hall='near', layer='cello', exact=True)

    # 17.45  home, in the major. It rings, and the piano says two last words
    p('piano', at(5, 3), 'Bb2 F3 A3 D4', 5.8, -23.5, vel=.35, tone=5500, spread=.06, wide=.3, release=1, send=-5, hall='room')
    for t, n, v in ((at(5, 3) + .3, 'F4', -27), (at(5, 3) + 1.08, 'C5', -26.5), (at(5, 3) + 2.05, 'F5', -31), (at(5, 3) + 3.1, 'D5', -34)): p('piano', t, n, 2.6, v, vel=.2, tone=5500, release=1, send=-3, hall='room', pan=.1)
    M.strength((0, 0), (11.2, .5), (11.85, -1), (12.0, 1), (18, 1), (19.6, 2), (23.4, 2)); M.end(19.9, 23.36, curve=2.4)
    return M
