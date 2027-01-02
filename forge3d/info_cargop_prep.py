"""prints for CARGO, taken apart: the same as info_cargo2_prep.py.   python info_cargop_prep.py <look> <folder>"""
import os
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'info_cargo2_prep.py'), encoding='utf8').read(), 'info_cargo2_prep.py', 'exec'), globals())
