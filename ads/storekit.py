"""The pictures of the store page of 30 December 2026: where the watch, the phone and the lamps stand. Blender draws them in the cloud.
This file is copied to ads/storekit.py of the film branch (ads/store in aucksy/dialed-cloud); docs/store/make30.py then writes the words. Words: docs/store/words.md.
Phone in 3D: its screen is a real picture of the app (ScreensTest.store), ads/phone/<file>.png."""
import shots, story, kits
import pop as P
from pop import SILVER, WARM, DARK
from shots import base, hexc, mix, GRAPHITE, STEEL, GOLD

T = '10:08:36'
WARMGOLD = dict(color=(.95, .70, .38), rough=.08, side=.20)


def room(face, conf, wall, strap, metal, size=1600, tilt=12, watch=None, cam=None, tint=.35, sun=1.9, air=.52, **kw):
    """A bright room of one colour with a hard sun (ads/pop.py). cam: dist, shift, az, el, roll, at."""
    st = P.scene([(0, face, conf, wall, strap, metal)], 20, size)
    w = dict(at=(0, 0, 0), yaw=0, pitch=-2, roll=0, about=(0, 0, -.2)); w.update(watch or {})
    st['watch'] = st['disc'] = w; st['move'] = None; st['dial'].update(tilt=tilt, time=T)
    st['tint'] = mix((1, 1, 1), hexc(wall), tint); st['sun'], st['air'] = sun, air
    st['cam'] = {**st['cam'], **(cam or {})}
    st.update(kw)
    return st


def phone1(both):
    """Black and gold: the wall of all faces on the phone, and one of them as a watch."""
    st = base(dial=dict(face='GT', conf={'tone': 0}, time=T, tilt=14, date='2026-06-17'), size=1600, case=STEEL, strap=(.10, .045, .020), halo=(hexc('#b07a30'), 1.25), wall=(5.5, 1.3),
              cam=dict(az=0, el=2, dist=11.4, at=(0, -1.35, 0), focus=(0, -1.0, .5), blur=.03, shift=(0, -.10)), room=.16, slope=1,
              key=((-5.2, 2.4, 4.2), (0, -1, 0), (2.2, 8.0), (1.0, .90, .76), 6.5), rim=((5.2, 0, 2.2), (0, -1, 0), (1.6, 8.0), (1.0, .84, .62), 6.0),
              top=((0, 6.2, 2.6), (0, .6, 0), (6.0, 1.6), (1, .95, .88), 4.0), low=((.6, -7.0, 2.5), (0, -2, 0), (6.5, 1.8), (1.0, .88, .70), 2.0))
    if both:
        st['phone'] = dict(file='wall-gt', at=(-.42, 0, -.9), yaw=13, pitch=0, roll=2.5, about=(0, -1.43, 0), glow=1.12)
        st['watch'] = st['disc'] = dict(at=(1.12, -3.35, 1.1), yaw=-13, pitch=-4, roll=-9, about=(0, 0, 0))
    else:
        st['phone'] = dict(file='wall-gt', at=(0, 0, 0), yaw=-14, pitch=-4, roll=-3, about=(0, -1.43, 0), glow=1.12); st['dial'], st['watch'] = None, False
        st['cam'].update(dist=10.6)
    return st


def phone5():
    """Sky: the colours of one face on the phone, and the same colour on the watch."""
    st = room('GT', {'tone': 3}, '#8ec9f2', '#1c3f78', SILVER, cam=dict(dist=11.2, el=2, at=(0, -1.35, 0), focus=(0, -1.2, .4), shift=(0, -.10), blur=.02))
    st['phone'] = dict(file='studio-gt-3', at=(.40, 0, -.55), yaw=-13, pitch=0, roll=-2.5, about=(0, -1.43, 0), glow=1.10)
    st['watch'] = st['disc'] = dict(at=(-1.05, -3.45, 1.15), yaw=14, pitch=-4, roll=9, about=(0, 0, 0))
    return st


def night():
    n = 'store-night'
    story.GIVEN[n] = {'name': n, 'length': 1, 'style': 2, 'clock': '10:08:36', 'date': '2026-06-17', 'shots': [{'from': 0, 'to': 1, 'face': 'NightWatch', 'night': True, 'case': 'steel', 'strap': 'night', 'edge': 1.5, 'lume': 1, 'haze': 1.3, 'near': .9, 'rest': .55,
                      'night_halo': .30, 'wall': .8, 'cam': {'az': -20, 'el': 13, 'dist': 5.0, 'x': .1, 'y': .02, 'sx': -.05, 'sy': .10, 'roll': 5, 'blur': .035}}]}
    st = story.scene(n, 0); st['glow'] *= 1.25
    return st


S = {'store-1a': (lambda: phone1(True), 1080, 1920), 'store-1b': (lambda: phone1(False), 1080, 1920),
     'store-2': (lambda: room('Sunray', {}, '#0c6a4a', '#07412d', WARMGOLD, 2000, tilt=-18, watch=dict(yaw=15, pitch=-6, roll=-7), cam=dict(dist=5.15, el=6, shift=(-.10, -.20), blur=.02)), 1080, 1920),
     'store-3': (lambda: room('Kaleido', {}, '#a3123f', '#7c0c2e', WARMGOLD, 1600, tilt=16, watch=dict(yaw=-12, pitch=5, roll=10), cam=dict(dist=6.35, el=-3, shift=(0, .155))), 1080, 1920),
     'store-4': (lambda: room('Swirl', {}, '#c9b6fb', '#a78df0', SILVER, 1600, tilt=0, watch=dict(yaw=11, pitch=-5, roll=-6), cam=dict(dist=6.6, el=5, shift=(0, -.15))), 1080, 1920),
     'store-5': (phone5, 1080, 1920), 'store-6': (night, 1080, 1920),
     'store-7': (lambda: room('BlackTie', {}, '#ead9bd', '#8a5226', WARMGOLD, 1800, tilt=14, watch=dict(yaw=-13, pitch=-3, roll=5), cam=dict(dist=5.75, el=5, shift=(.09, -.16))), 1080, 1920),
     'store-8': (lambda: room('Canyon', {'look': 3}, '#f07a1f', '#b84a0c', DARK, 1800, tilt=32, watch=dict(yaw=-24, pitch=4, roll=-8), cam=dict(dist=6.0, el=-2, shift=(0, .13))), 1080, 1920)}
# the wide picture: five rooms side by side
for n, (face, conf, wall, strap, metal, yaw) in enumerate((('Sunray', {}, '#0c6a4a', '#07412d', WARMGOLD, 11), ('Kaleido', {}, '#a3123f', '#7c0c2e', WARMGOLD, -10), ('GT', {'tone': 3}, '#8ec9f2', '#1c3f78', SILVER, 10), ('Canyon', {'look': 3}, '#f07a1f', '#b84a0c', DARK, -11), ('BlackTie', {}, '#ead9bd', '#8a5226', WARMGOLD, 10)), 1):
    S[f'store-b{n}'] = (lambda a=(face, conf, wall, strap, metal), y=yaw: room(*a, 1200, tilt=-y, watch=dict(yaw=y, pitch=-3), cam=dict(dist=7.0, el=4, shift=(0, 0))), 440, 1000)


def stills(): return {k: (f(), w, h) for k, (f, w, h) in S.items()}
