"""ads.beat: the one time table of "Sound on" (the version of 31 December 2026). The pictures of the dials, the cut and the sound all read it, so what you hear is what you see.

120 beats a minute, 30 pictures a second. One second is the loop, as on a real watch:  boom .0 | tock .25 | clack .5 | ding .625 | drip .75 ; the fan turns all the time; the stamp and the page come once, at a new minute.
T = seconds of the film. p(T) = the same without the breath (17 to 18: all stand still, only the drop falls). t = the clock of a face in seconds after 10:08:00 (60 = the new minute)."""
import json, sys
FPS = 30
STOP, GO, MINUTE, QUIET, NAME, END = 17., 18., 20., 22., 24.1, 26.5
#        name      from  word      room       strap      case      near: x, y (dial, -1 .. 1), how near      in the wall it stays till QUIET
FACES = [dict(k='still', a=0., word='drip', room='#8fd3f7', strap='#4aa9e0', case='SILVER', near=(0, .15, 1.34)),
         dict(k='tempo', a=3., word='tock', room='#ff9c86', strap='#f0573d', case='WARM', near=(0, .34, 1.35)),
         dict(k='breeze', a=5., word='whirr', room='#a9e5c4', strap='#2f9463', case='WARM', near=(.05, .1, 1.35)),
         dict(k='typist', a=7., word='clack', room='#ffa9cb', strap='#ff5f9e', case='SILVER', near=(-.05, .18, 1.35)),
         dict(k='pinball', a=9., word='ding', room='#ffc58f', strap='#ef8a3c', case='DARK', near=(-.10, 0, 1.16)),
         dict(k='passport', a=11., word='thump', room='#c9b6ff', strap='#8f70f0', case='WARM', near=(0, .05, 1.18)),
         dict(k='paper', a=13., word='swoosh', room='#cfe882', strap='#93bb2f', case='SILVER', near=(0, .1, 1.20)),
         dict(k='desk', a=15., lead=.27, word='boom', room='#ffe07a', strap='#f3b01f', case='WARM', near=(0, .40, 1.62), hold=1.22)]
CALM = dict(k='veranda', a=QUIET, word='', room='#fff0da', strap='#f1dcbc', case='SILVER', near=(0, 0, 1.))
N = int(END * FPS)
HOLD = STOP - 1 / FPS
PM = MINUTE - (GO - STOP)                      # the new minute, in p


def play(T, k=''): return T if T < STOP or k == 'still' else HOLD if T < GO else T - (GO - STOP)


def hits(k):
    """the moments of the film when this face makes its sound"""
    f = next(q for q in FACES if q['k'] == k); a = f['a']; off = dict(still=.75, tempo=.25, typist=.5, pinball=.625, desk=0.).get(k)
    if k == 'passport': return [11.5, MINUTE]
    if k == 'paper': return [13.62, MINUTE - .43]          # the middle of the page that turns (it lands .43 later)
    if k == 'breeze': return [a, STOP and GO]
    return [q + off for q in range(int(a), int(QUIET)) if q + off >= a and (k == 'still' or not STOP <= q + off < GO)]


def moment(k, T):
    """which picture of the face k is seen at T: (name of the picture, clock t, edition). Equal pictures have equal names."""
    p = play(T, k); late = T >= STOP
    if k == 'still': t = 20.09 + (p % 1. if T >= 3.4 else p); return f'{t:.4f}', t, ''
    if k == 'tempo': x = (p - 3.25) % 2.; x = min(x, 2. - x); m = '09' if p >= PM + .25 else '08'; return f'{m}-{x:.4f}', x / 2., m
    if k == 'breeze': x = p % 1.; return f'{x:.4f}', x, ''
    if k == 'typist': t = 60.06 + p - PM - .5 if late else 40.06 + p - 7.5; return f'{t:.4f}', t, ''
    if k == 'pinball': t = 60. + p - PM - .625; return f'{t:.4f}', t, ''
    if k == 'passport': t = 59.93 + p - (PM if late else 11.5); return f'{"b" if late else "a"}-{t:.4f}', t, 'b' if late else 'a'
    if k == 'paper': t = 60.24 + p - PM if late else 60. + p - 13.82; return f'{"b" if late else "a"}-{t:.4f}', t, 'b' if late else 'a'
    if k == 'desk': t = 60. + p - PM; return f'{t:.4f}', t, ''
    if k == 'veranda': s = 36 + int(T - QUIET + 1e-6); return f'{s}', float(s), ''


def pictures(k, t0=0., t1=99., thin=1):
    """thin = 2: after the first two seconds only every second picture (the quick film)"""
    f = next(q for q in FACES + [CALM] if q['k'] == k); e = END if k == 'veranda' else QUIET; seen = {}
    for i in range(N):
        T = i / FPS
        if T > f['a'] + 2 and i % thin: continue
        if max(f['a'] - f.get('lead', 0), t0) - 1e-6 <= T < min(e, t1) - 1e-6: n, t, v = moment(k, T); seen.setdefault(n, (n, t, v))
    return list(seen.values())


if __name__ == '__main__':
    for q in FACES + [CALM]: P = pictures(q['k']); print(q['k'], len(P), P[0][0], P[-1][0], [round(h, 3) for h in hits(q['k'])] if q['k'] != 'veranda' else '')
