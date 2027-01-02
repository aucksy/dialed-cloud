"""TIGHT: a number field is as big as what it shows. The editor of a real watch draws its guide lines by the field (x, y, width, height), and not
by the Bounding shape inside it. A field over the whole dial gives a line in a wrong place, and a finger opens the wrong field (the owner's Facet, 2 Jan 2027).
  python lab/tight.py <watchface.xml> [out.xml]      face.py runs it on each face that it writes"""
import math, re, sys
import xml.etree.ElementTree as ET

DEEP = ('Condition', 'Compare', 'Default', 'ListConfiguration', 'ListOption', 'BooleanConfiguration', 'BooleanOption')
num = lambda v: f'{v:.3f}'.rstrip('0').rstrip('.') or '0'


def shift(e, dx, dy):
    """all that stands directly in a field moves by dx, dy; what moves by itself (an x of its own each moment) gets a group round it"""
    for i, c in enumerate(list(e)):
        if c.tag in DEEP: shift(c, dx, dy)
        elif c.tag == 'Group' or c.tag.startswith('Part'):
            if any(k.tag == 'Transform' and k.get('target') in ('x', 'y') for k in c):
                g = ET.Element('Group', name='at', x=num(dx), y=num(dy), width='480', height='480'); e.remove(c); g.append(c); e.insert(i, g)
            else: c.set('x', num(float(c.get('x', 0)) + dx)); c.set('y', num(float(c.get('y', 0)) + dy))


def arc(b):
    """the box round a bow"""
    g = lambda k: float(b.get(k)); R, t = g('width') / 2, g('thickness'); a0, a1 = g('startAngle'), g('endAngle')
    A = [a0, a1] + [q for q in range(-720, 1081, 90) if a0 < q < a1]; P = [(g('centerX') + r * math.sin(math.radians(a)), g('centerY') - r * math.cos(math.radians(a))) for a in A for r in (R, R - t)]
    xs, ys = zip(*P); return math.floor(min(xs)), math.floor(min(ys)), math.ceil(max(xs)), math.ceil(max(ys))


def one(m):
    s = ET.fromstring(m.group(0)); b = next((c for c in s if c.tag.startswith('Bounding')), None)
    if b is None: return m.group(0)
    w, h = float(s.get('width')), float(s.get('height'))
    if b.tag == 'BoundingArc': x0, y0, x1, y1 = arc(b)
    else: x0, y0 = float(b.get('x')), float(b.get('y')); x1, y1 = x0 + float(b.get('width')), y0 + float(b.get('height'))
    if (x0, y0, x1, y1) == (0, 0, w, h): return m.group(0)
    if any(float(s.get(k, 0)) for k in ('angle',)): raise SystemExit('tight: a turned field')
    s.set('x', num(float(s.get('x')) + x0)); s.set('y', num(float(s.get('y')) + y0)); s.set('width', num(x1 - x0)); s.set('height', num(y1 - y0))
    if b.tag == 'BoundingArc': b.set('centerX', num(float(b.get('centerX')) - x0)); b.set('centerY', num(float(b.get('centerY')) - y0))
    else: b.set('x', '0'); b.set('y', '0')
    for c in s:
        if c.tag == 'Complication': shift(c, -x0, -y0)
    return ET.tostring(s, encoding='unicode', short_empty_elements=True)


def tight(xml): return re.sub(r'<ComplicationSlot\b.*?</ComplicationSlot>', one, xml, flags=re.S)


if __name__ == '__main__':
    t = open(sys.argv[1], encoding='utf-8').read(); o = tight(t); open(sys.argv[2] if len(sys.argv) > 2 else sys.argv[1], 'w', encoding='utf-8', newline='\n').write(o); print('changed' if o != t else 'same')
