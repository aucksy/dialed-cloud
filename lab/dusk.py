"""Nothing may stay behind when the watch goes dark.

A picture with its own alpha (<Transform target="alpha">) that also carries the fade for the night (<Variant target="alpha" value="0">) has two masters: the
watch can give it its own alpha back in the middle of the fade. Then it stands there alone on the black dial, for a moment or as long as the watch rests (lab,
31 Dec 2026: 14 of 60 naps of a test face, the moon of Eclipse, the metal wheels of Blueprint). With the fade on a group round it that never happened.
Here the fade goes to such a group. Neighbours with the same fade share one. Awake and at rest nothing changes.
A picture that adds its light (blendMode) cannot go into a group alone: there its light reaches nothing. Its face must put it into one group with what lies
under it, and the fade on that group. check.py names such pictures. (A fade without a duration, or a [REFERENCE], does not help: tried.)

  dusk.py <FaceDir> ...    changes faces that are written already. Face.write() does the same for new ones. Safe to run twice.
  dusk.py --list           says which faces still have it
"""
import glob, os, re, sys

TOKEN = re.compile(r'<!--.*?-->|<\?.*?\?>|<(/?)([A-Za-z]\w*)((?:[^>"]|"[^"]*")*?)(/?)>', re.S)
ATTR = re.compile(r'(\w+)="([^"]*)"')


def tree(xml):
    """Each element: name, attributes, start and end in the text, children. The text itself stays as it is."""
    top = dict(tag='', at={}, a=0, b=len(xml), kids=[], up=None); at = top
    for m in TOKEN.finditer(xml):
        if m[2] is None: continue
        if m[1]:
            if at['tag'] != m[2]: raise SystemExit(f'dusk.py: </{m[2]}> closes <{at["tag"]}>')
            at['b'] = m.end(); at = at['up']; continue
        n = dict(tag=m[2], at=dict(ATTR.findall(m[3])), a=m.start(), b=m.end(), kids=[], up=at); at['kids'].append(n)
        if not m[4]: at = n
    if at is not top: raise SystemExit(f'dusk.py: <{at["tag"]}> is never closed')
    return top


def fades(n):
    """(fade, ...) when this element has an alpha of its own and a fade for the night on it"""
    if not any(k['tag'] == 'Transform' and k['at'].get('target') == 'alpha' for k in n['kids']): return []
    # another value than 0 says how bright the part is at rest (the colon of Filament): it is seen anyway
    return [k for k in n['kids'] if k['tag'] == 'Variant' and k['at'].get('target') == 'alpha' and k['at'].get('value') == '0']


def mixes(n): return bool({'blendMode', 'renderMode'} & set(n['at']))


def walk(n):
    for k in n['kids']:
        yield k
        yield from walk(k)


def faults(xml):
    return [n for n in walk(tree(xml)) if fades(n)]


def dusk(xml):
    top, new, count = tree(xml), [], [0]                    # new = (from, to, words)
    def go(n):
        run = []                                            # neighbours with the same fade
        def close():
            if not run: return
            box = n
            while not ('width' in box['at'] and 'height' in box['at']): box = box['up']
            v = run[0][1]; fade = xml[v['a']:v['b']]
            new.append((run[0][0]['a'], run[0][0]['a'], f'<Group name="dusk_{count[0]}" x="0" y="0" width="{box["at"]["width"]}" height="{box["at"]["height"]}">{fade}')); count[0] += 1
            new.extend((v['a'], v['b'], '') for _, v in run); new.append((run[-1][0]['b'], run[-1][0]['b'], '</Group>')); run.clear()
        for k in n['kids']:
            f = fades(k)
            ok = len(f) == 1 and not mixes(k)
            if not ok or run and xml[run[0][1]['a']:run[0][1]['b']] != xml[f[0]['a']:f[0]['b']]: close()
            if ok: run.append((k, f[0]))
            go(k)
        close()
    go(top)
    # ends of inner groups stand before ends of outer ones, starts of outer groups before starts of inner ones
    out, at = [], 0
    for a, b, words in sorted(new, key=lambda c: c[0]):
        out += [xml[at:a], words]; at = b
    return ''.join(out) + xml[at:]


if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for d in sys.argv[1:] if sys.argv[1:] != ['--list'] else sorted(glob.glob(os.path.join(root, 'Lucent-*'))):
        p = os.path.join(d, 'app/src/main/res/raw/watchface.xml')
        if not os.path.exists(p): continue
        old = open(p, encoding='utf-8', newline='').read(); n = len(faults(old))
        if sys.argv[1:] == ['--list']:
            if n: print(os.path.basename(d), n)
            continue
        new = dusk(old)
        if new != old:
            open(p, 'w', encoding='utf-8', newline='').write(new)
        print(os.path.basename(d), f'{n} pictures, {new.count(chr(34) + "dusk_") - old.count(chr(34) + "dusk_")} groups, {len(faults(new))} left')
