"""ads.listen: measure a sound, because nobody here can hear.   python ads/listen.py sound.wav [picture.png] [seconds,to,mark]"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sound import *


def report(y, name='', known=()):
    n = len(y) / SR; print(f'{name}: {n:.3f} s, {lufs(y):.1f} LUFS, true peak {peak(y):.1f} dB')
    b = blocks(np.pad(y, ((int(.2 * SR), int(.2 * SR)), (0, 0))), .4, .5)
    print('loudness each 0.5 s (LUFS, 0.4 s window):'); print(' '.join(f'{i * .5:.1f}:{v:.0f}' for i, v in enumerate(b)))
    ph = band(y.mean(1), 230, 14000, 3); print('the same on a phone (one small speaker, nothing under 230 Hz; the RMS):'); print(' '.join(f'{t:.1f}:{rms(ph, t, t + .5):.0f}' for t in np.arange(0, n - .4, .5)))
    print('octaves      ' + ' '.join(f'{c:>6d}' for c in spectrum(y, 0, n)))
    step = max(3, round(n / 6)); parts = [(0, n)] + [(a, min(n, a + step)) for a in range(0, int(n), step) if n - a > 1]
    for a, c in parts: print(f'{a:5.1f}-{c:5.1f}  ' + ' '.join(f'{v:6.1f}' for v in spectrum(y, a, c).values()) + '   width deep/mid/high ' + ' '.join(f'{v:.0f}' for v in width(y, a, c)))
    print('sharp points (time, level):', clicks(y) or 'none')
    print('the last 3 s, RMS each 0.25 s:', ' '.join(f'{rms(y, t, t + .25):.0f}' for t in np.arange(n - 3, n - .01, .25)), '| last sample', float(np.abs(y[-1]).max()))
    print('middle of the wave (DC):', f'{abs(float(y.mean())):.6f}')


if __name__ == '__main__':
    y = load(sys.argv[1]); report(y, sys.argv[1])
    if len(sys.argv) > 2: picture(y, sys.argv[2], [float(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else ())
