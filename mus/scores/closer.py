"""Look closer. 16 seconds that never end, 120 a minute, F major. House that gets one more layer in each room. It is played two times; only the second time is taken (loop.py), so the end runs into the start."""
import math
import numpy as np
CUTS = [16, 18, 20, 22, 23.5, 25, 26, 27, 28, 31, 32]
SR = 48000


def score(Story):
    G = Story.play.__globals__; CODE, NO, even, noise, band, low, high, hz = (G[k] for k in ('CODE', 'NO_NOTE', '_even', '_noise', 'band', 'low', 'high', 'hz')); G['ONE'].update({
        **{f'clap{i}': ('vcsl', f'Idiophones/Struck Idiophones/Claps/Clap_rr{i}.wav') for i in range(1, 5)}, 'tamb': ('vcsl', 'Idiophones/Struck Idiophones/Tambourine 4 - Legacy/tamb2_rr1.wav'),
        'cow': ('vcsl', 'Idiophones/Struck Idiophones/Cowbells/Cowbell2_Normal_v2_rr1_Mid.wav'), 'conga': ('vcsl', 'Membranophones/Struck Membranophones/Conga/Conga_HitFM_v2_rr1_Sum.wav'),
        'shake': ('vcsl', 'Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerLowFaster_Down_rr1.wav'), 'tri': ('vcsl', 'Idiophones/Struck Idiophones/Triangles/Triangle3_Hit_v2_rr1_Mid.wav')})
    T = lambda d: np.arange(int(d * SR)) / SR

    def kick(m, d, seed=0):
        t = T(.36); f = hz(m) * (1 + 3.4 * np.exp(-t / .012) + .9 * np.exp(-t / .05)); y = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-(t / .17) ** 1.5) * np.clip(t / .0015, 0, 1)
        return even(np.tanh(1.7 * y) + .10 * high(noise(.36, 3, 0)[:, 0] * np.exp(-t / .003), 1800, 1))

    def hat(m, d, seed=0, open=.03):
        n = int(max(.12, open * 5) * SR); t = np.arange(n) / SR; r = sum(np.sign(np.sin(2 * math.pi * f * t + f)) for f in (3151., 4137., 5323., 6713., 8219., 9437.)); y = .25 * r[:, None] + 1.3 * noise(n / SR, seed % 5 + 9, .5)
        return even(high(y, 7200, 3) * (np.exp(-t / open) * np.clip(t / .001, 0, 1))[:, None])

    def snapclap(m, d, seed=0):
        t = T(.3); e = sum(np.where(t >= a, np.exp(-(t - a) / .006), 0) for a in (0, .011, .021)) * .7 + np.where(t >= .03, np.exp(-(t - .03) / .07), 0); return even(band(noise(.3, 21 + seed % 3, .7), 850, 6500, 1) * e[:, None])

    def funk(m, d, seed=0, open=1500, q=.09):
        """A round bass that speaks with a small 'ow'."""
        t = T(d); f = hz(m); y = np.zeros(len(t)); cut = 140 + open * np.exp(-t / q)
        for k in range(1, 40):
            if k * f > 5000: break
            y += (1 / k) * (1 if k % 2 else .7) * np.sin(2 * math.pi * k * f * t + k * .3) / (1 + (k * f / cut) ** 4) ** .5
        return even(np.tanh(1.5 * (y + .6 * np.sin(2 * math.pi * f * t))))

    def bite(m, d, seed=0):
        """A round mouth pop, and a small one after it: the sound of a sweet thing that is gone."""
        out = np.zeros(int(.34 * SR))
        for a, f0, f1, g in ((0, 330, 980, 1), (.125, 420, 1320, .6)):
            t = np.arange(int(.075 * SR)) / SR; f = f0 + (f1 - f0) * (t / .075) ** 1.8; y = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.clip(t / .002, 0, 1) * np.exp(-(t / .042) ** 3)
            i = int(a * SR); out[i:i + len(y)] += g * (y + .12 * noise(.075, 5, 0)[:len(y), 0] * np.exp(-t / .004))
        return even(out)

    def drop(m, d, seed=0):
        t = T(.14); f = hz(m) * (1 + .9 * (t / .14) ** 1.6); return even(np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / .028) * np.clip(t / .002, 0, 1))

    def whoosh(m, d, seed=0):
        n = noise(d, seed, .8); t = np.linspace(0, 1, len(n)); a, b = band(n, 350, 1400, 1), band(n, 1600, 7000, 1); return even((a * (1 - t)[:, None] + b * t[:, None]) * (t ** 2.2 * np.clip((1 - t) / .16, 0, 1))[:, None])

    for fn in (kick, hat, snapclap, funk, bite, drop, whoosh): CODE[fn.__name__] = fn
    NO.update({'hat', 'snapclap', 'bite', 'whoosh'})

    M = Story(33, bpm=120, loud=-14.0, human=.003); p = M.play; M.halls.update(club=(.9, 10, .75, .7), small=(.45, 5, .8, .6)); M.tilt = (.5, 1.5); M.body = .35; X = dict(exact=True)
    M.mark(16, 18, 20, 22, 23.5, 25, 26, 27, 28, 32)
    C = {'F': ('F1', 'A3 C4 F4 A4', 'F2 C3'), 'C': ('E1', 'G3 C4 E4 G4', 'E2 C3'), 'D': ('D2', 'A3 C4 F4 A4', 'D2 A2'), 'A': ('A1', 'G3 C4 E4 G4', 'A2 E3'), 'B': ('Bb1', 'A3 D4 F4 A4', 'Bb2 F3'), 'G': ('C2', 'Bb3 D4 F4 G4', 'C3 G3'), 'E': ('C2', 'G3 C4 E4 G4', 'C3 G3')}
    def stab(t, n, d, v, tone=None, vel=.7):
        v -= 3.5; p('piano', t, n, d, v, vel=vel, release=.07, tone=tone, wide=.45, hall='club', send=-12); p('upright', t, n, d, v - 5, vel=.7, release=.07, tone=tone, wide=-.4, hall='small', send=-10)
    def beat4(a, b, v=-11): [p('kick', a + k * .5, 'F1', .3, v, send=-40, hall='small', layer='kick', **X) for k in range(int(round((b - a) * 2)))]
    def clap(t, v=-20): p('snapclap', t, None, .3, v, send=-10, hall='club', layer='clap', **X); p(f'clap{int(t * 2) % 4 + 1}', t - .008, None, .4, v - 1.5, send=-9, hall='club', layer='clap', pan=.1, **X)
    def hats(a, b, v=-31, ride=True):
        for k in range(int(round((b - a) * 8))):
            t = a + k * .125; s = k % 4
            if s == 2 and ride: p('hat', t, None, .3, v + 4.5, send=-18, hall='small', layer='hats', pan=.18, open=.11, **X)
            else: p('hat', t + (.008 if k % 2 else 0), None, .1, v + (0 if s == 0 else -3.5 if k % 2 else 1), send=-24, hall='small', layer='hats', pan=-.15, **X)
    def bass(t, root, v=-12.5, walk=None):          # off the beat, with an octave that jumps
        m = G['midi'](root)
        for a, o, d, g in ((.25, 0, .17, 0), (.625, 12, .09, -3.5), (.75, 0, .17, 0)): p('funk', t + a, [m + o], d, v + g, release=.03, send=-34, hall='small', layer='bass', **X)
        p('funk', t, [m], .10, v - 5, release=.03, send=-34, hall='small', layer='bass', **X)
        if walk: p('funk', t + .875, walk, .1, v - 2.5, release=.03, send=-34, hall='small', layer='bass', **X)
    def groove(t, c, v=-20.5, full=False, walk=None):
        root, ch, lo = C[c]; bass(t, root, walk=walk)
        for a, d, g in ((0, .16, 0), (.375, .10, -1.5), (.75, .13, -.6)): stab(t + a, ch, d, v + g, tone=None if full else 7000)
        p('pad', t + .22, ch, .24, -31 + 2 * full, attack=.05, release=.06, wide=.7, send=-10, hall='club', bright=1800, layer='pad', **X); p('pad', t + .72, ch, .24, -31 + 2 * full, attack=.05, release=.06, wide=.7, send=-10, hall='club', bright=1800, layer='pad', **X)

    # each dive: the room opens with a round pop, air rushes in, a harp runs up, and it lands on the beat with a bell. Each room is one step higher.
    AT = [0, 2, 4, 6, 7.5, 9, 10, 11, 12, 16]; DIVE = [1.05, 1.05, 1.10, .95, .85, .72, .74, .72, .85]
    TOP = ['F5', 'G5', 'A5', 'Bb5', 'C6', 'D6', 'E6', 'F6', 'A6', 'C5']; F_ = 'F4 G4 A4 C5 D5 F5 G5 A5 C6 D6 F6 G6 A6 C7'.split()
    sp = dict(hall='club', send=-6, layer='sparks')
    def once(o):
        for k in range(9):
            a, d = AT[k + 1], DIVE[k]; g = a - d; w = .55 * d
            p('drop', o + g - .06, ('F4', 'G4', 'A4', 'Bb4', 'C5', 'D5', 'E5', 'F5', 'C5')[k], .2, -18, send=-12, hall='small', layer='pop', **X)
            p('whoosh', o + a - w - .04, None, w + .05, -14.5 + .4 * k, send=-13, hall='club', pan=-.25 if k % 2 else .25, **X)
            n = 5 if d > .9 else 4
            for i in range(n): p('harp', o + a - d * .62 + i * d * .62 / n, F_[min(len(F_) - 1, k + i)], .4, -27 + .5 * i, pan=-.4 + .8 * i / n, release=.3, **sp)
            p('glock', o + a, TOP[k + 1] if k < 8 else 'F5', 1.0, -29, release=.6, pan=.1, **sp); p('marimba', o + a, TOP[k + 1][:-1] + str(int(TOP[k + 1][-1]) - 1), .5, -23, vel=.7, release=.3, pan=-.15, **sp)
        # one more layer at each room
        beat4(o, o + 12, -11); beat4(o + 12, o + 15.5, -11)
        for t in range(16): clap(o + t + .5, -24 if t < 2 else -20.5) if t not in (15,) else None
        for k in range(8): p('conga', o + k * .25 + .125, None, .3, -28 - (k % 2) * 2, pan=.35, send=-12, hall='small', layer='perc')
        hats(o + 2, o + 15.5, -31.5)
        for t, c, w in ((0, 'F', None), (1, 'F', 'D2'), (2, 'D', None), (3, 'D', 'A1')): bass(o + t, C[c][0], walk=w)
        for t in (0, .75, 1.5): stab(o + t, 'A3 C4 F4', .12, -23, tone=2600)
        for t in (2, 2.375, 2.75, 3.25, 3.625): stab(o + t, 'A3 C4 F4', .12, -22.5, tone=4200)
        for t, c, w in ((4, 'B', None), (5, 'B', 'C2'), (6, 'G', None), (7, 'G', None), (8, 'A', 'C2'), (9, 'D', 'C2'), (10, 'B', None), (11, 'G', 'E2'), (12, 'F', 'E2'), (13, 'A', None), (14, 'B', None)): groove(o + t, c, -20.5 + .25 * max(0, t - 6), t >= 9, w)
        for k in range(4 * 8, 15 * 8): p('shake', o + k * .125, None, .1, -36 + 2.5 * (k % 4 == 2), send=-16, hall='small', pan=-.35, layer='perc') if k % 2 == 0 else None
        for k in range(6 * 8, 15 * 8): p('tamb', o + k * .125, None, .12, -37 + (4 if k % 4 == 2 else 0) - (1.5 if k % 2 else 0), send=-16, hall='small', pan=-.3, layer='perc')
        for t, d, n in ((6, 1.5, 'E5 G5'), (7.5, 1.5, 'E5 G5'), (9, 1, 'F5 A5'), (10, 1, 'F5 Bb5'), (11, 1, 'G5 Bb5'), (12, 1, 'A5 C6'), (13, 1, 'G5 C6'), (14, 1, 'F5 Bb5'), (15, .9, 'G5 C6')): p('violins', o + t - .05, n, d + .06, -28, vel=.6, attack=.08, release=.12, wide=.6, send=-6, hall='club', layer='strings', **X)
        tune = ((9, 'A4', .3), (9.375, 'C5', .3), (9.75, 'D5', .24), (10, 'D5', .3), (10.375, 'F5', .3), (10.75, 'D5', .24), (11, 'E5', .22), (11.25, 'F5', .22), (11.5, 'G5', .22), (11.75, 'E5', .22),
                (12, 'A5', .5), (12.75, 'G5', .24), (13, 'E5', .34), (13.375, 'C5', .3), (13.75, 'E5', .24), (14, 'F5', .34), (14.375, 'D5', .3), (14.75, 'F5', .24))
        for t, n, d in tune: up = n[:-1] + str(int(n[-1]) + 1); p('piano', o + t, f'{n} {up}', d, -23, vel=.95, release=.1, wide=.2, hall='club', send=-9, layer='tune'); p('glock', o + t, up, .5, -33, release=.3, pan=.2, hall='club', send=-6, layer='sparks')
        p('cymbal', o + 12, None, 3, -29, release=1.3, cut=700, send=-10, hall='club', pan=.3); p('cymbal', o + 12, None, 1.2, -30, back=True, cut=600, send=-10, hall='club')
        for k in range(8): p('snapclap', o + 11 + k * .125, None, .2, -30 + k, send=-14, hall='small', layer='clap', **X)
        # 15-16  the last dive: the band stops, only air and a rising run, and it lands in the first room
        stab(o + 15, 'G3 Bb3 C4 E4', .2, -20.5); p('funk', o + 15, 'C2', .2, -13, release=.03, layer='bass', **X); p('tri', o + 15, None, 1, -35, release=.6, pan=-.4, send=-6, hall='club', layer='sparks')
        for k in range(4): p('snapclap', o + 15.5 + k * .125, None, .2, -28 + 1.6 * k, send=-14, hall='small', layer='clap', **X)
        p('cymbal', o + 16, None, .9, -28, back=True, cut=600, send=-10, hall='club')
    once(0); once(16)
    for t in (32, 32.5): p('kick', t, 'F1', .3, -11, send=-40, hall='small', layer='kick', **X)
    return M
