"""ads.voice_mix: puts a voice on the music of a film.   python ads/voice_mix.py plan.json music.wav out.wav
plan.json = {"loud": -15.5, "say": [["Turn off the light", "take.mp3", 0.08, 1.27, 0.8, 0], ...]}
            words, file (from the place of plan.json), from, to (seconds in the take), place in the film, own level in dB (0 = the machine decides)
THE RULES (the owner, 28 Dec 2026): the music NEVER goes down for the voice. No echo on the voice. The end is long and soft.
So: one small fixed dent in the middle of the music, the same from the first to the last second; the VOICE is stronger where the music is strong.
The voice is measured first (man or woman, dark or bright), and only what is missing or too much is corrected."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sound import *

DENT = 2.5                      # dB, 300-3200 Hz, only in the middle of the picture of the sound, all the time
STAND = (7.5, 4.7)              # how far the words stand over the middle of the music: where the music is quiet, where it is strong
CHEST, CLEAR, AIR = (3.5, 5.5), -7.0, -17.0       # the tone of a near, warm, clear voice: energy of 80-250, 2000-5500, 9000-14000 Hz against 250-2000 Hz


def tone(x):
    P = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); e = lambda a, b: P[(f >= a) & (f < b)].sum() + 1e-12
    return [10 * np.log10(e(a, b) / e(250, 2000)) for a, b in ((80, 250), (2000, 5500), (9000, 14000))]


def pitch(x):
    w, out = int(.05 * SR), []
    for i in range(0, len(x) - w, w):
        a = x[i:i + w] * np.hanning(w)
        if (a * a).sum() < 1e-3: continue
        c = np.fft.irfft(np.abs(np.fft.rfft(a, 4 * w)) ** 2)[:w]; c /= c[0]; k = 170 + np.argmax(c[170:1000])
        if c[k] > .5: out.append(SR / k)
    return float(np.median(out)) if out else 150.


def env(x, hz): return np.sqrt(np.maximum(low(x ** 2, hz, 1), 1e-12))
level = lambda x: float(to_db(np.sqrt(np.mean(np.sort(x ** 2)[len(x) // 3:]))))     # the level of the spoken part, without the holes


def clean(x, name):
    """One take: near, warm, clear, dry."""
    f0 = pitch(x); x = high(x, max(45, f0 * .55)); c, p, a = tone(x)
    g = (min(4, CHEST[0] - c) if c < CHEST[0] else max(-4, CHEST[1] - c) if c > CHEST[1] else 0, float(np.clip(CLEAR - p, -2, 6)), float(np.clip(AIR - a, 0, 4)))
    bell = lambda f, m, w: np.exp(-(np.log2(f / m) / w) ** 2)
    y = shape(x, lambda f: db(g[0] * bell(f, f0 * 1.15, .6) + g[1] * bell(f, 3300, .85) - 1.2 * bell(f, 380, .5) + g[2] / (1 + (8000 / f) ** 4)))
    y = y * db(-20 - level(y)); e = to_db(env(y, 14)); y = y * db(np.where(e > -20, (-20 - e) * .4, 0)); y = y * db(-20 - level(y))         # a gentle hand on the loud parts
    # the sharp "s": what is over 4.6 kHz may not come nearer than 9 dB to the vowels
    hf = high(y, 4600, 3); h = env(hf, 45); top = db(-20 - 9); k = np.minimum(1, (top / h) ** .85); z = y - hf + hf * k[:len(hf)]
    print(f'{name}: pitch {f0:.0f} Hz | chest {c:.1f} clear {p:.1f} air {a:.1f} dB -> {g[0]:+.1f} {g[1]:+.1f} {g[2]:+.1f} | the sharpest "s" {float(to_db(h.max())) + 20:.1f} dB from the vowels, now {float(to_db(env(hf * k, 45).max())) + 20:.1f}')
    return z


def mix(plan, music, out):
    base = os.path.dirname(os.path.abspath(plan)); P = json.load(open(plan, encoding='utf-8')); say = P['say']; alone = load(music); n = len(alone); takes, f0s = {}, {}
    for s in say: takes.setdefault(s[1], None)
    for k in takes: takes[k] = load(os.path.join(base, k), 1)[:, 0]; f0s[k] = pitch(takes[k]); takes[k] = clean(takes[k], os.path.basename(k))
    m = alone.mean(1); side = (alone[:, 0] - alone[:, 1]) / 2; m = m - band(m, 300, 3200) * (1 - db(-DENT)); mus = np.stack([m + side, m - side], 1)
    mid = band(m, 200, 4000); loudest = max(rms(mid, t, t + 1.5) for t in np.arange(0, n / SR - 1.5, .5)); voice = np.zeros(n); rows = []
    for words, f_, a, b, at, own in say:
        x = takes[f_][max(0, int((a - .03) * SR)):int((b + .07) * SR)].copy(); k = int(.015 * SR); x[:k] *= np.sin(np.linspace(0, 1, k) * np.pi / 2) ** 2; k = int(.08 * SR); x[-k:] *= np.cos(np.linspace(0, 1, k) * np.pi / 2) ** 2
        q = int((at - .03) * SR); q = max(0, q); d = len(x); under = rms(mid, at, at + b - a); near = np.clip((loudest - under) / 9, 0, 1); stand = STAND[1] + (STAND[0] - STAND[1]) * near
        c = tone(np.pad(x, 4000))[0]; bell = lambda f: np.exp(-(np.log2(f / f0s[f_] / 1.15) / .7) ** 2); x = shape(x, lambda f: db((max(-6, 6.5 - c) if c > 6.5 else 0) * bell(f)))        # a word that is only chest gets less of it
        x = x + (1 - near) * (.35 * band(x, 900, 3600) - .3 * band(x, 50, 170))        # where the music is strong: more of the tones where words live, less chest
        want = max(under + stand, min(loudest - 7.5 + STAND[1], under + 11.5));             # never thinner than a voice right beside you
        for _ in range(3): x *= db(want - level(band(x, 200, 4000)) + own); x *= limit(x, db(level(x) + 8.5), .05)
        x = x[:n - q]; voice[q:q + len(x)] += x; rows.append((words, at, at + b - a))
    y = mus + voice[:, None]; goal = P.get('loud', -15.5); G = goal - lufs(y); g = limit(y * db(G), db(-1.75), .12)
    if -to_db(g.min()) > 2.2: goal -= min(.5, float(-to_db(g.min())) - 1.8); G = goal - lufs(y); g = limit(y * db(G), db(-1.75), .12)
    z = y * (db(G) * g)[:, None]; save(out, z); z = load(out)
    vm = band(voice, 200, 4000); print(f'{"words":24s} {"place":>12s}  voice  music   stand  the last limiter')
    for w, a, b in rows: print(f'{w[:24]:24s} {a:5.2f}-{b:5.2f}  {level(voice[int(a * SR):int(b * SR)]) + G:6.1f} {rms(mus, a, b) + G:6.1f}  {level(vm[int(a * SR):int(b * SR)]) - rms(mid, a, b):5.1f}  {-to_db(g[int(a * SR):int(b * SR)].min()):4.1f} dB at most, {-to_db(g[int(a * SR):int(b * SR)].mean()):.2f} on average')
    # the proof: the music inside the mix against the music alone (one fixed step for the whole film is allowed, changes are not)
    T = [t for t in np.arange(0, n / SR - .4, .2) if rms(alone, t, t + .4) > -60]; D = np.array([rms(mus * (db(G) * g)[:, None], t, t + .4) - rms(alone, t, t + .4) for t in T]); D -= np.median(D)
    on = np.array([any(a - .2 < t < b for _, a, b in rows) for t in T]); print(f'THE MUSIC UNDER THE VOICE: {D[on].mean() - D[~on].mean():+.2f} dB against the music without voice; each 0.4 s it moves between {D.min():+.2f} and {D.max():+.2f} dB ' + ('(good, within 1 dB)' if np.abs(D).max() <= 1 else 'LOOK: more than 1 dB'))
    for w, a, b in rows: print(f'   the music by itself just before and under "{w}": {rms(alone, max(0, a - .8), a):.1f} -> {rms(alone, a, b):.1f} dB' + ('   LOOK: the music itself falls here' if rms(alone, a, b) < rms(alone, max(0, a - .8), a) - 2.5 else ''))
    print(f'{out}: {len(z) / SR:.3f} s, {lufs(z):.1f} LUFS, true peak {peak(z):.1f} dB, the last limiter at most {-to_db(g.min()):.1f} dB (at {g.argmin() / SR:.2f} s)'); s = len(z) / SR
    print('the last 2 s:', ' '.join(f'{rms(z, t, t + .25):.0f}' for t in np.arange(s - 2, s - .01, .25)))


if __name__ == '__main__': mix(*sys.argv[1:4])
