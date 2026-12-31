"""ads.need: brings the small pictures a film needs from the full (private) face folders. Runs on the laptop, never in the cloud.

  python ads/need.py <story> "D:/Apps/WearOS Apps/WatchFaces/_work/wardrobe/faces"

It draws each second of each face of the story from the full folder, writes down which pictures were used, and copies only those
(png, webp, jpg, ttf, xml of the face). Never a script, a key or a build file."""
import os, re, shutil, sys
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(H)
sys.path[:0] = [H, os.path.join(R, 'forge')]
RES = os.path.join('app', 'src', 'main', 'res')
OK = ('.png', '.webp', '.jpg', '.ttf', '.xml')


def used(a):
    import look as L
    full, face, runs = a
    seen, old = set(), L.Look.bitmap
    def bitmap(self, name):
        seen.add(name.split('/')[-1])
        return old(self, name)
    L.Look.bitmap = bitmap
    for t, conf, date, dark, tilt in runs:
        L.look(os.path.join(full, 'Lucent-' + face), time=t, tilt=tilt, size=200, conf={k: str(v) for k, v in conf.items()}, date=date, ambient=dark)
    return face, seen


def main(name, full):
    import story
    S = story.load(name)
    films([story.scene(name, f) for f in range(0, S['frames'], 12 if any(x.get('speed', 1) > 1 for x in S['shots']) else 1)], full)


def films(states, full, exact=False):
    """exact: each state is drawn at its own part of a second (31 Dec: a gear that turns four times a second had pictures that no full second shows)."""
    runs = {}
    if exact:
        for st in states: d = st['dial']; runs.setdefault(d['face'], {})[repr((d['time'], d['tilt'], d['date']))] = (d['time'], d['conf'], d['date'], False, d['tilt'])
    for st in ([] if exact else states):
        ds = [st['dial']] + [dict(st['dial'], face=x['face'], conf=x['conf']) for x in [st['dial'].get('from')] if x and isinstance(x, dict)]
        for d in ds:
            for dark in (False, True):
                runs.setdefault(d['face'], {})[repr((d['time'][:8], sorted(d['conf'].items()), d['date'], dark, round(d['tilt'])))] = (d['time'][:8] + '.5', d['conf'], d['date'], dark, d['tilt'])      # cloth and metal have other pictures for a tilted wrist
    with ProcessPoolExecutor(int(os.environ.get('CORES') or 4)) as ex:
        for face, seen in ex.map(used, [(full, k, list(v.values())) for k, v in runs.items()]):
            src, dst = (os.path.join(b, 'Lucent-' + face) for b in (full, R))
            new = []
            fresh = not os.path.exists(dst)
            for d, _, files in os.walk(os.path.join(src, 'app', 'src', 'main')):
                rel = os.path.relpath(d, src)
                for n in files:
                    b, e = os.path.splitext(n)
                    if e not in OK or ('drawable-nodpi' in rel and b not in seen): continue
                    q = os.path.join(dst, rel, n)
                    if any(os.path.exists(os.path.splitext(q)[0] + x) for x in (e, '.png', '.webp')) or (not fresh and 'drawable-nodpi' not in rel): continue
                    os.makedirs(os.path.dirname(q), exist_ok=True)
                    if e == '.xml':
                        open(q, 'w', encoding='utf-8', newline='\n').write(open(os.path.join(d, n), encoding='utf-8').read())
                    else: shutil.copyfile(os.path.join(d, n), q)
                    new.append(n)
            print(face, len(seen), 'pictures used,', len(new), 'copied', ' '.join(new))


if __name__ == '__main__': main(*sys.argv[1:3])
