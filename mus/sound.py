"""ads.sound: the shared tools for all sound of the ads. Only numpy, PIL and ffmpeg (no scipy), so it runs on any computer.
Loudness, true peak, filters without delay, a limiter, load, save, and a picture of a sound."""
import math, os, subprocess
import numpy as np
import numpy.lib.stride_tricks as st

SR = 48000
db = lambda v: 10 ** (np.asarray(v, float) / 20)
to_db = lambda v: 20 * np.log10(np.maximum(np.abs(v), 1e-9))


def load(p, ch=2, sr=SR):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(sr), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).astype(np.float64)


def save(p, y):
    """48 kHz, 24 bit. A tiny noise (dither) keeps the last quiet second smooth, and true zeros stay zeros."""
    r = np.random.default_rng(1); q = 2 ** -23
    z = np.where(np.abs(y) > q / 4, y + (r.random(y.shape) - r.random(y.shape)) * q, 0)
    v = np.clip(np.round(z * 2 ** 23), -2 ** 23, 2 ** 23 - 1).astype('<i4')
    b = v.reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's24le', '-ar', str(SR), '-ac', str(y.shape[1]), '-i', '-', '-c:a', 'pcm_s24le', p], input=b, check=True)


def shape(x, f):
    """Filter x with a curve f(frequency) -> gain, without any delay."""
    m = _fast(len(x) + SR // 2)
    g = f(np.maximum(np.fft.rfftfreq(m, 1 / SR), 1e-6))
    X = np.fft.rfft(x, m, axis=0)
    return np.fft.irfft(X * (g if x.ndim == 1 else g[:, None]), m, axis=0)[:len(x)]


def _fast(n):
    """The next length the FFT likes."""
    best = 1 << int(math.ceil(math.log2(n)))
    for a in (3, 5, 9, 15):
        k = a * (1 << max(0, int(math.ceil(math.log2(n / a)))))
        best = min(best, k)
    return best


low = lambda x, c, n=2: shape(x, lambda f: 1 / (1 + (f / c) ** (2 * n)))
high = lambda x, c, n=2: shape(x, lambda f: 1 / (1 + (c / f) ** (2 * n)))
band = lambda x, a, b, n=2: shape(x, lambda f: 1 / (1 + (a / f) ** (2 * n)) / (1 + (f / b) ** (2 * n)))


def conv(a, b):
    m = _fast(len(a) + len(b))
    return np.fft.irfft(np.fft.rfft(a, m) * np.fft.rfft(b, m), m)[:len(a) + len(b) - 1]


def _k(f):
    """The ear curve of the loudness rule BS.1770: a lift above 1.5 kHz and a cut under 40 Hz."""
    w = 2 * math.pi * f / SR; z = np.exp(-1j * w)
    h = (1.53512485958697 - 2.69169618940638 * z + 1.19839281085285 * z ** 2) / (1 - 1.69065929318241 * z + .73248077421585 * z ** 2)
    return np.abs(h * (1 - 2 * z + z ** 2) / (1 - 1.99004745483398 * z + .99007225036621 * z ** 2))


def blocks(y, win=.4, hop=.1):
    """Loudness of each window (LUFS)."""
    y = y if y.ndim > 1 else np.stack([y, y], 1)
    p = np.concatenate([[0], np.cumsum((shape(y, _k) ** 2).sum(1))]); w, h = int(win * SR), int(hop * SR)
    a = np.arange(0, max(1, len(y) - w + 1), h)
    return -.691 + 10 * np.log10(np.maximum((p[np.minimum(a + w, len(y))] - p[a]) / w, 1e-12))


def lufs(y):
    b = blocks(y); g = b[b > -70]
    if not len(g): return -99.
    m = lambda v: 10 * np.log10((10 ** (v / 10)).mean())
    return float(m(g[g > m(g) - 10]))


def peak(y):
    """True peak in dB (four times finer than the samples)."""
    out = 0.
    for c in (y.T if y.ndim > 1 else [y]):
        for a in range(0, len(c), SR * 5):
            s = c[max(0, a - 2000):a + SR * 5 + 2000]; X = np.fft.rfft(s)
            out = max(out, np.abs(np.fft.irfft(np.concatenate([X, np.zeros(3 * (len(s) // 2))]), len(s) * 4)).max() * 4)
    return float(to_db(out))


rms = lambda y, a, b: float(to_db(np.sqrt((y[max(0, int(a * SR)):int(b * SR)] ** 2).mean())))


def limit(x, top, back=.12):
    """The gain of a clean limiter: it looks 4 ms ahead, so the wave keeps its form."""
    a = np.abs(x).max(1) if x.ndim > 1 else np.abs(x); w = int(.004 * SR); n = len(a)
    hold = st.sliding_window_view(np.concatenate([np.zeros(w), a, np.zeros(w)]), 2 * w + 1).max(1)[:n]
    want = np.minimum(1, top / np.maximum(hold, 1e-9))
    if want.min() >= 1: return np.ones(n)
    g = [1.0] * n; q, k = 1.0, float(np.exp(-1 / (back * SR)))
    for i, t in enumerate(want.tolist()): q = t if t < q else t + (q - t) * k; g[i] = q
    return np.minimum(want, np.convolve(np.pad(g, w, mode='edge'), np.ones(w) / w, 'same')[w:-w])


def spectrum(y, a, b):
    """Energy of each octave in dB (sum of left and right), 20 Hz to 20 kHz."""
    s = y[int(a * SR):int(b * SR)]; s = s * np.hanning(len(s))[:, None]
    P = (np.abs(np.fft.rfft(s, axis=0)) ** 2).sum(1) / max(1, len(s)) ** 2 * 4 / .375; f = np.fft.rfftfreq(len(s), 1 / SR)
    return {c: 10 * math.log10(P[(f >= c / 2 ** .5) & (f < c * 2 ** .5)].sum() + 1e-14) for c in (31, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000)}


def width(y, a=0, b=None):
    """Side against middle in dB, for the deep, the middle and the high tones. Under -20 = narrow, -6 = wide."""
    s = y[int(a * SR):None if b is None else int(b * SR)]; m, d = s.mean(1), (s[:, 0] - s[:, 1]) / 2; out = []
    for lo, hi in ((20, 150), (150, 1500), (1500, 12000)):
        out.append(float(to_db(np.sqrt((band(d, lo, hi) ** 2).mean())) - to_db(np.sqrt((band(m, lo, hi) ** 2).mean()))))
    return out


def clicks(y, k=14):
    """Where the wave jumps: the highest tones are far stronger than just before and after. Real hits are found as well."""
    h = np.abs(high(y.mean(1), 9000, 3)); w = int(.002 * SR); n = len(h) // w
    e = h[:n * w].reshape(n, w).max(1); out = []
    pad = np.pad(e, 12, mode='edge'); med = np.median(st.sliding_window_view(pad, 25), 1)
    for i in np.where((e > k * np.maximum(med, 2e-6)) & (e > 3e-5))[0]:
        t = i * w / SR
        if not out or t - out[-1][0] > .05: out.append((round(t, 3), round(float(to_db(e[i])), 0)))
    return out


def picture(y, path, marks=(), W=1500, H=620, top=120):
    """A picture of the sound: loudness above, all tones below (20 Hz to 16 kHz), white lines where something must happen."""
    from PIL import Image, ImageDraw
    n = 8192; hop = max(1, (len(y) - 1) // W); m = np.pad(y.mean(1), (n // 2, n)); win = np.hanning(n); secs = len(y) / SR
    F = np.geomspace(20, 16000, H)[::-1]; fr = np.fft.rfftfreq(n, 1 / SR); im = np.zeros((H, W))
    for i in range(W):
        P = np.abs(np.fft.rfft(m[i * hop:i * hop + n] * win)) * 4 / n
        im[:, i] = 20 * np.log10(np.interp(F, fr, P) + 1e-7)
    v = np.clip((im + 105) / 85, 0, 1); C = np.array([(6, 6, 16), (60, 20, 90), (190, 50, 80), (250, 160, 50), (255, 250, 220)], float)
    k = v * 4; i0 = np.minimum(k.astype(int), 3); rgb = C[i0] + (C[i0 + 1] - C[i0]) * (k - i0)[..., None]
    I = Image.new('RGB', (W, H + top), (14, 14, 18)); I.paste(Image.fromarray(rgb.astype(np.uint8)), (0, top)); d = ImageDraw.Draw(I)
    b = blocks(np.pad(y, ((int(.2 * SR), int(.2 * SR)), (0, 0))), .4, .05); X = lambda t: t / secs * W; Y = lambda v: 6 + (-8 - max(-62, min(-8, v))) / 54 * (top - 12)
    for v in (-10, -20, -30, -40, -50, -60): d.line([(0, Y(v)), (W, Y(v))], fill=(48, 48, 58)); d.text((2, Y(v) - 5), str(v), fill=(140, 140, 150))
    d.line([(X(i * .05), Y(v)) for i, v in enumerate(b)], fill=(240, 220, 170), width=2)
    for f in (50, 100, 200, 500, 1000, 2000, 5000, 10000):
        yy = top + np.argmin(abs(F - f)); d.line([(0, yy), (12, yy)], fill=(255, 255, 255)); d.text((15, yy - 5), str(f), fill=(230, 230, 230))
    for t in range(0, int(secs) + 1): d.line([(X(t), top), (X(t), top + (10 if t % 5 else 18))], fill=(255, 255, 255)); d.text((X(t) + 2, top + 8), str(t), fill=(230, 230, 230))
    for t in marks: d.line([(X(t), 0), (X(t), H + top)], fill=(110, 170, 220))
    I.save(path)
