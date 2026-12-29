"""Makes everything that follows the hand glide.

A watch reads the hand 15 times a second, with the small shake of each hand in it, and a bare [ACCELEROMETER_ANGLE_X] puts all of that on the dial.
So each face gets one leader for each direction: a tiny part, the colour of the background, that turns to where the hand is and WALKS there.
Everything else reads the leader ([REFERENCE.handX]) and not the hand. One walk makes the whole face soft, also pictures that take turns by alpha.

  soft.py <FaceDir> ...    changes faces that are written already. Face.write() does the same for new ones. Safe to run twice.
"""
import os, re, sys

SECS = 0.15  # chosen with films of the test watch, see tilt.py


def leader(axis):
    """Two in a row: the first walks to the hand, the second walks after the first. That takes the corners out of the move."""
    def one(name, value):
        return (f'<Group name="{name}" x="239" y="239" width="2" height="2" pivotX="0.5" pivotY="0.5"><Transform target="angle" value="{value}">'
                f'<Animation duration="{SECS:g}" interpolation="LINEAR"/></Transform><Reference name="{name}" source="angle" defaultValue="0"/>'
                f'<PartDraw x="0" y="0" width="2" height="2"><Rectangle x="0" y="0" width="2" height="2"><Fill color="#ff000000"/></Rectangle></PartDraw></Group>')
    return one(f'near{axis}', f'[ACCELEROMETER_ANGLE_{axis}]') + one(f'hand{axis}', f'[REFERENCE.near{axis}]')


def soft(xml):
    axes = [a for a in 'XY' if f'[ACCELEROMETER_ANGLE_{a}]' in xml]
    if not axes or '[REFERENCE.hand' in xml:
        return xml
    for a in axes:
        xml = xml.replace(f'[ACCELEROMETER_ANGLE_{a}]', f'[REFERENCE.hand{a}]')
    if '[ACCELEROMETER' in xml:
        raise SystemExit('a face reads the hand in a way that soft.py does not know')
    return re.sub(r'<Scene\b[^>]*>', lambda m: m[0] + ''.join(map(leader, axes)), xml, count=1)


if __name__ == '__main__':
    for d in sys.argv[1:]:
        p = os.path.join(d, 'app/src/main/res/raw/watchface.xml')
        old = open(p, encoding='utf-8', newline='').read()
        new = soft(old)
        if new != old:
            open(p, 'w', encoding='utf-8', newline='').write(new)
        print(d, 'soft now' if new != old else 'nothing to do')
