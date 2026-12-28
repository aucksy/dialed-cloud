"""ads.music_touch: the music of the film "touch", played with recorded instruments (VSCO 2 Community Edition, CC0: free for everyone).
   python ads/music_touch.py out/    -> touch-music.wav, a picture of the sound and a report. The voice is mixed in later, by hand."""
import json, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy import signal
from scipy.ndimage import map_coordinates

SR, H = 48000, os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
INST = {'piano': 'Keys/Upright Nr1/', 'harp': 'Strings/Harp/', 'cello': 'Strings/Cello Section/', 'violins': 'Strings/Violin Section/', 'violas': 'Strings/Viola Section/',
        'solo': 'Strings/Solo Violin/', 'bass': 'Strings/Solo Contrabass/', 'glock': 'Percussion/Glock/'}
RANGE = {'piano': (20, 108), 'harp': (24, 100), 'cello': (36, 76), 'violins': (55, 96), 'violas': (48, 88), 'solo': (55, 100), 'bass': (24, 60), 'glock': (70, 110)}
STEP = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)


def midi(s):
    m = re.fullmatch(r'([A-G])([#b]?)(-?\d)', s)
    return STEP[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]] + 12 * (int(m[3]) + 1)


hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def fetch(paths, d='/tmp/vsco'):
    """All sounds in one go from the public store of the library (git, not hundreds of web calls)."""
    g = lambda *a, **k: subprocess.run(['git', '-C', d, *a], check=True, **k)
    if not os.path.isdir(d + '/.git'):
        subprocess.run(['git', 'clone', '-q', '--depth', '1', '--filter=blob:none', '--no-checkout', 'https://github.com/sgossner/VSCO-2-CE.git', d], check=True)
    g('checkout', 'HEAD', '--pathspec-from-file=-', input='\n'.join(paths).encode(), env={**os.environ, 'GIT_LITERAL_PATHSPECS': '1'})


def load(path):
    f = os.path.join('/tmp/vsco', path)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    e = np.abs(x).max(1)
    a = int(np.argmax(e > 0.06 * e.max()))
    return x[max(0, a - 96):] / (e.max() + 1e-9)


def pitch(x, guess):
    """Cents away from the note `guess`, and how sure (0..1), by the sum of overtones."""
    y = x[int(.06 * SR):int(1.2 * SR)].mean(1)
    n = 1 << 18
    S = np.abs(np.fft.rfft(y * np.hanning(len(y)), n))
    f = np.arange(len(S)) * SR / n
    c = np.arange(-90, 91, 3)
    base = hz(guess) * 2 ** (c / 1200)
    sc = sum(np.interp(base * k, f, S) / k ** 0.5 for k in range(1, 7))
    odd = sum(np.interp(base * k / 2, f, S) / k ** 0.5 for k in (1, 3, 5))
    return int(c[np.argmax(sc)]), float(sc.max()), float(odd.max())


class Player:
    def __init__(self, name, paths):
        self.s = []
        lo, hi = RANGE[name]
        with ThreadPoolExecutor(8) as ex:
            for p, x in zip(paths, ex.map(load, paths)):
                b = os.path.basename(p)
                n = midi(re.search(r'_([A-G]#?-?\d)', b)[1])
                loud = 2 if re.search(r'_(f|v3)[_.]', b) else 1 if re.search(r'_(mf|v2|medium)[_.]', b) else 0
                self.s.append([n, loud, x, p])
        # which octave do the names mean? the loudest answer of three wins, one vote a sample
        vote = {o: 0 for o in (-12, 0, 12)}
        for n, _, x, _ in self.s:
            r = {o: pitch(x, n + o) for o in vote}
            best = max(vote, key=lambda o: r[o][1] - 0.7 * r[o][2])
            vote[best] += 1
        off = max(vote, key=vote.get)
        rep = []
        for q in self.s:
            q[0] += off
            c, sure, _ = pitch(q[2], q[0])
            q.append(c if abs(c) < 85 else 0)
            rep.append(c)
        print(name, len(self.s), 'samples, votes', vote, 'cents', sorted(rep)[len(rep) // 2], 'worst', max(rep, key=abs))

    def note(self, m, dur, vel=0.6, attack=0.0, release=0.35):
        want = 2 if vel > .8 else 1 if vel > .45 else 0
        n, l, x, p, c = min(self.s, key=lambda q: (abs(q[0] - m) * 2 + abs(q[1] - want)))
        rate = 2 ** ((m - n - c / 100) / 12)
        L = min(int((dur + release * 3) * SR), int(len(x) / rate) - 2)
        pos = np.arange(L) * rate
        y = np.stack([map_coordinates(x[:, k], [pos], order=1, mode='nearest') for k in (0, 1)], 1)
        t = np.arange(L) / SR
        env = np.where(t < dur, 1, np.exp(-(t - dur) / release))
        if attack:
            env = env * np.clip(t / attack, 0, 1) ** 1.2
        env[-400:] *= np.linspace(1, 0, 400)
        return y * (env * vel)[:, None]


class Mix:
    def __init__(self, secs):
        self.n = int(secs * SR)
        self.dry, self.wet = np.zeros((self.n, 2)), np.zeros((self.n, 2))

    def add(self, t, y, gain=1.0, pan=0.0, room=0.3):
        a = int(t * SR)
        y = y[: self.n - a] * gain
        if y.ndim == 1:
            y = np.stack([y, y], 1)
        g = np.array([math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)]) * 1.414
        self.dry[a:a + len(y)] += y * g
        self.wet[a:a + len(y)] += y * g * room

    def out(self, decay=2.6, drive=1.0, deep=1.0, air=0.0, fade=1.6, walk=None):
        r = np.random.default_rng(3)
        n = int(decay * 1.4 * SR)
        t = np.arange(n) / SR
        ir = np.zeros((n, 2))
        for lo, hi, d in ((120, 700, 1.0), (700, 3000, 0.75), (3000, 9000, 0.38)):   # highs die first, as in a hall
            b = signal.butter(2, [lo, hi], 'band', fs=SR, output='sos')
            ir += signal.sosfilt(b, r.normal(size=(n, 2)), axis=0) * np.exp(-6.9 * t / (decay * d))[:, None]
        ir *= np.clip(t / 0.03, 0, 1)[:, None]
        ir = np.vstack([np.zeros((int(.022 * SR), 2)), ir])
        ir /= np.sqrt((ir ** 2).sum(0).mean())
        w = np.stack([signal.fftconvolve(self.wet[:, k], ir[:, k])[:self.n] for k in (0, 1)], 1)
        y = self.dry + w
        y = signal.sosfilt(signal.butter(2, 28, 'high', fs=SR, output='sos'), y, axis=0)
        lo = signal.sosfiltfilt(signal.butter(2, 130, 'low', fs=SR, output='sos'), y, axis=0)     # a phone cannot play the deep notes: they must not eat the loudness
        hi = signal.sosfiltfilt(signal.butter(1, 1800, 'high', fs=SR, output='sos'), y, axis=0)
        y = y - (1 - deep) * lo + air * hi
        y /= np.abs(y).max()
        y = np.tanh(y * drive) / np.tanh(drive)
        if walk:        # the music walks away: a line of (second, dB, highest tone), with no step in it
            t = np.arange(len(y)) / SR
            T, D, C = (np.array(v, float) for v in zip(*walk))
            out = np.zeros_like(y)
            for i, c in enumerate(C):
                w = np.interp(t, T, np.eye(len(T))[i])[:, None]
                out += w * (y if c >= 16000 else signal.sosfiltfilt(signal.butter(1, c, 'low', fs=SR, output='sos'), y, axis=0))
            y = out * (10 ** (np.interp(t, T, D) / 20))[:, None]
            fade = .3
        k = int(fade * SR)
        y[-k:] *= (np.cos(np.linspace(0, math.pi, k)) * .5 + .5)[:, None]
        return y


def lowpass(y, f):
    return signal.sosfilt(signal.butter(2, f, 'low', fs=SR, output='sos'), y, axis=0)


def boom(f0=46, d=0.9, bend=1.6):
    t = np.arange(int(d * 3 * SR)) / SR
    f = f0 * (1 + bend * np.exp(-t / 0.028))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (d * .42)) * np.clip(t / .003, 0, 1)


def tick(f=5200, d=0.012, seed=0):
    t = np.arange(int(.09 * SR)) / SR
    n = np.random.default_rng(seed).normal(size=len(t))
    b = signal.butter(2, [f * .75, f * 1.3], 'band', fs=SR, output='sos')
    return signal.sosfilt(b, n) * np.exp(-t / d)


N = lambda s: [midi(x) for x in s.split()]


def air(d, lo=500, hi=5200, seed=5):
    """A breath of air that comes up and is gone."""
    n = int(d * SR)
    y = np.random.default_rng(seed).normal(size=(n, 2))
    y = signal.sosfilt(signal.butter(2, [lo, hi], 'band', fs=SR, output='sos'), y, axis=0)
    t = np.linspace(0, 1, n)
    return y / np.abs(y).max() * (t ** 3.2 * np.clip((1 - t) / .02, 0, 1))[:, None]


def touch(P):
    """75 a minute, 33.6 seconds. Almost nothing; the page glides; one touch; silence; then it lives."""
    b, m = .8, Mix(35.5)
    felt = lambda q, d, v, top=2300, rel=.7: lowpass(P['piano'].note(q, d, v, release=rel), top)
    #        beat, beats, bass, the chord
    ch = [(0, 4, 'D2', 'A3 D4 E4 F4'), (4, 2, 'Bb1', 'A3 D4 F4 A4'), (6, 4, 'A1', 'A3 C4 F4 G4'), (10, 4, 'G1', 'Bb3 D4 F4 A4'), (14, 4, 'Bb1', 'A3 D4 F4 C5'), (18, 4, 'A1', 'G3 D4 E4 A4'),
          (22, 4, 'D2', 'A3 D4 E4 F4 A4'), (26, 4, 'Bb1', 'A3 D4 F4 C5'), (30, 2, 'G1', 'Bb3 D4 F4 A4')]
    pad = {0: .10, 4: .13, 6: .17, 10: .20, 14: .24, 18: .20, 22: .36, 26: .36, 30: .30}
    for at, n, root, top in ch:
        t0, d, r, T = at * b, n * b, midi(root), N(top)
        for j, q in enumerate(T[-3:]):
            m.add(max(0, t0 - .25), P['violas' if j < 1 else 'violins'].note(q, d + .3, .45, attack=.95 if at else 1.6, release=.9), pad[at] * .8, (-.35, .2, .45)[j], .8)
        if at >= 22:
            for q in T[-2:]: m.add(t0 - .1, P['violins'].note(q + 12, d + .2, .5, attack=.7, release=.8), pad[at] * .42, .4, .9)
        m.add(max(0, t0 - .12), P['cello'].note(r + 12, d + .25, .5, attack=.45 if at else 1.4, release=.8), pad[at] * 1.5, -.3, .5)
        if at not in (0, 18): m.add(t0, P['bass'].note(r if r > 28 else r, min(d, 2.4), .62, attack=.04, release=.7), .34 if at < 22 else .50, 0, .2)
    # the piano: a few notes, then a line that never hurries
    for t, q, v in ((0.0, 'D3', .50), (.02, 'A3', .40), (1.6, 'E4', .46), (2.4, 'F4', .44), (3.2, 'Bb2', .50), (3.22, 'F4', .42), (4.0, 'D4', .40)):
        m.add(t, felt(midi(q), 2.6, v), .60, 0, .75)
    for at, n, root, top in ch[2:]:
        T, t0 = N(top), at * b
        if at == 18:                # after the touch: one high note, and space
            for t, q, v in ((.0, 'A2', .5), (.03, 'E4', .5), (.06, 'A4', .52), (1.6, 'D5', .40), (2.0, 'E5', .42)): m.add(t0 + t, felt(midi(q), 2.4, v, 3200), .56, 0, .95)
            continue
        line = [T[0], T[1], T[2], T[3], T[1] + 12, T[3], T[2], T[1]] if n == 4 else [T[0], T[1], T[2], T[3]]
        for j, q in enumerate(line):
            loud = (.44 if at < 22 else .60) - (.10 if j % 2 else 0)
            m.add(t0 + j * b / 2 + .006 * (j % 3), felt(q, 1.5, loud, 2300 if at < 22 else 3600), .50 if at < 22 else .60, (j % 4 - 1.5) * .15, .65)
        m.add(t0, felt(midi(root) + 12, 2.6, .5, 1500), .42, 0, .4)
    # the harp glides with the page and the wall
    for at, n, root, top in ch[2:]:
        if at == 18: continue
        T = N(top); up = [T[0], T[1], T[2], T[3], T[1] + 12, T[2] + 12, T[3], T[2]]
        for j in range(n * 4):
            v = (.34 if at < 22 else .48) + (.08 if j % 4 == 0 else 0)
            m.add(at * b + j * b / 4 + .004 * (j % 2), P['harp'].note(up[j % 8], .9, v, release=.6), .20 if at < 10 else .27 if at < 22 else .34, .35 - .1 * (j % 8), .7)
    # a deep heart, soft; it stops at the touch
    for k in range(10, 18, 2):
        m.add(k * b, boom(45, .55, .9), .34, 0, .10); m.add((k + .75) * b, boom(45, .40, .7), .15, 0, .10)
    for k in range(22, 32):
        m.add(k * b, boom(45, .55, 1.2), .52, 0, .06)
        m.add((k + .5) * b, tick(2300, .026, k), .13, -.1, .5)
        for j, v in ((.25, .07), (.5, .12), (.75, .08)): m.add((k + j) * b, tick(8200, .012, k * 5 + int(j * 4)), v, .3, .15)
    # the fine tick of a watch at the start
    for k in range(12):
        m.add(k * b / 2 + .4, tick(6100 if k % 2 else 5200, .007, k), .085 * (1 - k / 14), -.35, .35)
    for t in (10.53, 13.32): m.add(t, tick(1700, .022, 61), .13, .1, .5); m.add(t, boom(70, .16, .4), .10, 0, .3)     # the soft click of the app
    # the touch, the breath, the landing
    m.add(18 * b, boom(55, .5, .5), .42, 0, .5); m.add(18 * b, tick(1500, .03, 77), .22, 0, .6)
    for j, q in enumerate(N('A4 D5 E5 A5 D6 E6')): m.add(15.95 + j * .055, P['glock'].note(q, 1.4, .38, release=.7), .075, .2 + .08 * j, 1.1)
    m.add(17.6 - 1.75, air(1.75), .26, 0, .35)
    for q in N('D4 A4 D5'): m.add(15.9, P['violins'].note(q, 1.7, .5, attack=1.6, release=.12), .30, .2, .7)
    m.add(17.6, boom(36.7, 2.4, .9), .95, 0, .22)
    for j, q in enumerate(N('D3 A3 D4 F4 A4 D5')): m.add(17.6 + j * .03, P['harp'].note(q, 2.6, .6, release=1.0), .36, .3 - .1 * j, .8)
    # the song, on the cellos
    for at, n, q, v in ((22.5, 1.5, 'A3', .55), (24, 1, 'D4', .55), (25, 1, 'E4', .58), (26, 2, 'F4', .62), (28, 1, 'E4', .55), (29, 1, 'C4', .52), (30, 2, 'D4', .56)):
        m.add(at * b - .07, P['cello'].note(midi(q), n * b + .12, v, attack=.15, release=.35), .62, -.2, .6)
    # home: one long chord, and it goes out by itself
    t0 = 32 * b
    m.add(t0, boom(36.7, 2.2, .6), .60, 0, .25)
    m.add(t0, P['bass'].note(midi('D2'), 4.2, .6, release=1.5), .46, 0, .3)
    for q, g, p in (('D3', .50, -.3), ('A3', .42, -.2)): m.add(t0 - .1, P['cello'].note(midi(q), 4.6, .5, attack=.3, release=1.6), g, p, .7)
    for q, p in (('A4', .3), ('D5', .4), ('E5', .5)): m.add(t0 - .1, P['violins'].note(midi(q), 3.8, .45, attack=.6, release=1.5), .16, p, .9)
    for j, q in enumerate(N('D2 A2 D3 A3 E4 F4 A4')): m.add(t0 + j * .055, felt(q, 4.5, .52, 3000, 1.4), .52, (j - 3) * .12, .85)
    for q, g, p in (('D3', .30, -.3), ('A3', .26, -.1), ('D4', .16, .2)): m.add(t0 + 3.6, P['cello'].note(midi(q), 3.4, .45, attack=1.3, release=1.2), g, p, .9)     # the chord breathes in once more
    for i, q in enumerate(('C6', 'A5', 'F5', 'E5', 'D5', 'C5')): m.add(22.4 + i * 1.6 / 3, P['glock'].note(midi(q), 1.0, .4, release=.5), .06, .3, 1.0)      # one small bell for each quick face
    for t, q in ((2.15, 'E5'), (3.2, 'D5'), (4.4, 'A4')): m.add(t0 + t, felt(midi(q), 3.0, .34, 2600, 1.2), .46, .1, 1.1)
    y = m.out(3.6, .8, .75, .55, walk=[(0, -2, 16000), (4.8, -1.5, 16000), (14.4, -1, 16000), (17.5, -1, 16000), (17.6, 0, 16000), (25.6, 0, 16000), (28.8, -2, 11000), (30.8, -7, 5500), (32.2, -16, 2600), (33.1, -31, 1200), (33.57, -60, 800)])
    return y[:int(33.6 * SR)]


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    allp = [p for p in open(os.path.join(H, 'samples.txt')).read().split('\n') if p]
    fetch(allp)
    P = {k: Player(k, [p for p in allp if p.startswith(d)]) for k, d in INST.items() if k != 'solo'}
    y = touch(P)
    y = y / np.abs(y).max() * .89
    raw = os.path.join(OUT, 'touch.raw'); y.astype('<f4').tofile(raw)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw, '-c:a', 'pcm_s24le', os.path.join(OUT, 'touch-music.wav')], check=True)
    os.remove(raw)
    print(subprocess.run(['ffmpeg', '-hide_banner', '-i', os.path.join(OUT, 'touch-music.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr[-420:])
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 1, figsize=(18, 9))
    t = np.arange(0, len(y), 200) / SR
    ax[0].plot(t, y[::200, 0], lw=.4); ax[0].set_xlim(0, 33.6); ax[0].set_xticks(np.arange(0, 33.6, 1.6)); ax[0].grid(alpha=.3)
    ax[1].specgram(y.mean(1), NFFT=8192, noverlap=6144, Fs=SR, vmin=-130); ax[1].set_ylim(20, 8000); ax[1].set_yscale('log')
    plt.tight_layout(); plt.savefig(os.path.join(OUT, 'sound.png'), dpi=60)
