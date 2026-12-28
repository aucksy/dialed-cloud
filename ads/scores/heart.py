"""It has a heart. 24 seconds, C minor that rises to E flat major. 75 a minute, and from the great moment broader: 63.
0.9 2.0 3.3 the light beats, and only a heart and a watch are heard | 5.6 the open machine: low strings and tuba | 8.8 the ship's instrument: horns | 12.0 the great moment | 19.6 the end
Bars: 5.6 8.8 (3.2 s) | 12.0 15.8 19.6 (3.8 s, two chords each). Chords:  C, alone | Cm(add9) | Abmaj7  (10.4) Bbsus Bb | (12.0) Eb  Bb/D | (15.8) Cm9  (17.7) Abmaj7 Bbsus | (19.6) Eb
The bass walks down like a king on stairs: Eb D C Bb-Ab. The horns sing low, a high string line comes over them at 15.8. The heart is the first and the last thing."""
CUTS = [0, .9, 2, 3.3, 5.6, 7.2, 8.8, 10.4, 12, 13.9, 15.8, 17.7, 19.6, 21, 24]
Q = .95


def score(Story):
    M = Story(24.0, bpm=63, loud=-18.5, human=.007); p = M.play; M.tilt = (-1, 2.5); M.mark(.9, 2.0, 3.3, 5.6, 8.8, 12.0, 19.6); ex = dict(exact=True)
    M.halls['engine'] = (2.2, 18, .5, .7)

    def beat(t, n, v, far=-12, layer='heart'):
        """One heart beat: deep, with a skin and a soft low piano string, so a phone can play it too."""
        p('heart', t, n, .95, v, send=far, layer=layer, **ex); p('boom', t, n, .8, v - 5, send=far, layer=layer, **ex)
        for k, w in ((0, 0), (.27, -4)): p('frame', t + k, None, .5, v - 2 + w, release=.15, tone=1200, send=far + 4, shift=-6, layer=layer, **ex); p('piano', t + k, str(n)[:-1] + str(int(n[-1]) + 1), .5, v - 1 + w, vel=.1, release=.22, tone=1400, send=far + 4, layer=layer, **ex)

    # 0.0-5.6  a heart and a watch, and the room they are in
    p('room', -.3, None, 6.2, -50, attack=.8, release=.8, send=-20, **ex); p('sub', .3, 'C2', 5.3, -36, attack=1.2, release=.2, send=-30, swell=[(0, 0), (.4, 2), (1, 5)], **ex)
    p('pad', .5, 'C3 G3 C4', 5.2, -37, attack=1.4, release=.5, wide=.5, send=-6, swell=[(0, 0), (.4, 2), (1, 6)], **ex); p('bassflat', 1.0, 'C3', 4.7, -36, attack=1.4, release=.4, send=-6, tone=1200, swell=[(0, 0), (1, 7)], **ex)
    for i, t in enumerate((.9, 2.0, 3.3, 4.45)): beat(t, 'C2', -24 + i * .7)
    t = .35
    while t < 5.5: p('tick', t, None, .1, -39, pan=.3, send=-8, layer='tick', **ex); t += .4
    for k in range(16): p('tick', 5.6 + k * .4, None, .1, -43, pan=.3, send=-8, layer='tick', **ex)
    for k in range(32): p('tick', 12.0 + k * Q / 2, None, .1, -44, pan=.3, send=-8, layer='tick', **ex)

    # 5.6-12.0  layer by layer: the heart is the pulse of the music now
    for i in range(8):
        n = 'C2' if i < 4 else 'Ab1' if i < 6 else 'Bb1'; beat(5.6 + i * .8, n, -24.5 + i * .5 - 3 * (i % 2))
        p('pizz', 5.6 + i * .8, n, .75, -27 + i * .7 - 2 * (i % 2), vel=.35, release=.15, tone=2500, send=-9, layer='pulse')
        if i > 1: p('pizz', 6.0 + i * .8, n[:-1] + str(int(n[-1]) + 1), .35, -32 + i * .7, vel=.3, release=.12, tone=2500, send=-9, layer='pulse')
    for i, (t, d, b, c, v) in enumerate(((5.6, 3.2, 'C2', 'G2 Eb3', 'G3 D4'), (8.8, 1.6, 'Ab1', 'Ab2 Eb3', 'G3 C4'), (10.4, 1.5, 'Bb1', 'Bb2 F3', 'Bb3 Eb4'))):
        w = i * 1.6
        p('sub', t, b, d - .05, -28 + w, attack=.15, release=.1, send=-30, **ex); p('tuba', t - .08, b, d + .05, -32 + w, attack=.3, release=.25, tone=900, send=-8)
        p('cello', t - .12, c, d + .15, -27.5 + w, attack=.35, release=.3, wide=.3, send=-7, tone=1900 + 500 * i); p('violas', t - .12, v, d + .15, -31.5 + w, attack=.5, release=.3, wide=.4, send=-6, tone=2200 + 700 * i, layer='strings')
        p('pad', t - .1, c + ' ' + v, d + .15, -32 + w, attack=.3, release=.3, wide=.6, send=-8)
    p('cello', 7.2, 'C3', 1.7, -28, attack=.5, release=.3, pan=-.2, send=-6, tone=2200)
    M.line('horn', 8.8, 'C3:0.8 Eb3:0.8 F3:1.6', -26.5, vel=.2, attack=.18, release=.2, pan=.12, send=-4, tone=2200, last=.12, swell=[(0, -2), (1, 1)])
    p('violins', 10.4, 'Bb4', 1.42, -34, attack=1.0, release=.12, pan=.25, send=-3, tone=6000, layer='strings', **ex)
    p('drumroll', 10.3, None, 1.66, -38, attack=.4, release=.06, send=-8, layer='air', **ex); p('cymbalup', 9.7, None, 2.24, -41, attack=.5, release=.06, shift=-5, send=-6, layer='air', **ex)

    # 12.0  the whole watch. Broad and proud
    M.strength((0, 4.5), (5.3, 4.5), (7.4, 3), (8.8, .5), (11.4, 0), (11.93, -1.5), (12.0, .5), (19.6, .5), (20.0, 1.5), (20.6, 2), (24, 2))
    for t, d, b, c, v, h in ((12.0, 2 * Q, 'Eb2', 'Bb2 G3', 'Bb3 Eb4', 'G4 Bb4'), (13.9, 2 * Q, 'D2', 'Bb2 F3', 'Bb3 D4', 'F4 Bb4'), (15.8, 2 * Q, 'C2', 'G2 Eb3', 'Bb3 D4', 'G4 Bb4'),
                             (17.7, Q, 'Ab1', 'Ab2 Eb3', 'G3 C4', 'Eb4 G4'), (17.7 + Q, Q, 'Bb1', 'Bb2 F3', 'Bb3 Eb4', 'F4 Bb4'), (19.6, 2.6, 'Eb2', 'Bb2 Eb3', 'G3 Bb3', 'Eb4 G4')):
        first, end = t == 12.0, t == 19.6; a = .08 if first else .22; r = .8 if end else .28; s = -1. * end
        if first: p('boom', t, 'Eb1', 2.5, -19, send=-13, layer='hit', **ex); p('drum2', t, None, 1.2, -25, release=.5, cut=40, send=-8, layer='hit', **ex); p('gong', t, None, 3.0, -38, release=1.0, send=-6, tone=3000, layer='hit', **ex)
        p('sub', t, b, d - .05, -21.5 + s, attack=.05 if first else .12, release=.6 if end else .12, send=-30, **ex); p('bass', t - .04, b, d + .04, -23 + s, attack=.1, release=r, tone=1300, send=-9, **ex)
        p('tuba', t - .04, b, d + .04, -24 + s, vel=.4, attack=.1, release=r, tone=1500, send=-7, **ex); p('cello', t - a / 2, c, d + .1, -21.5 + s, vel=.4, attack=a, release=r, wide=.35, send=-6, tone=3800)
        p('violas', t - a / 2, v, d + .1, -23.5 + s, vel=.4, attack=a, release=r, wide=.45, send=-5, tone=5500, layer='strings'); p('violins', t - a / 2, h, d + .1, -26.5 + s, vel=.4, attack=a * 1.2, release=r, wide=.55, send=-3, tone=9000, layer='strings')
        p('pad', t - .1, c + ' ' + v, d + .12, -27 + s, attack=.1, release=r, wide=.6, send=-8, bright=700)
        for k in range(round(d / Q) if not end else 0):
            beat(t + k * Q, b, -22.5 - 1 * (k % 2)); p('pizz', t + k * Q, b, .85, -21, vel=.5, release=.15, tone=3500, send=-8, layer='pulse'); p('pizz', t + (k + .5) * Q, b[:-1] + str(int(b[-1]) + 1), .4, -25, vel=.4, release=.12, tone=3000, send=-8, layer='pulse')
    song = [('Eb', 3, 1), ('G', 3, 1), ('F', 3, 1.5), ('Eb', 3, .5), ('G', 3, 1), ('Bb', 3, 1), ('C', 4, 1), ('Bb', 3, 1), ('G', 3, 2.7)]
    sing = lambda up, a=0: ' '.join(f'{n}{o + up}:{d * Q}' for n, o, d in song[a:])
    M.line('horn', 12.0, sing(0), -17.5, vel=.5, attack=.1, release=.2, pan=.12, send=-4, tone=4200, last=.9)
    M.line('horn', 12.0, sing(0), -22, vel=.2, attack=.14, release=.2, pan=-.3, send=-3, tone=3000, last=.9)
    M.line('solo', 12.0, sing(1), -21, vel=.3, attack=.12, release=.2, pan=-.1, send=-5, tone=4500, last=.9, layer='song')
    M.line('violins', 15.8, sing(2, 4), -21.5, vel=.3, attack=.2, release=.22, pan=.1, send=-3, tone=9000, last=.8, layer='song')

    # 19.6  the music goes to sleep, the heart does not. It is slower each time, and farther away
    for t, v, far in ((19.6, -20, -12), (20.65, -18, -10), (21.8, -11, -9), (22.75, -3, -7)): beat(t, 'Eb2', v, far, 'last')
    p('glass', 20.6, 'G5', 1.6, -36, release=.4, send=2, layer='light', **ex)
    M.end(19.9, 23.95, dark=1500, curve=1.9)
    return M
