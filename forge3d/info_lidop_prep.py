"""LIDO, taken apart: the same pictures as info_lido_prep.py, but the floor has no figures (the watch writes them) and three looks have better colours.   python info_lidop_prep.py <look> <folder>"""
import os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'info_lido_prep.py'), encoding='utf8').read()
def _r(a, b):
    global _s; assert _s.count(a) == 1, a; _s = _s.replace(a, b)
_r("stone=('#6e6468', '#b3a7a8', '#ddd2cf')", "stone=('#8d7672', '#d2bdb4', '#f2e6df')")
_r("stone=('#5e6670', '#a3abb4', '#d5dade')", "stone=('#7c838b', '#c2c8cd', '#eef1f2')")
_r("dict(deep='#0f2a1c', mid='#2f7a4c', near='#c4e89a', lamp='#ffe6a0', fig='#fff6dc', stone=('#4c4a44', '#86827a', '#b9b4a8'))", "dict(deep='#1a0c05', mid='#a05c22', near='#ffcb84', lamp='#ffe8b8', fig='#fff4dc', stone=('#26262a', '#4e4e54', '#7c7c82'))")
_i, _j = _s.index("for v in ('1008', '1009'):"), _s.index("Image.fromarray((np.clip(.35 + .8 * L")
_s = _s[:_i] + "save(fl, out, 'floor_old.png'); save(fl, out, 'floor_new.png')\n" + _s[_j:]
exec(compile(_s, 'info_lido_prep.py', 'exec'), globals())
