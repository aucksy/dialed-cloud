"""CONTROL ROOM, taken apart for the watch: info_control.py as it is, each thing in its own part, other colours for the looks 1 to 3. Words are never taken from here (the watch writes them): `full` and `dark` only show how they glow."""
exec(compile(open(os.path.join(HERE, 'info_control.py'), encoding='utf8').read(), 'info_control.py', 'exec'), globals())
CREAM = ['#f0e6d0', '#7fb3a4', '#dd5f2c', '#5b626e'][look]
COL = [COL, dict(COL, time='#a6ffc0'), dict(COL, time='#ffe9c4'), dict(COL, time='#ffb04a')][look]
_build = build
WHERE = [('house_', 'frame'), ('mask_', 'frame'), ('frame', 'frame'), ('wall', 'wall'), ('screen_', 'screen'), ('stripe', 'stripe'), ('glass_', 'glass')]


def build():
    _build()
    for p, b in CELLS.items(): plate(f'wide_{p}', [cell(b, (11 if p == 'time' else 9.5) - 5, 20 if p == 'time' else 17)], -9.2, 3, SCREEN[p], .1, 0)      # the glass goes on under the frame, so that it can slide
    for o in col.objects:
        if o.type == 'LIGHT': continue
        n = o.name.split('|')[-1]; o.name = next((f'{p}|{n}' for s, p in WHERE if n.startswith(s) and '|' not in o.name), f'wide|{n}' if n.startswith('wide_') else f'words|{n}')


APART = dict(glow=.34, layers=dict(
    frame=dict(parts=('frame',), w=(0, -1, 1), lean=False),
    full=dict(parts=('frame', 'wall', 'screen', 'stripe', 'glass', 'words'), clear=False),
    dark=dict(parts=('frame', 'wall', 'screen', 'stripe'), clear=False),
    wide=dict(parts=('wide', 'stripe'), clear=False),
    glass=dict(parts=('glass',), clear=False, w=(0, -1, -.5, .5, 1))))
