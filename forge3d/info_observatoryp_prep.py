"""OBSERVATORY, taken apart: the same stone and sky as info_observatory2_prep.py (better colours for three looks stand here).   python info_observatoryp_prep.py <look> <folder>"""
import os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'info_observatory2_prep.py'), encoding='utf8').read()
def _r(a, b):
    global _s; assert _s.count(a) == 1, a; _s = _s.replace(a, b)
_r("('#eef1f4', '#a4afbd', ('#a9b6c6', '#b6c2d0', '#9cabbd', '#c4ced9'), '#5f7590')", "('#f8f6f1', '#a9b3c2', ('#e6dfd2', '#ebe5d9', '#dfd7c8', '#c3d3e6'), '#3f6fae')")      # limestone and blue glaze
_r("('#efeaf0', '#aba2b4', ('#b7a3bd', '#c4b2c9', '#a994b0', '#d0c1d4'), '#7a5f8c')", "('#f7eee9', '#b8a0a8', ('#dcb2c2', '#e4bfcc', '#d3a5b8', '#ecc9cf'), '#b0704a')")      # rose stone in the evening
_r("cob = c1[", "cob = (c1 if look in (0, 2) else np.stack([hexa(p) for p in {1: ('#5f8fc6', '#7ba6d6', '#4a7ab4', '#a3c1e2'), 3: ('#a8708f', '#b98099', '#965f80', '#c795a6')}[look]]))[")
_r("'#24589c', '#2a8a96', '#3a66ac'", "'#1a5aa8', '#2a8a96', '#5552a6'"); _r("'#86b4e0', '#9adad0', '#a4bce8'", "'#74b6ea', '#9adad0', '#f2a6b6'")
exec(compile(_s, 'info_observatory2_prep.py', 'exec'), globals())
