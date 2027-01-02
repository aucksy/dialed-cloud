"""TOUCH: whose number does a finger hit? `python forge/touch.py [Face ...]`
Each number (the middle of its words) must lie in its own box or arc only: a finger there must not open what another box shows.
Our own numbers (Group own<slot>) count with their box too."""
import sys, glob, math, os, re
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
num = lambda e, k, d=0.0: float(e.get(k, d)) if re.match(r'^-?[\d.]+$', str(e.get(k, d))) else d


def words(e, x=0.0, y=0.0):
    """the middles of all lines of words below e, in the space of e's parent"""
    if e.tag == 'PartText':
        yield x + num(e, 'x') + num(e, 'width') / 2, y + num(e, 'y') + num(e, 'height') / 2
        return
    if e.tag in ('Group', 'Condition', 'Compare', 'Default', 'Complication', 'ListConfiguration', 'ListOption', 'BooleanConfiguration', 'BooleanOption'):
        if e.tag == 'Group':
            x, y = x + num(e, 'x'), y + num(e, 'y')
        for c in e:
            yield from words(c, x, y)


def inside(b, x, y):
    if b['tag'] == 'BoundingArc':
        return b['r'] - b['t'] <= math.hypot(x - b['x'], y - b['y']) <= b['r'] and (math.degrees(math.atan2(x - b['x'], b['y'] - y)) - b['a0']) % 360 <= b['a1'] - b['a0']
    if b['tag'] == 'BoundingOval':
        rx, ry = b['w'] / 2, b['h'] / 2
        return ((x - b['x'] - rx) / rx) ** 2 + ((y - b['y'] - ry) / ry) ** 2 <= 1
    return b['x'] <= x <= b['x'] + b['w'] and b['y'] <= y <= b['y'] + b['h']


def places(path):
    """[(slot id, its box, the middles of its words)]"""
    slots = []
    for s in ET.parse(path).getroot().iter('ComplicationSlot'):
        sx, sy = num(s, 'x'), num(s, 'y')
        b = next((c for c in s if c.tag.startswith('Bounding')), None)
        box = dict(tag=b.tag if b is not None else 'BoundingBox', x=sx, y=sy, w=num(s, 'width'), h=num(s, 'height'))
        if b is not None and b.tag == 'BoundingArc':
            box.update(x=sx + num(b, 'centerX'), y=sy + num(b, 'centerY'), r=num(b, 'width') / 2, t=num(b, 'thickness'), a0=num(b, 'startAngle'), a1=num(b, 'endAngle'))
        elif b is not None:
            box.update(x=sx + num(b, 'x'), y=sy + num(b, 'y'), w=num(b, 'width'), h=num(b, 'height'))
        slots.append((s.get('slotId'), box, [p for c in s if c.tag == 'Complication' and c.get('type') == 'SHORT_TEXT' for p in words(c, sx, sy)]))
    return slots


def main(names):
    bad = 0
    for path in sorted(glob.glob(os.path.join(ROOT, 'Lucent-*', 'app/src/main/res/raw/watchface.xml'))):
        face = re.search(r'Lucent-([^/\\]+)', path).group(1)
        if names and face not in names:
            continue
        slots = places(path)
        for i, b, at in slots:
            for x, y in at[:4]:
                if b['tag'] == 'BoundingArc' and math.hypot(x - 240, y - 240) < 3:  # words on a bow: no middle of their own
                    continue
                if not inside(b, x, y):
                    print(f'{face}: the words of place {i} at {x:.0f},{y:.0f} lie outside its own box (they move?)'); break
                hit = [j for j, o, _ in slots if j != i and inside(o, x, y)]
                if hit:
                    print(f'{face}: a finger on place {i} at {x:.0f},{y:.0f} also hits place {", ".join(hit)}'); bad += 1; break
    print(bad, 'faults')
    return bad


if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1:]) else 0)
