"""The leather of Paddock in four colours.   python info_paddockp_prep.py <look> <folder>"""
import os
_h = os.path.dirname(os.path.abspath(__file__)); _s = open(os.path.join(_h, 'info_paddock2_prep.py'), encoding='utf8').read()
for a, b in (("('#7a4526', '#f2efe6')", "('#1c2f57', '#f2efe6')"), ("('#23262b', '#ffc21a')", "('#22252a', '#ffc21a')"), ("('#1f4a38', '#e9e2cf')", "('#1c4a37', '#efe8d6')")): assert _s.count(a) == 1, a; _s = _s.replace(a, b)
exec(compile(_s, 'info_paddock2_prep.py', 'exec'))
