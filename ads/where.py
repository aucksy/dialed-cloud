"""ads.where: the ONE time table of "Where are you today?" for pictures, words and sound. Seconds, pictures a second, units (1 = the radius of a dial)."""
import math
FPS, N, W, H = 30, 990, 1080, 1920
FACES = ('SeaWindow', 'Observatory', 'Lido', 'WinterGarden', 'Lighthouse', 'Cupola', 'Saturn'); SEA, SUN, POOL, GARDEN, ISLAND, SPACE, DESK = range(7)
GO = (4.0, 7.4, 10.8, 14.2, 17.6, 21.0); MOVE, GAP = 1.8, 24.                # the moves from window to window: start, seconds, way
BACK = (24.7, 26.6)                                                          # the camera comes back from the last one
LIGHT = 25.35                                                                # the office light goes on
MID, FAR, NEAR, FOC = 1050, 12.3, 3.45, 4140.                                # the line in the picture where every watch stands; how far away we stand; where the ring has left the picture; the lens
IRIS = (.10, .41)                                                            # the window opens: part of the move
PLACE = ('By the sea.', 'In the sun.', 'In the pool.', 'In the garden.', 'On an island.', 'In space.', 'Near Saturn.')
T = dict(ask=(-.5, 2.25), places=[(2.55, 4.1)] + [(g + 1.42, h + .12) for g, h in zip(GO, GO[1:] + (BACK[0],))], work=(26.5, 29.85), sort=(28.2, 29.85), name=30.0)


def clip(x): return min(1., max(0., x))
def ease(x): x = clip(x); return x * x * (3 - 2 * x)
def soft(x): x = clip(x); return x ** 3 * (x * (6 * x - 15) + 10)


def way(t):
    """how far the camera has come: a slow drift, and one long soft step for each window"""
    return .16 * min(t, BACK[0]) + GAP * sum(soft((t - g) / MOVE) for g in GO)
REST = [.16 * (g + MOVE) + GAP * (k + 1) for k, g in enumerate(GO)]; REST = [0.] + REST
def dist(k, t): """from the eye to watch k"""; return FAR - (way(t) - REST[k])


def iris(k, t):
    """how far the window of watch k is open, 0 .. 1 of its dial"""
    if k >= len(GO): return 0.
    return ease(((t - GO[k]) / MOVE - IRIS[0]) / (IRIS[1] - IRIS[0])) ** 1.25


def seen(t):
    """the places that are in the picture, the near one first"""
    k = next((k for k in range(7) if dist(k, t) > NEAR), 6); return [k, k + 1] if iris(k, t) > 0 else [k]


def back(t): return soft((t - BACK[0]) / (BACK[1] - BACK[0]))
def eye(k, t):
    """eye and target beside watch k (x right, y up, z to us), and the lens in dots"""
    if k < 6: return (0., 0., dist(k, t)), (0., 0., 0.), FOC
    b = back(t); d = dist(6, t) * (1 - b) + 8.1 * b; a, h = .30 * b, .17 * b; px = (FOC / dist(6, t)) ** (1 - b) * 186. ** b
    return (d * math.sin(a) * math.cos(h), d * math.sin(h), d * math.cos(a) * math.cos(h)), (0., 0., 0.), px * d


def light(t): """the office light: a tube that needs a moment"""; u = t - LIGHT; return 0. if u < 0 else min(1., .25 + 0.75 * ease((u - .10) / .75))
def tilt(t): return 7 * math.sin(2 * math.pi * t / 9.)
def turn(k, t): """the watch itself turns a very little: steel and glass live"""; return (.020 * math.sin(t * 1.1 + k), .060 * math.sin(t * .8 + 1.3 * k))
def clock(t): s = 15 + t; return f'10:08:{s:06.3f}'
