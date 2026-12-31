"""ads.ask: "Ask your wrist", the one time table. Picture and sound read it.
The strap is the question mark and the watch is its dot. When the watch knows, the strap snaps straight: ? becomes !.
30 pictures a second, one beat = 14 pictures (128.57 a minute). u = how straight the strap is: 0 = "?", 1 = "!"."""
FPS, BEAT = 30, 14
W, H, PX, CX, CY = 1080, 1920, 180, 742, 1372         # the wide picture: PX dots for the radius of a dial, the middle of the dial
day = lambda **k: {'STEP_COUNT': 6432, 'WEATHER.CHANCE_OF_PRECIPITATION': 10, **k}
WX = lambda t, r, c=1: {'WEATHER.TEMPERATURE': t, 'WEATHER.CHANCE_OF_PRECIPITATION': r, 'WEATHER.CONDITION': c}
# a, e = from, to | s = the snap | hour minute second of the face at the snap | near = x, y on the dial, dots for one radius (None = the whole watch stays)
S = [dict(k='control', face='ControlRoom', a=0, s=56, e=112, q='Rain', r='Yep!', room='#5b2be0', strap='#ffd21f', case='SILVER', at=(10, 8, 12.0), near=(0, -.44, 1080), env=day(**WX(17, 80, 6))),
     dict(k='collector', face='Collector', a=112, s=140, e=168, q='Battery', r='Low!', room='#c4161c', strap='#ffb0c8', case='WARM', at=(10, 8, 20.0), near=(.36, -.52, 1150), env=day(BATTERY_PERCENT=9)),
     dict(k='paddock', face='Paddock', a=168, s=196, e=224, q='Pulse', r='68!', room='#0c7c55', strap='#ff7a2f', case='SILVER', at=(10, 8, 30.0), near=(0, -.33, 1080), env=day(HEART_RATE=68)),
     dict(k='lanes', face='Lanes', a=224, s=252, e=280, q='Warm', r='Jump in!', room='#ff4f2e', strap='#00b9cc', case='SILVER', at=(10, 8, 59.0), near=(.12, .22, 700), env=day(**WX(31, 0))),
     dict(k='neon', face='NeonAlley', a=280, s=308, e=336, q='Time', r='10:09!', room='#101c63', strap='#ff2e93', case='DARK', at=(10, 9, 0.0), near=(0, .02, 600), env=day()),
     dict(k='daylight', face='Daylight', a=336, s=350, e=364, q='Steps', r='6,432', room='#b3122f', strap='#f6ead2', case='SILVER', at=(10, 8, 14.0), near=None, env=day()),
     dict(k='badges', face='Badges', a=364, s=378, e=392, q='Mail', r='Two', room='#e65c00', strap='#1f43cf', case='WARM', at=(10, 8, 40.0), near=None, env=day(UNREAD_NOTIFICATION_COUNT=2)),
     dict(k='blueprint', face='Blueprint', a=392, s=406, e=420, q='Lunch', r='12:30', room='#c2186b', strap='#b9f046', case='SILVER', at=(10, 8, 44.0), near=None, env=day()),
     dict(k='fan', face='ColourFan', a=420, s=434, e=448, q='Sunny', r='21\u00b0', room='#07696d', strap='#ff8a5c', case='SILVER', at=(10, 8, 24.0), near=None, env=day()),
     dict(k='library', face='Library', a=448, s=504, e=840, q='', r='', room='#1546d2', strap='#ff4a2b', case='WARM', at=(10, 8, 2.0), near=(0, 0, 540), env=day(UNREAD_NOTIFICATION_COUNT=2))]
END, N = 840, 910
PILE = 448                                                # every 7 pictures one more question
ALL = ['Mail', 'Steps', 'Warm', 'Pulse', 'Rain', 'Lunch', 'Battery', 'Date']
FACTS = [('Mail', 0, -.42), ('Steps', -.60, .19), ('Warm', .62, -.05), ('Pulse', -.60, .07), ('Lunch', 0, -.55), ('Rain', -.60, -.19)]      # one each beat from 504
TELL, DOOR, TRY, CAT, LAST = 588, 644, 700, 756, 784      # "Ask your wrist." | the door, silence | the strap tries | to the cat | "Ask the cat."


def shot(f): return next((s for s in S if s['a'] <= f < s['e']), None)


# the snap, picture by picture; and how a new "?" arrives (it rolls out like a paper horn)
SNAP = {-3: -.03, -2: -.08, -1: -.10, 0: .38, 1: .82, 2: 1.07, 3: 1.05, 4: .98, 5: .99}
COME = {0: -.34, 1: -.22, 2: -.08, 3: .05, 4: .03, 5: -.01}
NOD = {0: -.05, 1: -.11, 2: -.14, 3: -.12, 4: -.04, 5: .06, 6: .10, 7: .06, 8: .01, 9: -.03, 10: -.01}      # it asks: the strap leans back and lifts its head
ASKS = {'control': (4, 32), 'library': (680,)}
KEYS = [(DOOR - 1, 1.), (DOOR, .97), (DOOR + 3, .80), (DOOR + 6, .45), (DOOR + 9, .10), (DOOR + 12, -.06), (DOOR + 15, 0.), (TRY, 0.), (TRY + 3, -.05), (TRY + 8, .30), (TRY + 11, .44), (TRY + 13, .40), (TRY + 15, .46), (TRY + 17, .41), (TRY + 19, .44), (TRY + 25, .20), (TRY + 31, -.06), (TRY + 36, .02), (TRY + 40, 0.)]


def u(f):
    """how straight the strap is"""
    if f >= END: return 1. if f - END >= 14 + 5 else round(SNAP.get(f - END - 14, 0. if f - END < 14 else 1.), 2)
    s = shot(f)
    for a in ASKS.get(s['k'], ()):
        if f - a in NOD: return NOD[f - a]
    if s['k'] == 'library' and f >= DOOR - 1:
        for (a, p), (b, q) in zip(KEYS, KEYS[1:]):
            if a <= f <= b: return round(p + (q - p) * (f - a) / (b - a), 2)
        return 0.
    if f >= s['s'] - 3: return round(SNAP.get(f - s['s'], 1.), 2)
    return round(COME.get(f - s['a'], 0.) if s['a'] else 0., 2)          # the film begins with a finished question


def poses(k):
    r = range(END, N) if k == 'library' else (); s = next(q for q in S if q['k'] == k)
    return sorted({u(f) for f in [*range(s['a'], s['e']), *r]})


def clock(f):
    """(name, 'h:m:s') of the dial of picture f"""
    s = shot(f) or S[-1]; h, m, x = s['at']; t = h * 3600 + m * 60 + x + (f - s['s']) / FPS
    return f"{s['k']}-{f:04d}", f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:07.4f}'


def frames(): return range(N)


if __name__ == '__main__':
    for s in S: print(s['k'], len(poses(s['k'])), poses(s['k']))
    print(sum(len(poses(s['k'])) for s in S), 'straps', N / FPS, 's')
