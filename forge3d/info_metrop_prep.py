"""the enamel of METRO for info_metrop.py: the same as for info_metro.py"""
import os
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'info_metro_prep.py'), encoding='utf8').read().replace('#142238', '#12306e'), 'info_metro_prep.py', 'exec'), globals())
