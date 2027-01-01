"""ads.broke: "It broke. Now it is better.": the one time table. Pictures, words and sound read it.
30 pictures a second, film 1080 x 1920. One unit = the radius of the plate; the table is z = 0."""
import math
FPS, W, H = 30, 1080, 1920
T = dict(land=1.2, rest=1.75, broke=(1.85, 4.0), home=4.0, whole=6.05, near=(5.95, 6.75), gold=(6.45, 8.75), used=(6.95, 9.15), back=(9.15, 9.8), facts=(9.6, .14), tells=(11., 13.8), lift=13.9, minute=16.3, better=(17.2, 19.6), name=19.7, end=22.6)
N = round(T['end'] * FPS); DIAL = 1.86                           # DIAL: how high the dial of the watch stands over the table
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
def build(t): return min(t, 13.) if t < T['lift'] else 13. + (t - T['lift']) * 1.8 / (T['minute'] - T['lift']) if t < T['minute'] else 14.8 + t - T['minute']      # the watch comes together: its own slower clock, 13 to 14.8
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def soft(t): t = clamp(t); return t * t * t * (t * (6 * t - 15) + 10)
def go(t, a, b): return ease((t - a) / (b - a))
# camera: from (second) -> how far from straight above, dots for the radius, place of the middle on the film, how high the middle is
CAM = [(0, (23, 402, 1010, .03)), (T['near'][0], (23, 402, 1010, .03)), (T['near'][1], (37, 690, 1215, .05)), (T['back'][0], (37, 690, 1215, .05)), (T['back'][1], (13, 420, 1000, .05)), (13., (13, 420, 1000, .05)), (14.55, (17, 294, 1000, DIAL)), (99, (17, 294, 1000, DIAL))]


def camera(f):
    t = build(f / FPS)
    for (a, p), (b, q) in zip(CAM, CAM[1:]):
        if t <= b: u = soft((t - a) / (b - a)); return tuple(p[i] * (q[i] / p[i]) ** u if i == 1 else p[i] + (q[i] - p[i]) * u for i in range(4))


def clock(f):
    """the hour on the watch: the hands sweep to the right time, then real seconds; a full minute at T['minute']"""
    t = f / FPS; s = 10 * 3600 + 9 * 60 + (t - T['minute']); s -= 29 * 60 * (1 - ease((build(t) - 13.35) / .95)); return f'{int(s // 3600)}:{int(s // 60) % 60:02d}:{s % 60:07.4f}'


def parts(f):
    """how much of the hands, of the second hand and of the running light is there"""
    t = build(f / FPS); return go(t, 13.35, 13.75), go(t, 14.15, 14.45), go(t, 13.25, 13.65)


FACT = ['temp', 'steps', 'heart', 'mail', 'event', 'rain', 'battery', 'date']
def fact(i, t): a = T['facts'][0] + i * T['facts'][1]; return clamp((t - a) / .42)
def front(t): a, b = T['gold']; u = clamp((t - a) / (b - a)); return u * .55 + .45 * ease(u)            # how far the gold has run, 0..1
