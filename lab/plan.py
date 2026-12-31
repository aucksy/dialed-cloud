"""plan.py key ... [-- old key ...]: writes lab/tour.txt: each new face in its 4 looks (three tilts, four times, always-on once), each old face once awake and once at rest."""
import os
import sys

keys = sys.argv[1:]
new, old = (keys[:keys.index('--')], keys[keys.index('--') + 1:]) if '--' in keys else (keys, [])
folder = lambda k: next(d for d in os.listdir('.') if d.lower() == 'lucent-' + k)
rows = ['# name | FaceDir | overrides | options'] + [f'warm-{c}{n} | Zz-Probe | | aod=0' for c in 'ab' for n in range(10)]
rows += [f'{k}-0 | {folder(k)} | | tilt=0:7:7 batt=100 wait=11' for k in new + old]
rows += [f'{k}-1 | {folder(k)} | look=1 | tilt=4:6:6 time=22:47:20 batt=30 wait=11 aod=0' for k in new]
rows += [f'{k}-2 | {folder(k)} | look=2 | tilt=-4:6:6 time=07:36:50 batt=64 wait=11 aod=0' for k in new]
rows += [f'{k}-3 | {folder(k)} | look=3 | tilt=0:9:3 time=12:51:30 batt=64 wait=11 aod=0' for k in new]
open('lab/tour.txt', 'w', newline='\n').write('\n'.join(rows) + '\n')
print(len(rows) - 1, 'photos')
