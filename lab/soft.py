"""Makes everything that follows the hand glide.

A watch reads the hand 15 times a second, with the small shake of each hand in it, and a bare [ACCELEROMETER_ANGLE_X] puts all of that on the dial.
So each face gets one leader for each direction: a tiny part, the colour of the background, that turns to where the hand is and WALKS there.
Everything else reads the leader ([REFERENCE.handX]) and not the hand. One walk makes the whole face soft, also pictures that take turns by alpha.

  soft.py <FaceDir> ...    changes faces that are written already. Face.write() does the same for new ones. Safe to run twice.
"""
import os, re, sys

REST = 1.5  # [HAND_SLOW_Y]: a second leader that comes after in one and a half seconds. The hand minus this one = the turn that is going on now.
SECS = 0.2   # Films of the test watch (tilt.py, 29 Dec 2026), how uneven the speed is in dots a picture: bare 18, one leader 4.3, two in a row 3.
# But the format says that a leader must not read another leader, two are later behind the hand, and more than 0.2 is not more even.


def leader(axis, n=None, secs=SECS):
    n = n or f'hand{axis}'
    return (f'<Group name="{n}" x="239" y="239" width="2" height="2" pivotX="0.5" pivotY="0.5"><Transform target="angle" value="[ACCELEROMETER_ANGLE_{axis}]">'
            f'<Animation duration="{secs:g}" interpolation="LINEAR"/></Transform><Reference name="{n}" source="angle" defaultValue="0"/>'
            f'<PartDraw x="0" y="0" width="2" height="2"><Rectangle x="0" y="0" width="2" height="2"><Fill color="#ff000000"/></Rectangle></PartDraw></Group>')


def soft(xml):
    axes = [a for a in 'XY' if f'[ACCELEROMETER_ANGLE_{a}]' in xml]
    if not axes or '[REFERENCE.hand' in xml:
        return xml
    for a in axes:
        xml = xml.replace(f'[ACCELEROMETER_ANGLE_{a}]', f'[REFERENCE.hand{a}]')
    slow = [leader('Y', 'restY', REST)] if '[HAND_SLOW_Y]' in xml else []
    xml = xml.replace('[HAND_SLOW_Y]', '[REFERENCE.restY]')
    if '[ACCELEROMETER' in xml or '[HAND_' in xml:
        raise SystemExit('a face reads the hand in a way that soft.py does not know')
    return re.sub(r'<Scene\b[^>]*>', lambda m: m[0] + ''.join([leader(a) for a in axes] + slow), xml, count=1)


if __name__ == '__main__':
    for d in sys.argv[1:]:
        p = os.path.join(d, 'app/src/main/res/raw/watchface.xml')
        old = open(p, encoding='utf-8', newline='').read()
        new = soft(old)
        if new != old:
            open(p, 'w', encoding='utf-8', newline='').write(new)
        print(d, 'soft now' if new != old else 'nothing to do')
