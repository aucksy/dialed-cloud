"""After midnight. 24 seconds, 60 a minute, A flat major that sleeps in F minor.
0.0 a warm lamp | 3.0 the switch | 3.0-4.5 dark | 4.5 something wakes | 7.0 8.6 10.2 11.8 13.4 five lights | 15.0 the warm, deep moment | 19.5-24.0 the long end
Chords:  Abmaj9 | (nothing) | Fm  Ab6  Bbm9  Dbmaj9  Eb9sus | Abmaj9  (18.0) Dbmaj9 | (19.5) Abmaj9
The bass climbs F Ab Bb Db Eb, the top of the strings climbs Ab C Db Eb F, and both arrive at 15.0. The song: Eb up to C (a sixth), Bb, F, Eb, C."""
CUTS = [0, 3, 4.5, 7, 8.6, 10.2, 11.8, 13.4, 15, 16.5, 18, 19.5, 21, 22.5, 24]
LIGHT = [7.0, 8.6, 10.2, 11.8, 13.4]


def score(Story):
    M = Story(24.0, bpm=60, loud=-18.0); M.tilt = (-1, 2.5); p = M.play; M.mark(3.0, *LIGHT, 15.0, 19.5)

    # 0.0  one warm lamp. The room is small; at 3.0 everything stops, and only the room answers
    lamp = dict(hall='room', release=.05, send=-6, exact=True)
    p('cello', -.35, 'Ab2 Eb3', 3.35, -27, attack=.5, wide=.35, tone=1500, **lamp)
    p('violas', -.35, 'G3 C4', 3.35, -31, attack=.6, wide=.45, tone=1700, layer='strings', **lamp)
    p('pad', -.35, 'Ab2 Eb3 C4', 3.35, -30, attack=.5, wide=.6, **lamp)
    p('sub', -.3, 'Ab1', 3.3, -29, attack=.5, **lamp)
    p('room', -.3, None, 3.3, -52, attack=.4, **{**lamp, 'send': -20})
    for t, n, v in ((.12, 'Eb4', -27), (.62, 'C5', -29), (2.30, 'Bb4', -29)): p('piano', t, n, 3.0 - t, v, vel=.1, tone=1500, pan=.15, **{**lamp, 'send': -2})

    # 3.0  the switch
    p('click', 3.0, None, .2, -25, hall='room', send=-9, tone=5200, exact=True, layer='switch')
    p('clack', 3.0, None, .2, -27, hall='room', send=-7, tone=2600, exact=True, layer='switch', shift=-3)
    p('sub', 3.12, 'F1', 1.0, -33, attack=.75, release=.32, send=-30, exact=True)          # the dark breathes in, once
    # one note of the lamp chord stays behind in the dark, C on the violas and an octave under it on the cellos: a phone can play it, and it grows until the first light
    stay = [(0, 0), (.2, 1.5), (.45, 1.5), (.6, 2.5), (.8, 4.5), (1, 6)]
    p('violas', 2.2, 'C4', 5.0, -31.5, attack=1.0, release=.35, send=-5, tone=1900, swell=stay, exact=True, even=.9, layer='stay'); p('cello', 2.2, 'C3', 5.0, -33, attack=1.0, release=.35, send=-6, tone=1500, swell=stay, exact=True, even=.9, pan=-.15, layer='stay')
    p('breath', 3.1, None, 1.35, -58, send=-6, exact=True)

    # 4.5  something wakes
    p('wine', 4.45, 'C5', 2.7, -29, attack=1.6, release=.9, send=-2, swell=[(0, -11), (.5, -5), (1, 0)], exact=True)
    p('glass', 4.5, 'C6', 2.2, -43, attack=.35, send=2, exact=True)
    p('sub', 5.4, 'F1', 1.7, -33, attack=1.4, release=.3, send=-30, exact=True)
    p('chimes', 7.0, 'C5', 1.9, -34, back=True, grow=2.4, send=-3, tone=3000)

    # 7.0  five lights in the dark, each a little stronger
    bass = ['F1', 'Ab1', 'Bb1', 'Db2', 'Eb2']; low_ = ['C3', 'Eb3', 'F3', 'Ab2', 'Bb2']; mid = ['Ab3', 'Ab3 C4', 'Ab3 Db4', 'F3 C4 Eb4', 'Ab3 Db4 F4']; top = ['C5', 'F5', 'Ab5', 'C6', 'Eb6']
    even = [1, 1.5, -5, -1, -.5]            # the bells ring very differently: this makes the five lights equal
    for i, t in enumerate(LIGHT):
        up = min(i, 3) * 1.4; d = 1.6 if i < 4 else 1.32          # the last one lets go early: a breath before the big moment
        p('boom', t, bass[i], 1.5, -25 + up * .8, send=-16, exact=True, layer='pulse'); p('drum', t, None, .7, -33 + up * .8, release=.25, send=-10, exact=True, layer='pulse', cut=45)
        p('boom', t + .8, bass[i], .9, -34 + up * .8, send=-16, exact=True, layer='pulse')
        p('sub', t, bass[i], d - .05, -29 + up * .7, attack=.12, release=.12, send=-30, exact=True)
        p('bass', t - .06, bass[i], d + .05, -30 + up, vel=.2, attack=.25, release=.25, send=-10, tone=900, exact=True)
        p('cello', t - .12, low_[i], d + .2, -30.5 + up * .8, attack=.4, release=.35, pan=-.3, send=-6, tone=1800 + 250 * i)
        p('violas', t - .12, mid[i], d + .2, -33.5 + up * .8, attack=.45, release=.4, wide=.45, send=-4, tone=2200 + 500 * i, layer='strings')
        p('violins', t - .15, ('Ab4', 'C5', 'Db5', 'Eb5', 'F5')[i], d + .2, -34.5 + up * .7, attack=.5, release=.35, pan=.3, send=-2, tone=6000, layer='strings')        # the same climbing line, an octave up: a phone plays this one
        for k in (.4, 1.2): p('tick', t + k, None, .1, -49 + i, pan=.35, send=-8, layer='tick')
        p('chimes', t, top[i], 3.2, -31 + i * .7 + even[i], vel=.2, release=.9, pan=(-.35, .3, -.1, .4, 0)[i], send=0, tone=9000, exact=True, layer='light')
        p('glass', t, top[i], 3.0, -38 + i * .7 + even[i], release=.9, pan=(-.35, .3, -.1, .4, 0)[i], send=2, exact=True, layer='light')
        p('piano', t + .01, top[i][:-1] + str(int(top[i][-1]) - 1), 2.4, -32 + i * .7, vel=.1, release=.6, send=0, tone=1500, pan=.1)
    p('violins', 13.0, 'F5', 1.75, -40, attack=1.5, release=.15, send=-2, tone=7000, swell=[(0, -8), (1, 0)], layer='strings', exact=True)
    p('cymbalup', 12.55, None, 2.35, -39, attack=.5, release=.12, send=-6, shift=-5, exact=True, layer='air')
    p('rise', 13.2, None, 1.72, -36, send=-8, exact=True, layer='air', release=.02)

    # 15.0  the warm, deep moment
    for t, n, v in ((15.0, 'Ab1', -15.5), (16.5, 'Ab1', -18), (18.0, 'Db2', -18)):
        p('boom', t, n, 2.0 if t == 15 else 1.4, v, send=-16, exact=True, layer='pulse'); p('drum', t, None, 1.0, v - 9, release=.4, send=-10, cut=45, exact=True, layer='pulse')
    for t, d, b, c, v, h in ((15.0, 3.0, 'Ab1', 'Ab2 Eb3', 'Bb3 C4', 'Eb4 G4 C5'), (18.0, 1.5, 'Db2', 'Ab2 F3', 'Ab3 C4', 'Eb4 Ab4 C5'), (19.5, 2.3, 'Ab1', 'Ab2 Eb3', 'Bb3 C4', 'Eb4 G4 C5')):
        end = t == 19.5; r = 1.5 if end else .28; a = .10 if t == 15 else .35
        p('sub', t, b, d - .05, -19 - 2 * end, attack=.06 if t == 15 else .15, release=.9 if end else .12, send=-30, exact=True)
        p('bass', t - .05, b, d + .05, -21 - end, vel=.3, attack=.12, release=r, send=-9, tone=1200, exact=True)
        p('cello', t - a / 2, c, d + .1, -22.5 - end, vel=.3, attack=a, release=r, wide=.35, send=-6, tone=3600)
        p('violas', t - a / 2, v, d + .1, -23.5 - end, attack=a, release=r, wide=.4, send=-5, tone=6000, layer='strings')
        p('violins', t - a / 2, h, d + .1, -26 - end, attack=a * 1.3, release=r, wide=.5, send=-3, tone=11000, layer='strings')
        p('pad', t - .1, c, d + .15, -26 - end, attack=.2, release=r, wide=.6, send=-8, bright=750)
    p('harp', 15.0, 'Ab2 Eb3 Ab3 C4 Eb4 G4 Bb4', 3.2, -33, spread=.045, wide=.5, send=-3, release=.9)
    p('piano', 15.0, 'Ab2 Eb3 C4', 2.9, -27, vel=.4, spread=.012, send=-4, tone=2400); p('chimes', 15.0, 'C6', 3.5, -31, send=0, tone=9000, exact=True, layer='light')
    p('piano', 16.5, 'G4', 1.4, -30, vel=.3, send=-1, tone=2200); p('piano', 18.0, 'Db3 Ab3 F4', 1.5, -29, vel=.35, spread=.012, send=-3, tone=2300)
    M.strength((0, 0), (13.4, 0), (14.2, -1), (14.9, -3), (15.0, 1.5), (24, 1.5))        # the breath before, and then the music picks up
    song = 'Eb3:0.8 C4:1.5 Bb3:1.5 F4:0.95 Eb4:0.55 C4:2.7'
    p('solo', 14.2, 'Eb3', .9, -23, attack=.3, release=.2, pan=-.08, send=-5, tone=4000, exact=True)
    M.line('solo', 15.0, song[8:], -17.5, vel=.2, pan=-.08, send=-6, tone=5000, last=1.5, swell=[(0, -3), (.35, 0), (1, -1.5)])
    M.line('cello', 15.0, song[8:], -24, vel=.2, pan=-.25, send=-5, tone=2600, last=1.6, layer='song2', swell=[(0, -3), (.4, 0), (1, -1.5)])

    # 19.5  the long way out: the chord rings, the piano says three more notes, one glass is the last light
    p('boom', 19.5, 'Ab1', 3.0, -18, send=-14, exact=True, layer='pulse')
    p('piano', 19.5, 'Ab2 Eb3 Bb3 G4', 4.4, -28, vel=.3, spread=.07, send=-2, tone=2200, release=1)
    for t, n, v in ((20.6, 'Eb5', -28), (21.35, 'Bb4', -29), (22.2, 'C5', -28)): p('piano', t, n, 2.5, v, vel=.15, send=2, tone=1900, release=1)
    p('chimes', 20.6, 'Eb5', 3.3, -34, send=3, tone=4000, exact=True, layer='light'); p('chimes', 22.2, 'C6', 1.8, -33, send=3, tone=4000, exact=True, layer='light')
    M.end(20.0, 23.95)
    return M
