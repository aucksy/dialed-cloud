"""Nothing may stay behind when the watch goes dark.

A picture with its own alpha (<Transform target="alpha">) that also carries the fade for the night (<Variant target="alpha" value="0">) has two masters: the
watch can give it its own alpha back in the middle of the fade. Then it stands there alone on the black dial, for a moment or as long as the watch rests (lab,
31 Dec 2026: 14 of 60 naps of a test face, the moon of Eclipse, the metal wheels of Blueprint). With the fade on a group round it that never happened.
Here the fade goes to such a group. Neighbours with the same fade share one. Awake and at rest nothing changes.
A picture that adds its light (blendMode) cannot go into a group: there its light reaches nothing. It gets another fade: its colour goes to black, and black adds
nothing. The alpha then has one master again (Eclipse: 0 of 21 naps with a lit moon, before it was 18 of 30).

The second fault (lab, 1 Jan 2027, `night=15`): a part that comes up only while the watch rests, a new figure of the time in a Condition, never gets its night
fade: from the first new minute on it stood there as in the day (Railway, Pinball too bright; Paddock grey and full instead of its outline). So a night fade
never stands inside a Condition: lift() puts it on a group round the Condition.

The same inside the slots (lab, 1 Jan 2027, `ticks=`): an app sends words of another shape while the watch rests (a title, no sign), another arm of a Condition comes
up, and its words are gone or stand there as in the day (Lanes, Ghost, Typist: each time; with the fade outside the Condition: never, 40 changes). late_data() finds
these Conditions, also those on weather, pulse or steps. It is no fault that stops a build: many such faces come up right (Metro, Cockpit, Rally).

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
            if f and mixes(k):
                if k['at'].get('blendMode') not in ('PLUS', 'ADD', 'SCREEN') or 'renderMode' in k['at']: raise SystemExit(f'dusk.py: {k["at"]}: black light would be seen here. Put the fade on a group by hand')
                if 'tintColor' not in k['at']: p = k['a'] + 1 + len(k['tag']); new.append((p, p, ' tintColor="#ffffffff"'))
                new.extend((v['a'], v['b'], xml[v['a']:v['b']].replace('target="alpha" value="0"', 'target="tintColor" value="#ff000000"')) for v in f)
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


# ---------- no night fade inside a Condition ----------
PARTS = ('PartImage', 'PartText', 'PartDraw', 'PartAnimatedImage')


def inner(xml, n):
    """the words between the start and the end of an element, and the start itself"""
    m = TOKEN.match(xml, n['a'])
    return m[0], '' if m[4] else xml[m.end():n['b'] - len(n['tag']) - 3]


def pieces(xml, n):
    """[(fade or None, words), ...]: what to draw one after the other instead of n. None = as it is. ValueError = too tangled"""
    has = lambda q: any(k['tag'] == 'Variant' for k in walk(q))
    here = xml[n['a']:n['b']]
    if not has(n): return [(None, here)]
    vs = [k for k in n['kids'] if k['tag'] == 'Variant']; own = [k for k in vs if k['at']['target'] == 'alpha']
    head, _ = inner(xml, n)
    if n['tag'] in PARTS or n['tag'] == 'Group' and vs:
        if len(own) != 1 or len(vs) != 1 or mixes(n) or any(k['tag'] == 'Transform' and k['at'].get('target') == 'alpha' for k in n['kids']): raise ValueError(n['at'].get('name') or n['tag'])
        if any(has(k) for k in n['kids']): raise ValueError('a fade in a fade: ' + n['at'].get('name', ''))
        v = own[0]; zero = v['at']['value'] == '0'; al = n['at'].get('alpha')
        words = here[:v['a'] - n['a']] + here[v['b'] - n['a']:]
        if not zero and al is not None: words = re.sub(r'\salpha="[^"]*"', '', head, count=1) + words[len(head):]
        return [((xml[v['a']:v['b']], None if zero else al), words)]
    if n['tag'] == 'Group':
        if any(k['at'].get('blendMode') or k['at'].get('renderMode') for k in n['kids']): raise ValueError('blend in ' + n['at'].get('name', ''))      # Badges: words cut out of threads; lifted, they came out up to 12 steps darker at rest
        plain = [k for k in n['kids'] if k['tag'] in ('Transform', 'Reference', 'Launch', 'Localization')]; parts = [k for k in n['kids'] if k not in plain]
        runs = merge([pieces(xml, k) for k in parts])
        if len(runs) > 1 and any(k['tag'] in ('Reference', 'Launch') for k in plain): raise ValueError('cannot be cut: ' + n['at'].get('name', ''))
        lead = ''.join(xml[k['a']:k['b']] for k in plain)
        return [(f, head + lead + w + '</Group>') for f, w in runs]
    if n['tag'] in ('Condition', 'ListConfiguration', 'BooleanConfiguration'):
        arms = [k for k in n['kids'] if k['tag'] != 'Expressions']; first = ''.join(xml[k['a']:k['b']] for k in n['kids'] if k['tag'] == 'Expressions')
        each = [merge([pieces(xml, k) for k in arm['kids']]) for arm in arms]
        order = []                                          # [fade, {arm: words}] in the order in which they lie on each other in each arm; a fade can come more than once
        for i, runs in enumerate(each):
            at = -1
            for f, w in runs:
                to = next((j for j in range(at + 1, len(order)) if order[j][0] == f), None)
                if to is None: to = at + 1; order.insert(to, [f, {}])
                order[to][1][i] = w; at = to
        out = []
        for f, words in order:
            body = ''
            for i, arm in enumerate(arms):
                h, _ = inner(xml, arm)
                body += (h[:-2] + '>' if h.endswith('/>') else h) + (words.get(i) or '<Group name="none" x="0" y="0" width="1" height="1"/>') + f'</{arm["tag"]}>'
            out.append((f, head + first + body + f'</{n["tag"]}>'))
        return out
    raise ValueError(n['tag'])


def merge(lists):
    out = []
    for f, w in (q for l in lists for q in l):
        if out and out[-1][0] == f: out[-1] = f, out[-1][1] + w
        else: out.append((f, w))
    return out


def late(xml):
    """The outermost Conditions on the clock, outside the slots, with a night fade inside them"""
    def go(n):
        for k in n['kids']:
            if k['tag'] == 'ComplicationSlot': continue
            if k['tag'] == 'Condition' and any(q['tag'] == 'Variant' for q in walk(k)) and any(re.search(r'\[(YEAR|MONTH|DAY|HOUR|MINUTE|SECOND)', xml[q['a']:q['b']]) for q in walk(k) if q['tag'] == 'Expression'): yield k
            else: yield from go(k)
    return list(go(tree(xml)))


def moving(xml, n):
    """a Condition that asks for data (of an app in a slot, weather, pulse, steps ...): it can change while the watch rests"""
    return n['tag'] == 'Condition' and any(re.search(r'\[(?!CONFIGURATION|IS_24)[A-Z]', xml[e['a']:e['b']]) for q in n['kids'] if q['tag'] == 'Expressions' for e in q['kids'])


def late_data(xml):
    """The outermost Conditions on data, also inside the slots, with a night fade inside them"""
    def go(n):
        for k in n['kids']:
            if moving(xml, k) and any(q['tag'] == 'Variant' for q in walk(k)): yield k
            else: yield from go(k)
    return list(go(tree(xml)))


def lift(xml, say=None): return raise_(raise_(xml, late, 'still', say), late_data, 'calm', say)


def raise_(xml, find, name, say):
    out, at, count = [], 0, 0
    for n in find(xml):
        try: runs = pieces(xml, n)
        except ValueError as e:
            if say: say(f'   stays in its Condition: {e}')
            continue
        box = n['up']
        while not ('width' in box['at'] and 'height' in box['at']): box = box['up']
        w = ''
        for f, words in runs:
            if f: w += f'<Group name="{name}_{count}" x="0" y="0" width="{box["at"]["width"]}" height="{box["at"]["height"]}"' + (f' alpha="{f[1]}"' if f[1] is not None else '') + f'>{f[0]}{words}</Group>'; count += 1
            else: w += words
        out += [xml[at:n['a']], w]; at = n['b']
    return ''.join(out) + xml[at:]


if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for d in sys.argv[1:] if sys.argv[1:] != ['--list'] else sorted(glob.glob(os.path.join(root, 'Lucent-*'))):
        p = os.path.join(d, 'app/src/main/res/raw/watchface.xml')
        if not os.path.exists(p): continue
        old = open(p, encoding='utf-8', newline='').read(); count = lambda x: len(faults(x)) + len(late(x)) + len(late_data(x)); n = count(old)
        if sys.argv[1:] == ['--list']:
            if n: print(os.path.basename(d), n)
            continue
        new = lift(dusk(old), print)
        if new != old:
            open(p, 'w', encoding='utf-8', newline='').write(new)
        print(os.path.basename(d), f'{n} places, {new.count(chr(34) + "dusk_") - old.count(chr(34) + "dusk_")} groups, {count(new)} left')
