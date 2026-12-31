"""ads.love: "A love story. In numbers.": the one time table. Picture and sound read it.
30 pictures a second, one beat = 24 pictures (75 a minute), three beats a bar. A camera = (place of the middle of the dial in dots, dots for its radius) in a film of 1080 x 1920."""
import math
FPS, BEAT, BAR, N, W, H = 30, 24, 72, 890, 1080, 1920
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def at(px, py, R, sx, sy): return (sx - px * R, sy + py * R, R)      # the place px, py of the dial stands at sx, sy
GOLD = '#f2c078'
# k, face, look | a, e = from, to | t = the hour at picture `ref` | fact = where the light lies (x, y, how wide) | yaw, pitch: how the wrist turns
S = [dict(k='stones', face='EightStones', look=2, a=0, e=144, ref=0, t=(17, 12, 40), day=17, fact=(-.10, -.73, .30), yaw=(-15, 9), pitch=(3, -5), cam=[(0, (540, 1000, 405)), (60, (540, 985, 420)), (112, at(-.10, -.73, 640, 540, 800)), (144, at(-.10, -.73, 665, 540, 800))], heart=66, steps=5212, batt=78, rain=40, temp=21, room='table'),
     dict(k='garden', face='StoneGarden', look=1, a=144, e=216, ref=144, t=(18, 40, 10), day=17, fact=(-.54, .52, .26), yaw=(11, -7), pitch=(-4, 3), cam=[(144, at(-.54, .52, 590, 505, 900)), (216, at(-.54, .52, 640, 515, 895))], heart=71, steps=5980, batt=71, rain=80, temp=20, room='rain'),
     dict(k='plate', face='TopPlate', look=1, a=216, e=288, ref=216, t=(19, 22, 14), day=17, fact=(-.46, .56, .34), yaw=(-10, 8), pitch=(3, -3), cam=[(216, at(-.46, .56, 600, 520, 905)), (288, at(-.46, .56, 640, 530, 900))], heart=92, steps=8184, batt=66, rain=80, temp=20, room='street'),
     dict(k='seam', face='GoldenSeam', look=1, a=288, e=360, ref=336, t=(19, 30, 0), day=17, fact=(.10, -.66, .30), yaw=(9, -5), pitch=(4, -3), cam=[(288, (540, 1000, 455)), (336, (540, 1000, 440)), (341, (540, 1000, 452)), (360, (540, 1000, 456))], heart=95, steps=8431, batt=65, rain=70, temp=20, room='gold'),
     dict(k='jewel', face='JewelBox', look=3, a=360, e=504, ref=360, t=(19, 31, 6), day=17, fact=(.62, .34, .34), yaw=(-13, 12), pitch=(4, -4), cam=[(360, at(.62, .34, 600, 540, 880)), (504, at(.62, .34, 900, 540, 850))], heart=92, steps=8440, batt=65, rain=60, temp=20, room='jewel'),
     dict(k='pool', face='Lido', look=3, a=504, e=576, ref=504, t=(22, 46, 20), day=17, fact=(0, 0, .74), yaw=(10, -8), pitch=(-3, 3), cam=[(504, (540, 1005, 430)), (576, (540, 1000, 462))], heart=96, steps=9870, batt=31, rain=10, temp=19, room='pool'),
     dict(k='saturn', face='Saturn', look=0, a=576, e=648, ref=600, t=(0, 0, 0), day=18, fact=(0, .70, .30), yaw=(-9, 8), pitch=(3, -2), cam=[(576, (540, 1010, 470)), (648, (540, 1005, 430))], heart=88, steps=12940, batt=9, rain=0, temp=18, room='stars'),
     dict(k='court', face='Observatory', look=0, a=648, e=890, ref=648, t=(8, 8, 12), day=18, fact=(-.65, .36, .27), yaw=(-10, 7), pitch=(4, -3), cam=[(648, at(-.65, .36, 600, 480, 905)), (716, at(-.65, .36, 625, 485, 900)), (770, (540, 1010, 405)), (816, (540, 1010, 398)), (846, (540, 655, 282)), (890, (540, 655, 278))], heart=58, steps=212, batt=100, rain=0, temp=18, room='morning')]
GOLDLIGHT, YOU, HEART, NIGHT, BACK, TELL, END = 336, 336, 432, 600, 720, 744, 822
# words: (from, to, lines, 'top' or 'low', ink)
WORDS = [(6, 40, ['A love story.'], 'top', 0), (40, 72, ['A love story.', 'In numbers.'], 'top', 0), (86, 144, ['Dinner at', 'half past seven.'], 'low', 0), (150, 216, ['It may rain.', 'You go anyway.'], 'top', 0), (222, 288, ['You walk faster.'], 'top', 0), (292, 334, ['Half past seven.'], 'top', 0),
         (YOU, 360, ['You.'], 'top', 0), (HEART, 504, ['Your heart knew first.'], 'low', 0), (510, 576, ['Nobody looks at the time.'], 'top', 0), (NIGHT + 4, 648, ['And then it is tomorrow.'], 'top', 0), (656, 718, ['Half past seven.', 'Again.'], 'top', 1), (TELL, 820, ['And you only wanted', 'to know the time.'], 'top', 1)]


def shot(f): return next(s for s in S if s['a'] <= f < s['e'])


def spline(K, f):
    """from key to key, soft at each"""
    if f <= K[0][0]: return K[0][1]
    for (a, p), (b, q) in zip(K, K[1:]):
        if f <= b:
            t = (f - a) / (b - a); t = ease(t) if len(K) > 2 else t; r = p[2] * (q[2] / p[2]) ** t; return (*(u + (v - u) * t for u, v in zip(p[:2], q[:2])), r)
    return K[-1][1]


def camera(f): return spline(shot(f)['cam'], f)
def turn(f):
    s = shot(f); e = min(s['e'], 830); t = clamp((f - s['a']) / (e - s['a'])); t = .5 * t + .5 * ease(t); return tuple(a + (b - a) * t for a, b in (s['yaw'], s['pitch']))


def heart(f):
    s = shot(f)
    if s['k'] != 'jewel': return s['heart']
    return round(92 + 32 * ease((f - 384) / 96))                          # 92 to 124


def steps(f):
    s = shot(f); n = s['steps']
    if s['k'] == 'plate': n += int((f - s['a']) / 9)
    if s['k'] == 'saturn' and f >= NIGHT: n = 0                          # a new day begins with no steps
    return n


def clock(f):
    s = shot(f); h, m, x = s['t']; t = h * 3600 + m * 60 + x + (f - s['ref']) / FPS; d = s['day']
    if t < 0: t += 86400; d -= 1
    return f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:07.4f}', f'2026-06-{d}'


def lights(f):
    """how bright the face is, and the round lights on it: (rest, [(x, y, wide, 0..1)])"""
    s = shot(f); k, a = s['k'], s['a']; F = s['fact']; up = ease((f - a + 8) / 20)
    if k == 'stones': g = ease((f - 66) / 34); return .95 - .50 * g, [(*F, g)]
    if k == 'seam': g = ease((f - GOLDLIGHT) / 6); return .52 + .48 * g, [(*F, up)]
    if k == 'pool': return .55, [(*F, up)]
    if k == 'saturn': g = ease((f - NIGHT) / 10); return .52 + .46 * g, [(*F, up)]
    if k == 'court': g = ease((f - BACK - 14) / 40); return .66 + .34 * g, [(*F, up)]
    return dict(garden=.66, plate=.58, jewel=.52)[k], [(*F, up)]


if __name__ == '__main__':
    for s in S: print(s['k'], s['a'], s['e'], clock(s['a']), clock(s['e'] - 1), camera(s['a']), camera(s['e'] - 1))
