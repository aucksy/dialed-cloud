"""One ball. 18 seconds that never end, 120 a minute, C major. Wood, a round bass and claps. Each landing of the ball is one note, and each note is higher. When all six roll, the whole band plays. Then only the tick of the seconds is left. Played two times; only the second time is taken (loop.py ... 18)."""
import math
import numpy as np
CUTS = [18, 20, 22.5, 24.5, 26.5, 28, 29.5, 30.86, 31.3, 33, 36]
SR = 48000
LAND = [.4, 2.5, 4.5, 6.5, 8.0, 9.5]; LEAVE = [2.0, 4.0, 6.0, 7.5, 9.0]; NOTE = ['C5', 'D5', 'E5', 'G5', 'A5', 'C6']
WIPE, BACK, UP = 12.86, 13.3, 17.6


def score(Story):
    G = Story.play.__globals__; CODE, NO, even, noise, band, high, hz = (G[k] for k in ('CODE', 'NO_NOTE', '_even', '_noise', 'band', 'high', 'hz')); G['ONE'].update({
        **{f'clap{i}': ('vcsl', f'Idiophones/Struck Idiophones/Claps/Clap_rr{i}.wav') for i in range(1, 5)},
        'conga': ('vcsl', 'Membranophones/Struck Membranophones/Conga/Conga_HitFM_v2_rr1_Sum.wav'), 'shake': ('vcsl', 'Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerLowFaster_Down_rr1.wav')})
    T = lambda d: np.arange(int(d * SR)) / SR

    def kick(m, d, seed=0):
        t = T(.32); f = hz(m) * (1 + 3.0 * np.exp(-t / .012) + .8 * np.exp(-t / .05)); return even(np.tanh(1.5 * np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-(t / .15) ** 1.5) * np.clip(t / .0015, 0, 1)))

    def round_(m, d, seed=0):
        """a round bass"""
        t = T(d); f = hz(m); y = sum((1 / k ** 1.5) * np.sin(2 * math.pi * k * f * t) / (1 + (k * f / (180 + 900 * np.exp(-t / .07))) ** 4) ** .5 for k in range(1, 16)); return even(np.tanh(1.4 * y))

    def boing(m, d, seed=0):
        """the ball flies: one soft tone that goes up and comes down"""
        t = T(d); u = t / d; f = hz(m) * 2 ** (.9 * np.sin(math.pi * np.minimum(1, u * 1.05)) ** .8); y = np.sin(2 * math.pi * np.cumsum(f) / SR); y = y + .18 * np.sin(4 * math.pi * np.cumsum(f) / SR); return even(y * np.clip(t / .012, 0, 1) * np.clip((1 - u) / .25, 0, 1) * (.35 + .65 * (1 - u)))

    def rise_(m, d, seed=0):
        t = T(d); u = t / d; f = hz(m) * 2 ** (2.2 * u ** 1.4); return even((np.sin(2 * math.pi * np.cumsum(f) / SR) + .3 * band(noise(d, 3, .4)[:, 0], 500, 4000, 1)) * u ** 1.2 * np.clip((1 - u) / .06, 0, 1))

    def roll(m, d, seed=0):
        """a small hard ball rolls in its channel"""
        t = T(d); n = noise(d, 40 + seed, .5); a = band(n, 260, 900, 1) + .35 * band(n, 1800, 4200, 1); g = 1 + .35 * np.sin(2 * math.pi * 7.3 * t + seed) + .2 * np.sin(2 * math.pi * 11.9 * t); return even(a * (g * np.clip(t / .05, 0, 1) * np.clip((d - t) / .06, 0, 1))[:, None])

    def tok(m, d, seed=0):
        """wood on wood: the second"""
        t = T(.09); f = hz(m); return even((np.sin(2 * math.pi * f * t) + .5 * np.sin(2 * math.pi * 2.76 * f * t)) * np.exp(-t / .013) * np.clip(t / .0006, 0, 1))

    def thump(m, d, seed=0):
        t = T(.5); f = hz(m) * (1 + 1.2 * np.exp(-t / .04)); return even(np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / .16) * np.clip(t / .004, 0, 1))
    for fn in (kick, round_, boing, rise_, roll, tok, thump): CODE[fn.__name__] = fn
    NO.update({'roll'})

    M = Story(37, bpm=120, loud=-14.0, human=.003); p = M.play; M.halls.update(club=(.8, 9, .7, .7), small=(.4, 5, .8, .6)); M.tilt = (.5, 1.2); M.body = .3; X = dict(exact=True)
    M.mark(18, 20.5, 22.5, 24.5, 26, 27.5, 30, 31.3, 36)
    dry = dict(send=-24, hall='small'); wet = dict(send=-9, hall='club')
    CH = {'C': ('C2', 'E4 G4 C5'), 'A': ('A1', 'E4 A4 C5'), 'F': ('F1', 'F4 A4 C5'), 'G': ('G1', 'D4 G4 B4')}

    def once(o):
        lands = list(zip(LAND, NOTE)) + [(BACK, 'C5')]
        for i, (t, n) in enumerate(lands):                                                # the landing: the loudest thing in the film
            up = n[:-1] + str(int(n[-1]) + 1); p('marimba', o + t, n, .9, -15, vel=.95, release=.5, layer='ball', **wet); p('marimba', o + t, n[:-1] + str(int(n[-1]) - 1), .6, -20, vel=.8, release=.4, layer='ball', **wet); p('glock', o + t, up, 1.0, -25, release=.6, layer='ball', **wet); p('tok', o + t, 'C6', .09, -20, layer='ball', **dry, **X)
        for i, t in enumerate(LEAVE): p('boing', o + t, ('G4', 'A4', 'B4', 'D5', 'E5')[i], LAND[i + 1] - t, -23, layer='fly', release=.03, **wet, **X)
        for i, (a, b) in enumerate(zip(LAND, LEAVE + [12.5])): p('roll', o + a + .02, None, b - a, -36 + (3 if i in (2, 3) else 0), pan=(-.2, .2, -.25, .25, -.2, .2)[i], layer='roll', release=.03, **dry, **X)
        p('rise_', o + 12.5, 'C3', WIPE - 12.5, -17, layer='fly', release=.03, **wet, **X); p('thump', o + WIPE, 'C2', .5, -11, layer='fly', release=.03, **dry, **X); p('boing', o + WIPE + .06, 'G4', BACK - WIPE - .06, -24, layer='fly', release=.03, **wet, **X)
        p('rise_', o + UP, 'C4', .36, -26, layer='fly', release=.03, **wet, **X)
        beats = lambda a, b, s=.5: [a + k * s for k in range(int(round((b - a) / s)))]
        for t in beats(2.5, 12.5): p('kick', o + t, 'F1', .3, -14.5, layer='kick', **dry, **X)
        for t in beats(4.5, 12.5, 1.): q = o + t + .0; [p(f'clap{int(t) % 4 + 1}', q + .5 - .006 if t % 1 == 0 else q, None, .4, -23, layer='clap', send=-10, hall='club', **X)]
        for t in beats(0.5, 2.5, .5) + beats(13.5, 17.5, .5): p('conga', o + t, None, .3, -30, pan=.3, layer='perc', **dry)
        for t in beats(6.5, 12.5, .125): k = int(round(t * 8)) % 4; p('shake', o + t, None, .1, -36 + (4 if k == 2 else 0) - (2 if k % 2 else 0), pan=-.3, layer='perc', **dry)
        for t in beats(4.5, 12.5, .25): k = int(round(t * 4)) % 2; p('conga', o + t + .125, None, .3, -29 - 2 * k, pan=.35, layer='perc', **dry)
        prog = [(2.5, 'C'), (3.5, 'C'), (4.5, 'A'), (5.5, 'A'), (6.5, 'F'), (7.5, 'G'), (8.5, 'C'), (9.5, 'A'), (10.5, 'F'), (11.5, 'G')]
        for t, c in prog:
            root, ch = CH[c]; m = G['midi'](root)
            for a, up, d, g in ((0, 0, .2, 0), (.375, 0, .12, -3), (.625, 12, .1, -3), (.75, 0, .18, -1)): p('round_', o + t + a, [m + o_] if (o_ := up) is not None else None, d, -14.5 + g, release=.03, layer='bass', **dry, **X)
            v = -27 + min(5, .7 * (t - 2.5))
            for k, a in enumerate((0, .25, .375, .625, .75)): p('marimba', o + t + a, ch.split()[(k * 2) % 3], .2, v - (2 if k % 2 else 0), vel=.55, release=.15, pan=-.25 + .12 * k, layer='wood', send=-13, hall='small')
            if t >= 6.5: [p('piano', o + t + a, ch, .1, -25, vel=.75, release=.06, wide=.5, layer='piano', send=-11, hall='club') for a in (.25, .75)]
        # all six roll: a tune over the band
        for t, n, d in ((10.5, 'C6', .25), (10.75, 'A5', .2), (11., 'C6', .3), (11.375, 'F6', .3), (11.75, 'E6', .2), (12., 'D6', .22), (12.25, 'G6', .25)): p('piano', o + t, n + ' ' + n[:-1] + str(int(n[-1]) - 1), d, -21, vel=.9, release=.1, layer='tune', **wet); p('glock', o + t, n, .5, -30, release=.3, layer='tune', **wet)
        # only the seconds are left, then a warm end that runs into the start
        for t in (13, 14, 15, 16, 17): p('tok', o + t, 'G5' if t % 2 else 'E5', .09, -21, layer='tick', send=-14, hall='small', **X)
        for t, ch, r in ((13.3, 'E4 G4 C5', 'C2'), (14.5, 'E4 A4 C5', 'A1'), (15., 'F4 A4 C5', 'F1'), (16., 'D4 G4 B4', 'G1'), (17., 'D4 G4 C5', 'G1')):
            p('piano', o + t, ch, .9, -26, vel=.5, release=.5, wide=.6, layer='piano', **wet); p('round_', o + t, r, .5, -17, release=.1, layer='bass', **dry, **X)
        for t, n in ((15., 'A5'), (15.25, 'C6'), (15.5, 'F6'), (16., 'D6'), (16.25, 'B5'), (16.5, 'G5'), (17., 'C6')): p('marimba', o + t, n, .4, -23, vel=.6, release=.3, layer='tune', **wet)
    once(0); once(18)
    p('round_', 36, 'C2', .2, -30, layer='bass', **dry, **X)
    return M
