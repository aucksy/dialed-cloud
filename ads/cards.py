"""ads.cards: words on the still pictures of the posts, and the covers of the films. python ads/cards.py frames/ out/"""
import os, sys
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots, words as T

COVER = {'chrono-1': ('Chronographs', 'Small dials that know your day.'), 'tailor-1': ('The Tailor', 'Fine suit cloth. Hands of metal.'), 'orb-1': ('Orb', 'The whole watch is one round thing.'),
         'wrist-1': ('Turn Your Wrist', 'They move when your hand moves.'), 'classic-1': ('The Classics', 'Metal, water and moving hands.')}
FACE = {'chrono-2': ('Regatta', 'Five lamps are your battery.'), 'chrono-3': ('Openwork', 'There is no dial, only the machine.'), 'chrono-4': ('Spiral', 'Time one kilometre, and read your speed.'), 'chrono-5': ('Rally', 'Your battery is the fuel.'),
        'tailor-2': ('Houndstooth', 'A small stone runs round the time, once a minute.'), 'tailor-3': ('Tweed', 'Four leather buttons hold the day.'), 'tailor-4': ('Glen Check', 'The button turns, once a minute.'), 'tailor-5': ('Chalk Stripe', 'The time is sewn onto the stripes.'),
        'orb-2': ('Iris', 'Tip your wrist, and the eye looks that way.'), 'orb-3': ('Bubble', 'The colours swim with your hand.'), 'orb-4': ('Giant', 'Tip your wrist, and you move its sun.'), 'orb-5': ('Plasma', 'Tilt your hand, and you lead the storm.'),
        'wrist-2': ('Canyon', 'Turn your wrist, and look deep into the valley.'), 'wrist-3': ('Whale', 'A whale and her child swim round under the ice.'), 'wrist-4': ('Harbour', 'One side is day. The other side is night.'), 'wrist-5': ('Fluff', 'Tip your wrist, and its eyes roll that way.'),
        'classic-2': ('Soleil', 'Tip it, and the light runs round the metal.'), 'classic-3': ('Abyss', 'In the evening, the hands begin to glow.'), 'classic-4': ('Selene', 'It shows tonight\u2019s real moon.'), 'classic-5': ('Sextant', 'The small needle on top is your battery.')}


FACE.update({k + '-a': v[:2] for k, v in shots.DAILY.items()})          # one face each day: only its first picture has words


def rule(img, y, w=37, h=2):
    x = img.shape[1] // 2
    img[y:y + h, x - w:x + w] = np.array(T.GOLD, np.float32) * .92


def foot(img, y=None):
    W, H = img.shape[1], img.shape[0]
    T.line(img, 'DIALED', W / 2 + 5, y or H - 90, 'mark', 33, .30, T.IVORY)


def post(img, n):
    W, H = img.shape[1], img.shape[0]
    if n not in COVER and n not in FACE: return
    cover = n in COVER
    head, line = COVER.get(n) or FACE[n]
    T.shade(img, 40, 430, .93)
    T.shade(img, H, H - 250, .86)
    if cover:
        T.line(img, head, W / 2, 170, 'head', 112, .0, T.IVORY)
        rule(img, 212)
        T.line(img, line, W / 2, 272, 'text', 37, .02, T.IVORY, alpha=.92)
    else:
        T.line(img, head, W / 2, 150, 'head', 82, .004, T.IVORY)
        T.line(img, line, W / 2, 212, 'text', 34, .02, T.IVORY, alpha=.88)
    foot(img)


def film(img, lines):
    """The cover of a film, 1080 x 1920. The page shows its middle, 1080 x 1440, so all words stand in there."""
    T.shade(img, 240, 760, .93); T.shade(img, 1680, 1490, .82); img[:240] *= .07; img[1680:] *= .18
    for i, s in enumerate(lines):
        T.line(img, s, 540, 410 + i * 118 - (len(lines) - 1) * 10, 'head', 108 if len(lines) == 1 else 98, .0, T.IVORY)
    foot(img, 1624)


FILMS = {'sides': (290, ('One watch.', 'Every side of you.')), 'near': (62, ('It turns. It glows.',))}

if __name__ == '__main__':
    src, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)

    def do(p, n, fn, W, H):
        if not os.path.exists(p): return
        im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
        if im.shape[1] != W: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
        im = T.bloom(im.astype(np.float32), .10, max(W, H)); fn(im)
        cv2.imwrite(os.path.join(out, n + '.jpg'), cv2.cvtColor(np.clip(T.grain(im, 3, 1.4) + .5, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 96]); print(n, W, H)
    import kits; kits.cards(src, out)
    import popkit; popkit.cards(src, out)
    for n, (_, W, H) in shots.STILLS.items():
        if not n.startswith('kit-'): do(os.path.join(src, n + '.png'), n, lambda im: post(im, n), W, H)
    for r, (f, lines) in FILMS.items(): do(os.path.join(src, f'{r}-{f:04d}.png'), 'cover-' + r, lambda im: film(im, lines), 1080, 1920)
