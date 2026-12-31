"""ads.music_story: the music machine of the Dialed films.
   python ads/music_story.py midnight out/          -> out/midnight/music.wav, sound.png, report.txt
   python ads/music_story.py midnight out/ stems    -> also every layer alone
The notes are in ads/scores/<name>.py. How to write one: ads/scores/HOW.md. The recordings are free (CC0), the rest is made by code."""
import contextlib, importlib.util, io, math, os, re, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from sound import *
from sounds import INST, ONE, Shelf, fetch, hz, midi, moving, name

TAU = 2 * math.pi


# ---------------------------------------------------------------- sounds made by code. Each gives a stereo wave; 0 dB = its strongest 0.4 s
def _t(d): return np.arange(int(d * SR)) / SR
def _even(y):
    y = y if y.ndim > 1 else np.stack([y, y], 1)
    return y / (moving(y, .4).max() + 1e-12)
def _noise(d, seed, wide=.6):
    r = np.random.default_rng(seed); a, b, c = r.normal(size=(3, int(d * SR))); return np.stack([a * (1 - wide) + b * wide, a * (1 - wide) + c * wide], 1)
def _hits(d, rate, seed):
    r = np.random.default_rng(seed); y = np.zeros((int(d * SR), 2)); k = r.poisson(rate * d)
    for i, g, p in zip(r.integers(0, len(y), k), r.exponential(1, k) ** 1.6, r.uniform(-.7, .7, k)): y[i] += g * r.choice([-1, 1]) * np.array([1 - p, 1 + p])
    return y


def sub(m, d, seed=0, body=.10):
    """The deep tone under everything. `body` = a little of the next overtones, so a phone gives a hint of it."""
    t = _t(d); f = hz(m); return _even(np.sin(TAU * f * t) + body * np.sin(TAU * 2 * f * t + .4) + body * .5 * np.sin(TAU * 3 * f * t + 1.1))


def pad(m, d, seed=0, bright=620):
    """Warm, wide and slow: many slightly different tones, dark on top."""
    r = np.random.default_rng(seed + m); t = _t(d); f0 = hz(m); y = np.zeros((len(t), 2))
    for ch in (0, 1):
        for c in (-6, -2, 3, 7):
            f = f0 * 2 ** ((c + r.uniform(-1, 1)) / 1200)
            for n in range(1, 1 + int(min(14, 3600 / f))):
                y[:, ch] += n ** -1.1 / (1 + (n * f / bright) ** 2) * (1 + .3 * np.sin(TAU * r.uniform(.07, .23) * t + r.uniform(0, 6))) * np.sin(TAU * n * f * t + r.uniform(0, 6))
    return _even(y)


def glass(m, d, seed=0):
    """A thin glass that is touched: few pure tones that beat slowly."""
    r = np.random.default_rng(seed + m); t = _t(d); f = hz(m); y = np.zeros((len(t), 2))
    for k, g, q in ((1, 1, 3.2), (2.32, .16, 1.3), (4.25, .06, .6), (6.63, .02, .3)):
        if k * f < 15000:
            for ch in (0, 1): y[:, ch] += g * np.exp(-t / q) * (np.sin(TAU * k * f * t + r.uniform(0, 6)) + .5 * np.sin(TAU * (k * f + r.uniform(.4, .9)) * t + r.uniform(0, 6)))
    return _even(y * np.clip(t / .006, 0, 1)[:, None])


def boom(m, d, seed=0, bend=.8):
    """The deep hit. It falls onto its own note, so it is in tune with the bass."""
    t = _t(d); f = hz(m) * (1 + bend * np.exp(-t / .03)); return _even(np.sin(TAU * np.cumsum(f) / SR) * np.exp(-t / (d * .24)) * np.clip(t / .004, 0, 1))


def heart(m, d, seed=0):
    """Lub ... dub. One beat; seen from the inside, without a click."""
    y = np.zeros(int(max(d, .9) * SR))
    for at, g, f, q in ((0, 1, 1, .085), (.27, .62, 1.18, .06)):
        t = _t(.5); w = np.sin(TAU * np.cumsum(hz(m) * f * (1 + .55 * np.exp(-t / .035))) / SR) * np.exp(-t / q) * np.clip(t / .012, 0, 1); a = int(at * SR); y[a:a + len(w)] += g * w
    return _even(low(y, 160))


def breath(m, d, seed=0):
    """Air that comes and goes, like someone who sleeps near you."""
    n = band(_noise(d, seed, .5), 180, 900, 1); u = np.linspace(0, 1, len(n)); return _even(n * (np.sin(math.pi * u ** 1.25) ** 2)[:, None])


def rise(m, d, seed=0):
    """A breath of air that comes up and is gone at its end."""
    n = band(_noise(d, seed, .7), 350, 4200, 1); u = np.linspace(0, 1, len(n)); return _even(n * (u ** 3.4 * np.clip((1 - u) / .03, 0, 1))[:, None])


def room(m, d, seed=0):
    """The quiet noise of a warm room."""
    return _even(band(_noise(d, seed, .8), 90, 700, 1))


def vinyl(m, d, seed=0):
    """An old record: dust, a little rumble, 33 turns a minute."""
    t = _t(d); s = band(_hits(d, 22, seed), 900, 6500, 1) * 6 + band(_hits(d, 1.3, seed + 1), 300, 3500, 1) * 30
    return _even(s + .035 * band(_noise(d, seed, .8), 60, 5000, 1) * (1 + .35 * np.sin(TAU * t / 1.8))[:, None])


def fire(m, d, seed=0):
    """A small fire: soft roar and dry cracks."""
    t = _t(d); r = np.random.default_rng(seed); w = np.interp(t, np.arange(0, d + 1, .35), r.uniform(.3, 1, len(np.arange(0, d + 1, .35))))[:, None]
    return _even(band(_hits(d, 9, seed), 700, 7000, 1) * 14 * w + .10 * band(_noise(d, seed, .7), 50, 420, 1) * w)


def engine(m, d, seed=0):
    """A big motor, slow, far away: the note m and its overtones, a little uneven."""
    t = _t(d); r = np.random.default_rng(seed); f = hz(m) * (1 + .006 * np.interp(t, np.arange(0, d + 1, .5), r.normal(size=len(np.arange(0, d + 1, .5))))); p = TAU * np.cumsum(f) / SR
    y = sum(g * np.sin(k * p + k) for k, g in ((.5, .5), (1, 1), (1.5, .45), (2, .6), (3, .3), (4, .14))); return _even(low(y * (1 + .25 * np.sin(p / 2)), 260))


def brush(m, d, seed=0):
    """A brush on a drum: a soft stroke in a circle."""
    n = band(_noise(d, seed, .5), 1700, 8500, 1); u = np.linspace(0, 1, len(n)); return _even(n * (np.sin(math.pi * u ** .7) ** 1.5)[:, None])


def tap(m, d, seed=0):
    """The brush falls: short and dry."""
    t = _t(.25); return _even(band(_noise(.25, seed, .3), 700, 7000, 1) * (np.exp(-t / .035) * np.clip(t / .003, 0, 1))[:, None])


def tick(m, d, seed=0):
    """The fine tick of a watch."""
    t = _t(.12); return _even(band(_noise(.12, seed % 2 + 7, .3), 3600 + 900 * (seed % 2), 7600, 2) * (np.exp(-t / .006) + .3 * np.exp(-np.abs(t - .021) / .004))[:, None])


def snap(m, d, seed=0):
    """Fingers snap: the finger slides, then it falls into the hand. Three hands, not at the very same moment."""
    r, n = np.random.default_rng(seed + 40), int(.22 * SR); t = np.arange(n) / SR; out = np.zeros((n, 2))
    for k, (late, pan, g) in enumerate(((0, .5, 1), (.007, .25, .5), (.012, .75, .45))):
        y = np.zeros(n); u = np.clip(t - .012 - late, 0, None); on = t >= .012 + late
        for f, a, q in ((1480, .8, .016), (2150, 1, .012), (2950, .7, .008), (4300, .35, .005)): y += on * a * np.sin(2 * math.pi * f * (1 + r.uniform(-.05, .05)) * u) * np.exp(-u / q)
        y += on * 1.3 * r.normal(size=n) * np.exp(-u / .0035) + .10 * r.normal(size=n) * np.exp(-((t - .006 - late) / .004) ** 2)
        out += g * y[:, None] * np.array([math.cos(pan * math.pi / 2), math.sin(pan * math.pi / 2)])
    return _even(band(out, 900, 9000, 1))


CODE = {f.__name__: f for f in (sub, pad, glass, boom, heart, breath, rise, room, vinyl, fire, engine, brush, tap, tick, snap)}
NO_NOTE = {'breath', 'rise', 'room', 'vinyl', 'fire', 'brush', 'tap', 'tick', 'snap'}
#         seconds, first echo after (ms), brightness (0..1), width (0..1)
HALLS = {'hall': (3.4, 24, .7, .6), 'room': (.75, 7, .5, .6), 'cave': (5.2, 38, .28, .85), 'studio': (.35, 4, .8, .4)}


def hall(sec, pre, bright, wide):
    r = np.random.default_rng(11); n = int(sec * 1.35 * SR); t = np.arange(n) / SR; own = r.normal(size=(n, 2)); both = r.normal(size=n); src = own * wide + both[:, None] * (1 - wide); ir = np.zeros((n, 2))
    for lo, hi, d, g in ((70, 260, .95, .8), (260, 900, 1., 1.), (900, 2600, .78, .85), (2600, 6000, .5, .3 + .7 * bright), (6000, 12000, .28, bright)):     # the high tones die first
        ir += g * band(src, lo, hi, 2) * np.exp(-6.9 * t / (sec * d))[:, None]
    ir *= np.clip(t / (.012 + sec * .006), 0, 1)[:, None] ** .7; k = np.sqrt((ir ** 2).sum(0).mean()); early = np.zeros((int(.09 * SR), 2))
    for i in range(10): early[int((.004 + .075 * (i / 10) ** 1.3 + r.uniform(0, .003)) * SR), i % 2] += .13 * k * .82 ** i * r.choice([-1, 1])
    ir[:len(early)] += low(early, 5000, 1); ir = np.vstack([np.zeros((int(pre / 1000 * SR), 2)), ir]); return ir / np.sqrt((ir ** 2).sum(0).mean())


# ---------------------------------------------------------------- the score
class Story:
    """Every note is a line: what, when, which notes, how long, how loud. dB = the loudness of that note alone, before the end is set."""
    def __init__(self, secs, bpm=60, loud=-16.0, human=.006):
        self.secs, self.beat, self.loud, self.human = secs, 60 / bpm, loud, human
        self.ev, self.curve, self.tail, self.marks, self.layers, self.halls, self.body, self.tilt = [], [(0, 0)], None, [], {}, dict(HALLS), .5, (0, 0)
        self.r = np.random.default_rng(5)

    def play(self, inst, at, notes, secs, db, vel=.25, attack=None, release=.5, pan=0., spread=0., wide=None, send=-9., hall='hall', tone=None, cut=None, swell=None, slide=0., layer=None, exact=False, back=False, even=None, **own):
        """inst: a name of sounds.INST, sounds.ONE or a sound made by code. notes: 'Ab2 Eb3' (or None). spread = seconds from note to note.
        attack, release in seconds. pan -1..1; wide = the notes of a chord stand from -wide to +wide. send = how much goes into the hall, in dB.
        tone = darker above this tone; cut = nothing under this tone. swell = [(part 0..1, dB), ...]. slide = comes from this many half steps away.
        exact = no human looseness. back = played backwards, it ends at `at`. even = 0..1, holds the level of a long bowed note steady."""
        if attack is None: attack = .25 if inst in ('sub', 'pad', 'room', 'vinyl', 'fire', 'engine') or inst in INST and INST[inst][5] == 'long' else .002
        q = [None] if notes is None else [midi(x) if isinstance(x, str) else x for x in (notes.split() if isinstance(notes, str) else notes)]
        for i, m in enumerate(q):
            p = pan if wide is None or len(q) < 2 else -wide + 2 * wide * i / (len(q) - 1); loose = 0 if exact else self.r.uniform(-1, 1)
            self.ev.append(dict(inst=inst, at=at + i * spread + loose * self.human, m=m, secs=secs, db=db + (0 if exact else loose * .5), vel=vel, attack=attack, release=release, pan=p, send=send, hall=hall, tone=tone, cut=cut,
                                swell=swell, slide=slide, layer=layer or inst, back=back, even=even, seed=len(self.ev), own=own))

    def line(self, inst, at, notes, db, join=.16, **k):
        """A melody. notes = 'C4:1.5 Bb3:1 -:0.5' (seconds). The notes hold hands: each one reaches `join` seconds into the next."""
        k = {'attack': .16, 'release': .22, 'slide': 0, **k}; t = at; last = None; w = [q.split(':') for q in notes.split()]
        for i, (n, d) in enumerate(w):
            d = float(d)
            if n != '-':
                end = i == len(w) - 1 or w[i + 1][0] == '-'; j = midi(n); step = 0 if last is None else max(-1.2, min(1.2, (last - j) * .3)); a = {**k, 'slide': step}
                if end and 'last' in k: a['release'] = k['last']
                a.pop('last', None); self.play(inst, t - (.05 if i else 0), n, d + (0 if end else join), db, exact=True, **a); last = j
            else: last = None
            t += d

    def strength(self, *points): self.curve = list(points)          # (second, dB): the big arc of the music
    def end(self, start, silent, dark=900, curve=3.2): self.tail = (start, silent, dark, curve)     # from `start` it goes away, slowly, and darker; at `silent` there is nothing
    def mark(self, *t): self.marks += t

    # ---- making it
    def _note(self, S, e):
        d, rel = e['secs'], e['release']; L = int((d + rel * 5) * SR); i = e['inst']
        if i in CODE: x = CODE[i](e['m'], L / SR, seed=e['seed'], **e['own'])
        else:
            n, p = S.pick(i, e['m'], e['vel']); x, c = S.get(i, n, p); long = i in INST and INST[i][5] == 'long'
            rate = 1. if n is None else 2 ** ((e['m'] - n - c / 100) / 12); rate *= 2 ** (e['own'].get('shift', 0) / 12)
            if e['back']: x = x[:int((d + rel) * SR * rate)][::-1]
            if long and not e['back']:
                r = to_db(moving(x, .1)); on = np.where(r > r.max() - 9)[0]; a = max(0, on[0] * .01 - max(.05, e['attack'] * .7)); z = on[-1] * .01 - .15; x = x[int(a * SR):int(z * SR)]
                need = int((L + 100) * rate) + SR
                if len(x) < need:                           # the bow turns: the middle of the note comes again, softly joined
                    f = int(min(.7, len(x) / SR * .2) * SR); s = int(len(x) * .3); u = np.linspace(0, math.pi / 2, f)[:, None]; mid = x[s:]; out = [x[:-f]]; have = len(x) - f
                    while have < need: out += [x[-f:] * np.cos(u) + mid[:f] * np.sin(u), mid[f:-f]]; have += len(mid) - f
                    x = np.concatenate(out)
            t = np.arange(L) / SR; bend = 2 ** (e['slide'] / 12 * np.exp(-(t / .055) ** 1.3)) if e['slide'] else 1.
            pos = np.cumsum(np.full(L, rate) * bend) - rate; pos = pos[pos < len(x) - 3]; k = pos.astype(int); f = (pos - k)[:, None]; k = np.maximum(k, 1)
            a, b, c1, d1 = (x[k + j].astype(np.float64) for j in (-1, 0, 1, 2)); x = b + .5 * f * (c1 - a + f * (2 * a - 5 * b + 4 * c1 - d1 + f * (3 * (b - c1) + d1 - a)))
            steady = e['even'] if e['even'] is not None else (.65 if long else 0)
            if steady and len(x) > SR:
                m = np.sqrt(np.maximum(low((x ** 2).mean(1), 1.1, 1), 1e-8)); x = x * (np.clip(1 / m, .4, 2.5) ** steady)[:, None]
        n = len(x); t = np.arange(n) / SR
        if e['back']: g = np.clip(t / (n / SR), 0, 1) ** e['own'].get('grow', 1.6) * np.clip((n / SR - t) / .012, 0, 1)
        else:
            g = np.sin(np.clip(t / max(e['attack'], .002), 0, 1) * math.pi / 2) ** 2 * np.where(t < d, 1, np.exp(-(t - d).clip(0) / rel))
            k = min(n, int(.03 * SR)); g[-k:] *= np.linspace(1, 0, k)
        if e['swell']: P, D = zip(*e['swell']); g = g * db(np.interp(t / d, P, D))
        x = x * g[:, None]
        if e['tone']: x = low(x, e['tone'], 1)
        if e['cut']: x = high(x, e['cut'], 2)
        return x * db(e['db'])

    def render(self, S=None):
        S = S or Shelf(); fetch({S.pick(e['inst'], e['m'], e['vel'])[1] for e in self.ev if e['inst'] not in CODE}); N = int(round(self.secs * SR)); dry, wet = {}, {}
        last = None
        for e in sorted(self.ev, key=lambda e: '' if e['inst'] in CODE else '/'.join(S.pick(e['inst'], e['m'], e['vel'])[1])):      # one recording after the other, so little memory is needed
            q = None if e['inst'] in CODE else S.pick(e['inst'], e['m'], e['vel'])[1]
            if q != last: S.have.clear(); last = q
            x = self._note(S, e); a = int(round(e['at'] * SR)) - (len(x) if e['back'] else 0)
            if a < 0: x = x[-a:]; k = min(len(x), 480); x[:k] *= np.linspace(0, 1, k)[:, None]; a = 0
            x = x[:N - a]
            if not len(x): continue
            p = (e['pan'] + 1) * math.pi / 4; x = x * np.array([math.cos(p), math.sin(p)]) * 2 ** .5
            for box, key, g in ((dry, e['layer'], 1.), (wet, (e['layer'], e['hall']), float(db(e['send'])))):
                if key not in box: box[key] = np.zeros((N, 2), np.float32)
                box[key][a:a + len(x)] += (x * g).astype(np.float32)
        irs = {h: hall(*self.halls[h]) for h in {k[1] for k in wet}}
        for l, h in list(wet):
            w = wet.pop((l, h)); dry[l] += np.stack([conv(w[:, c], irs[h][:, c])[:N] for c in (0, 1)], 1).astype(np.float32)
        t = np.arange(N) / SR; T, D = zip(*self.curve); g = np.interp(t, T, D); g = low(np.concatenate([np.full(SR, g[0]), g, np.full(SR, g[-1])]), 7, 1)[SR:-SR]; arc = db(g)[:, None]
        y = np.zeros((N, 2)); self.layers = dry
        for l in dry: dry[l] = (dry[l] * arc).astype(np.float32); y += dry[l]
        y = high(y, 32); side = (y[:, 0] - y[:, 1]) / 2; side = high(side, 120, 1); m = y.mean(1)                       # the deep tones stand in the middle
        ref = np.sqrt((m ** 2).mean()) * 4; b = band(m, 38, 150); m = m + self.body * high(np.tanh(b / ref * 1.6) * ref / 1.6 - b, 90, 1) * -1.5          # their overtones, so a phone can tell them
        y = np.stack([m + side, m - side], 1); lo, hi = self.tilt; y = shape(y, lambda f: db(lo / (1 + (f / 160) ** 2) + hi / (1 + (3500 / f) ** 2)))
        if self.tail:
            s, q, dark, c = self.tail; u = np.clip((t - s) / (q - s), 0, 1); fall = -(7 * u + 42 * u ** c); y2 = low(y, dark, 1); w = np.clip(u * 1.25, 0, 1)[:, None] ** 1.3
            y = (y * (1 - w) + y2 * w) * (db(fall) * np.cos(np.clip((u - .8) / .2, 0, 1) * math.pi / 2) ** 2)[:, None]
        y *= db(self.loud - lufs(y)); self.squeeze = 0.
        g = limit(y, db(-1.9), .2); self.squeeze, self.where = float(-to_db(g.min())), g.argmin() / SR; return y * g[:, None]

    # ---- telling what is in it
    def notes(self):
        """The chords, and low notes that fight."""
        out = []; deep = [e for e in self.ev if e['m'] is not None and e['inst'] not in NO_NOTE and not e['back']]; T = sorted({round(e['at'] * 4) / 4 for e in deep})
        for a in T:
            on = sorted({e['m'] for e in deep if e['at'] <= a + .2 < e['at'] + e['secs'] - .05}); bad = [f'{name(x)}-{name(y)}' for i, x in enumerate(on) for y in on[i + 1:] if (y < 47 and 0 < y - x < 7) or y - x in (1, 13)]
            out.append(f'{a:6.2f}  ' + ' '.join(name(x) for x in on) + ('    LOOK: ' + ', '.join(bad) if bad else ''))
        return '\n'.join(out)

    def table(self, cuts):
        """How loud each layer is in each part (LUFS of the layer alone)."""
        b = {l: blocks(x.astype(np.float64)) for l, x in self.layers.items()}; rows = ['layer      ' + ' '.join(f'{a:>5.1f}+' for a in cuts[:-1])]
        for l, v in b.items(): rows.append(f'{l:10s} ' + ' '.join(f'{max(-99, 10 * np.log10((10 ** (v[int(a * 10):max(int(a * 10) + 1, int(c * 10) - 3)] / 10)).mean() + 1e-12)):6.0f}' for a, c in zip(cuts, cuts[1:])))
        return '\n'.join(rows)


def make(film, out, stems=False):
    f = os.path.join(H, 'scores', film + '.py'); spec = importlib.util.spec_from_file_location(film, f); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    M = mod.score(Story); y = M.render(); d = os.path.join(out, film); os.makedirs(d, exist_ok=True); save(os.path.join(d, 'music.wav'), y); picture(y, os.path.join(d, 'sound.png'), M.marks)
    from listen import report
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        print(M.notes()); print(M.table(getattr(mod, 'CUTS', [0, M.secs]))); print(f'the last limiter takes at most {M.squeeze:.1f} dB, at {M.where:.2f} s'); report(load(os.path.join(d, 'music.wav')), film)
    open(os.path.join(d, 'report.txt'), 'w', encoding='utf-8', newline='\n').write(o.getvalue()); print(o.getvalue())
    if stems:
        k = db(-6) / max(np.abs(x).max() for x in M.layers.values())
        for l, x in M.layers.items(): save(os.path.join(d, f'layer-{l}.wav'), x.astype(np.float64) * k)
    return M, y


if __name__ == '__main__':
    make(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'out', 'stems' in sys.argv[3:])
