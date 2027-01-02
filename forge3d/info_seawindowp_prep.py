"""SEA WINDOW, taken apart: the same prints as info_shutter_prep.py, but the tiles are bare (the watch writes on them), and the far view goes straight into the folder `out`: view00 whole, then only the sea, 20 moments of a loop of 6 seconds (60 / 6 is even).   python info_seawindowp_prep.py <look> <folder>"""
import os
os.environ['SEA'] = os.environ.get('SEA', '20')
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'info_shutter_prep.py'), encoding='utf8').read()
def _r(a, b):
    global _s; assert _s.count(a) == 1, a; _s = _s.replace(a, b)
_r("for p in SG[s]], key", "for p in SG[s][:0]], key")
_r("d.text(P(0, -10.6), t, font=fo", "d.text(P(0, -10.6), ' ', font=fo")
_r("TT = 4.8", "TT = 6.")
_r("save(srgb(o), f'view{j:02d}.png', out)", "os.makedirs('out', exist_ok=True); save(srgb(o), f'view{j:02d}.png', out) if j == 0 else None; save(srgb(o) if j == 0 else srgb(o)[low[0] - 6:], f'view{j:02d}.png', 'out')")
_r("('#dfe6ea', '#2f4f7a', '#6a5a4c', '#20407a'", "('#f1f2f1', '#5c9bcb', '#7a6a5a', '#1f4c9a'")      # an island in the Aegean: white lime, sky-blue wood
exec(compile(_s, 'info_shutter_prep.py', 'exec'), globals())
