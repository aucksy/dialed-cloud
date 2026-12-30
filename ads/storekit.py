"""The pictures of the store page of 30 December 2026: where the watch, the phone and the lamps stand. Blender draws them in the cloud.
This file is copied to ads/storekit.py of the film branch (ads/store in aucksy/dialed-cloud); docs/store/make30.py then writes the words. Words: docs/store/words.md.
Phone in 3D: its screen is a real picture of the app (ScreensTest.store), ads/phone/<file>.png."""
import shots, story, kits
import pop as P
from pop import SILVER, WARM, DARK
from shots import base, hexc, mix, GRAPHITE, STEEL, GOLD

T = '10:08:36'
WARMGOLD = dict(color=(.95, .70, .38), rough=.08, side=.20)


def room(face, conf, wall, strap, metal, size=1600, tilt=12, watch=None, cam=None, tint=.14, sun=1.9, air=.52, **kw):
    """A bright room of one colour with a hard sun (ads/pop.py). cam: dist, shift, az, el, roll, at."""
    st = P.scene([(0, face, conf, wall, strap, metal)], 20, size)
    w = dict(at=(0, 0, 0), yaw=0, pitch=-2, roll=0, about=(0, 0, -.2)); w.update(watch or {})
    st['watch'] = st['disc'] = w; st['move'] = None; st['dial'].update(tilt=tilt, time=T)
    st['tint'] = mix((1, 1, 1), hexc(wall), tint); st['sun'], st['air'] = sun, air
    st['cam'] = {**st['cam'], **(cam or {})}
    st.update(kw)
    return st


def phone1(face='Soleil', file='wall'):
    """Black and gold: the wall of all faces on the phone, and the face in its middle as a watch."""
    return base(dial=dict(face=face, conf={}, time=T, tilt=14, date='2026-06-17'), size=1600, case=GOLD, strap=(.016, .014, .013), halo=(hexc('#e08a1c'), 1.0), wall=(5.5, .62),
                cam=dict(az=0, el=2, dist=12.0, at=(0, -1.35, 0), focus=(0, -1.6, .5), blur=.03, shift=(0, -.228)), room=.15, slope=1,
                phone=dict(file=file, at=(-.50, 0, -.9), yaw=14, pitch=0, roll=3, about=(0, -1.43, 0), glow=1.22), watch=(w := dict(at=(1.08, -3.12, 1.15), yaw=-15, pitch=-4, roll=-15, about=(0, 0, 0))), disc=w,
                key=((-5.2, 2.4, 4.2), (0, -1, 0), (2.4, 8.0), (1.0, .92, .80), 9.0), rim=((5.2, 0, 2.2), (0, -1, 0), (1.6, 8.0), (1.0, .84, .62), 9.0),
                top=((0, 6.2, 2.6), (0, .6, 0), (6.0, 1.6), (1, .95, .88), 6.0), low=((.6, -7.0, 2.5), (0, -2, 0), (6.5, 1.8), (1.0, .88, .70), 3.0))


def phone5():
    """Sky: the colours of one face on the phone, and the same colour on the watch."""
    st = room('GT', {'tone': 3}, '#8ec9f2', '#1c3f78', SILVER, cam=dict(dist=12.4, el=2, at=(0, -1.35, 0), focus=(0, -1.6, .4), shift=(0, -.20), blur=.02))
    st['phone'] = dict(file='studio-gt-3', at=(.52, 0, -.75), yaw=-13, pitch=0, roll=-2.5, about=(0, -1.43, 0), glow=1.10)
    st['watch'] = st['disc'] = dict(at=(-1.20, -3.42, 1.15), yaw=15, pitch=-4, roll=15, about=(0, 0, 0))
    return st


def night():
    n = 'store-night'
    story.GIVEN[n] = {'name': n, 'length': 1, 'style': 2, 'clock': '10:08:36', 'date': '2026-06-17', 'shots': [{'from': 0, 'to': 1, 'face': 'NightWatch', 'night': True, 'case': 'steel', 'strap': 'night', 'edge': 2.4, 'lume': 1, 'haze': 1.3, 'near': .9, 'rest': .55,
                      'night_halo': .48, 'wall': .8, 'cam': {'az': -20, 'el': 13, 'dist': 5.0, 'x': .1, 'y': .02, 'sx': -.05, 'sy': .10, 'roll': 5, 'blur': .035}}]}
    st = story.scene(n, 0); st['glow'] *= 1.25
    return st


S = {'store-1': (phone1, 1080, 1920),
     'store-2': (lambda: room('Sunray', {}, '#0c6a4a', '#07412d', WARMGOLD, 2000, tilt=-18, watch=dict(yaw=15, pitch=-6, roll=-7), cam=dict(dist=5.15, el=6, shift=(-.10, -.20), blur=.02)), 1080, 1920),
     'store-3': (lambda: room('Kaleido', {}, '#a3123f', '#7c0c2e', WARMGOLD, 1600, tilt=16, watch=dict(yaw=-12, pitch=5, roll=10), cam=dict(dist=6.35, el=-3, shift=(0, .155))), 1080, 1920),
     'store-4': (lambda: room('Aloft', {'look': 2}, '#c9b6fb', '#a78df0', SILVER, 2000, tilt=10, watch=dict(yaw=11, pitch=-5, roll=-6), cam=dict(dist=6.2, el=5, shift=(0, -.155))), 1080, 1920),
     'store-5': (phone5, 1080, 1920), 'store-6': (night, 1080, 1920),
     'store-7': (lambda: room('BlackTie', {}, '#efe1c8', '#c08c58', WARMGOLD, 1800, tilt=14, watch=dict(yaw=-13, pitch=-3, roll=5), cam=dict(dist=5.75, el=5, shift=(.055, -.16))), 1080, 1920),
     'store-8': (lambda: room('Tourbillon', {'tone': 1}, '#f07a1f', '#b84a0c', WARMGOLD, 2000, tilt=16, watch=dict(yaw=-13, pitch=4, roll=-7), cam=dict(dist=5.5, el=-2, shift=(0, .12))), 1080, 1920),
     # a second picture for "Look deep inside", if the owner likes the lens more
     'store-8a': (lambda: room('Aperture', {'look': 0}, '#f07a1f', '#b84a0c', DARK, 2000, tilt=16, watch=dict(yaw=-13, pitch=4, roll=-5), cam=dict(dist=5.5, el=-2, shift=(0, .12))), 1080, 1920)}
# the wide picture: five rooms side by side
for n, (face, conf, wall, strap, metal, yaw) in enumerate((('Sunray', {}, '#0c6a4a', '#07412d', WARMGOLD, 11), ('Kaleido', {}, '#a3123f', '#7c0c2e', WARMGOLD, -10), ('GT', {'tone': 3}, '#8ec9f2', '#1c3f78', SILVER, 10), ('Canyon', {'look': 3}, '#f07a1f', '#b84a0c', DARK, -11), ('Tweed', {'look': 0}, '#efe1c8', '#6e4023', WARMGOLD, 10), ('Tweed', {'look': 0}, '#efe1c8', '#94592f', WARMGOLD, 10)), 1):
    S[f'store-b{n}'] = (lambda a=(face, conf, wall, strap, metal), y=yaw: room(*a, 1200, tilt=-y, watch=dict(yaw=y, pitch=-3), cam=dict(dist=6.05, el=4, shift=(0, 0))), 440, 1000)


def stills(): return {k: (f(), w, h) for k, (f, w, h) in S.items()}
