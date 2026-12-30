"""Builds web/sprites/mini-*.png from art/mini.png: the small one who stands on the location bar.

He does the same thing as the big scene in animate.py, without the background. 8 frames, 46 x 44 pixels each.
"""
import math
from pathlib import Path
import numpy as np
from PIL import Image
import animate as A

A.W, A.H = 46, 44
A.yy, A.xx = np.mgrid[:A.H, :A.W]
from animate import (CORAL, CYAN, GREEN, INK, N, PINK, STEEL, WHITE, WOOD, WOOD2, YELLOW, Layer, bounce, heart, near, sparkle, wave)  # noqa: E402

xx, yy = A.xx, A.yy
SRC = np.asarray(Image.open(Path(__file__).parent / 'mini.png').convert('RGBA'))
SKIN = tuple(int(v) for v in SRC[17, 11, :3])
BX, BY = 11, 11
sy, sx = np.mgrid[:SRC.shape[0], :SRC.shape[1]]


def part(mask):
    p = SRC.copy()
    p[~mask] = 0
    return p


# His web-hero suit, our own design with no emblem: red with web lines, blue sides and trousers.
RED, WEB, BLUE = (232, 48, 58), (134, 18, 40), (44, 98, 220)
r_, g_, b_ = (SRC[..., k].astype(int) for k in range(3))
solid, dark = SRC[..., 3] > 0, (r_ + g_ + b_) < 150
cloth = solid & ~dark & (sy >= 19)
web = ((abs(sx - 11) + sy) % 4 == 0) | ((sx == 11) & (sy < 26))
SRC = SRC.copy()
SRC[cloth] = (*RED, 255)
SRC[cloth & (sy <= 25) & web] = (*WEB, 255)
SRC[cloth & (sy >= 26) & (sy <= 29)] = (*BLUE, 255)
SRC[cloth & (sy >= 21) & (sy <= 25) & (((sx >= 6) & (sx <= 7)) | ((sx >= 15) & (sx <= 16)))] = (*BLUE, 255)
side = (sx <= 5) | (sx >= 17)
HEAD, TORSO = part(sy <= 18), part(~side & (sy >= 19) & (sy <= 25))
ARM = {'L': part((sx <= 5) & (sy >= 20) & (sy <= 26)), 'R': part((sx >= 17) & (sy >= 20) & (sy <= 26))}
SHORTS = part(~side & (sy >= 26) & (sy <= 28))
LEG = {'L': part((sy >= 28) & (sx <= 10)), 'R': part((sy >= 28) & (sx >= 12))}


def head(look='', mouth=''):
    h = HEAD.copy()

    def r(x, y, w, n, c):
        h[y:y + n, x:x + w] = (*A.rgb(c), 255)
    r(7, 15, 1, 1, A.BLUSH), r(15, 15, 1, 1, A.BLUSH)
    for x in (6, 13):                                   # inside each lens: four wide, three tall
        if look:
            r(x, 11, 4, 3, SKIN)
        if look == 'shut':
            r(x, 13, 4, 1, INK)
        elif look == 'joy':
            r(x + 1, 11, 2, 1, INK), r(x, 12, 1, 1, INK), r(x + 3, 12, 1, 1, INK)
        elif look == 'down':
            r(x, 12, 4, 1, INK), r(x, 13, 4, 1, WHITE), r(x + 1, 13, 2, 1, INK)
        elif look:
            r(x, 11, 4, 3, WHITE), r(x + {'left': 0, 'right': 2, 'wide': 1}[look], 12 if look == 'wide' else 11, 2, 1 if look == 'wide' else 3, INK)
    if mouth == 'open':
        r(9, 15, 5, 1, SKIN), r(10, 16, 3, 2, INK), r(11, 17, 1, 1, CORAL)
    elif mouth == 'chew':
        r(9, 15, 5, 2, SKIN), r(11, 16, 2, 1, INK)
    return h


def arm(which, target, dx, dy):
    out, S = Layer(), ((17 if which == 'L' else 27) + dx, 32.4 + dy)
    vx, vy = target[0] - S[0], target[1] - S[1]
    d = max(2, min(6.3, math.hypot(vx, vy)))
    base, bend = math.atan2(vy, vx), math.acos(max(-1, min(1, (9 + d * d - 12.25) / (6 * d))))
    up = base + bend if which == 'L' else base - bend
    E, G = (S[0] + 3 * math.cos(up), S[1] + 3 * math.sin(up)), (S[0] + d * math.cos(base), S[1] + d * math.sin(base))
    fore, cuff = near(*E, *G)[0], near(*S, *E)[0]
    out.fill((fore <= 2) | (cuff <= 2.2), INK).fill(fore <= 1, RED).fill(cuff <= 1.3, RED).fill((cuff <= 1.3) & ((xx + yy) % 4 == 0), WEB)
    return out, G


def him(f, L=None, R=None, dx=0, dy=0, tilt=0, face=None, legs=(0, 0), kick=0, lower=True, arms=True, k=None):
    x, y = BX + dx, BY + dy
    if lower:
        f.put(LEG['L'], x, y - legs[0]).put(LEG['R'], x + kick, y - legs[1] - kick * .4).put(SHORTS, x, y)
    f.put(TORSO, x, y)
    over, hands = Layer(), {}
    for which, target in (('L', L), ('R', R)):
        if target:
            a, hands[which] = arm(which, target, dx, dy)
            over.put(a)
        else:
            over.put(ARM[which], x, y)
    face = (head() if face is None else face).copy()
    k = [0, 0, 1, 1, 0, 0, 1, 0][A.FRAME] if k is None else k
    if k > 0:                                            # one row shorter, chin still
        face[1:7], face[0] = face[0:6].copy(), 0
    elif k < 0:
        face = np.concatenate([face[:7], face[6:7], face[7:]])
    for row in range(face.shape[0]):                     # lean the head by sliding rows
        f.put(face[row:row + 1], x + round(tilt * (18 - row) / 18), y + row - (k < 0))
    if arms:
        f.put(over)
    return over, hands


def desk(f, c=WOOD, y=37):
    return f.box(3, y, 40, 4, c).rect(5, y + 4, 3, 7, INK).rect(38, y + 4, 3, 7, INK)


def bed(f, c, hi, lift=0):
    return f.box(3, 35 - lift, 40, 9 + lift, c).rect(4, 36 - lift, 38, 1, hi)


def pillow(f, y=17):
    return f.box(7, y, 31, 20, WHITE, '#969ebe')


def ah8(i):
    f = pillow(Layer())
    over, _ = him(f, (20, 37), (24, 37), face=head('joy' if i in (3, 4, 5) else 'down'), lower=False, arms=False)
    bed(f, CORAL, '#ffc4b8').put(over).box(19, 31, 7, 9, INK).rect(20, 32, 5, 7, [CYAN, '#8ff3ff', '#ffc4d8', CYAN][i // 2]).rect(22, 34, 1, 2, PINK)
    return heart(f, 38 + i % 2, 16 - i * 2, PINK, i > 1) if i < 7 else f


def home(i):
    b = int(i in (2, 3, 4, 5))
    f = pillow(Layer(), 18)
    him(f, dy=6, tilt=-1, face=head('shut', 'open' if b else 'chew'), lower=False, arms=False, k=b)
    n = [0, .6, 1.4, 2.2, 2.6, 2, 1.2, .6][i]
    f.oval(25 + n, 32, n, n, '#c8f0ff', '#6fb8dc')
    bed(f, '#3860be', '#9be4fa', b)
    for k in range(2):
        t = (i + k * 4) % N
        f.art(36 + t // 2, 15 - t * 2, ['XXXX', '..X.', '.X..', 'XXXX'], WHITE)
    return f


def bdome(i):
    f, idea = Layer(), i > 5
    over, hands = him(f, (18, 37), (28 + i % 3, 36 + i % 2), face=head('joy' if idea else 'shut' if i == 5 else 'down'), lower=False, arms=False)
    desk(f).box(16, 34, 13, 5, WHITE).rect(18, 36, min(i, 4) * 2, 1, '#3860be').put(over)
    if idea:
        f.oval(40, 8, 2.6, 2.6, YELLOW, INK).rect(39, 11, 3, 2, STEEL)
    x, y = hands['R']
    return f.line(x - 1, y + 2, x + 3, y - 5, YELLOW, 1.6)


def nab(i):
    f, up = Layer().box(2, 0, 42, 24, WHITE), i in (3, 4, 5, 6)
    f.rect(5, 3, 14, 1, '#3860be').rect(7, 24, 1, 14, INK).rect(38, 24, 1, 14, INK)
    for k, tall in enumerate((3, 6, 4)):                 # the slide keeps changing
        f.rect(4 + k * 2, 21 - tall - (i // 3 + k) % 3, 1, tall + (i // 3 + k) % 3, [CORAL, GREEN, '#8a6fe0'][k]).rect(37, 7 + k * 3, 5 - (i // 3 + k) % 3, 1, '#9696a0')
    over, _ = him(f, (17, 37), (36, 27 + i % 2) if up else (28 + i % 2, 37), face=head('' if up or i < 2 else 'joy' if i == 7 else 'down', 'open' if i in (4, 5) else ''), lower=False, arms=False)
    desk(f).box(16, 34, 13, 5, WHITE).rect(18, 36, 4 + i % 3 * 2, 1, '#3860be').put(over)
    return f if up else f.line(28 + i % 2, 38, 32 + i % 2, 31, YELLOW, 1.6)


def dspine(i):
    f, pop = Layer(), i >= 6
    over, hands = him(f, (16, 37), (32, 34), face=head('wide', 'open') if pop else head('right'), lower=False, arms=False)
    c = [GREEN, GREEN, '#9be45a', YELLOW, '#ffb95a', CORAL, '#ff07e8', '#ff07e8'][i]
    desk(f, WHITE).box(6, 31, 4, 7, c).put(over)
    x = round(hands['R'][0] + wave(i, 2) * .6)
    f.box(x - 1, 23, 4, 5, '#dff7ff').oval(x + .5, 31, 3.4, 3, '#dff7ff', INK).oval(x + .5, 32, 2, 1.4, c)
    if pop:
        f.oval(x, 19 - (i - 6) * 3, 2.4, 2.4, '#ff9df5', INK).oval(x + 5, 16 - (i - 6) * 3, 2, 2, WHITE, INK)
    return f


def library(i):
    f = Layer()
    him(f, face=head('joy' if i in (3, 4) else 'shut' if i == 5 else 'down'))
    f.box(13, 31, 19, 10, CORAL).rect(14, 30, 8, 10, WHITE).rect(23, 30, 8, 10, WHITE).rect(22, 30, 1, 10, INK).rect(14, 29, 17, 1, INK)
    for k in range(3):
        f.rect(15, 32 + k * 2, 5 - k % 2, 1, '#9696a0').rect(24, 32 + k * 2, 4 + k % 2, 1, '#9696a0')
    if i in (6, 7):
        f.rect([24, 15][i - 6], 29, 6, 10, '#dfe9ff')
    return heart(f.box(11, 34, 3, 4, RED).box(31, 34, 3, 4, RED), 38, 14 - i, PINK, i % 2) if i in (3, 4) else f.box(11, 34, 3, 4, RED).box(31, 34, 3, 4, RED)


def mess(i):
    f, eat = Layer(), i in (2, 3)
    spot = [(27, 37), (28, 33), (26, 29), (26, 29), (28, 32), (28, 35), (27, 37), (26, 37)][i]
    over, hands = him(f, (16, 37), spot, face=head('' if eat else 'joy' if i in (4, 5, 6) else 'down', 'open' if eat else 'chew' if i in (4, 6) else ''), lower=False, arms=False)
    desk(f, y=39).oval(22, 39, 9, 2, STEEL, INK).rect(17, 37, 4, 2, WHITE).rect(22, 37, 3, 2, '#ffb95a').rect(26, 37, 2, 2, GREEN).put(over)
    x, y = hands['R']
    f.line(x, y, x - 3, y - 2, WHITE, 1.4)
    return heart(f, 38, 20 - (i - 4) * 4, PINK, i > 4) if i > 3 else f


def shops(i):
    f, sip = Layer(), i in (3, 4)
    spot = [(33, 35), (32, 34), (29, 31), (26, 29), (26, 29), (29, 31), (32, 34), (33, 35)][i]
    _, hands = him(f, R=spot, face=head('shut' if sip else 'joy' if i > 4 else ''))
    x, y = round(hands['R'][0]), round(hands['R'][1])
    f.box(x - 2, y - 5, 5, 6, WHITE).rect(x - 1, y - 3, 3, 3, '#b5672e')
    if not sip:
        f.rect(x + i % 2, y - 8 - i % 3, 1, 2, WHITE)
    f.box(6, 35, 8, 8, YELLOW).rect(8, 38, 4, 2, CORAL).rect(8, 34, 4, 1, INK)
    return heart(f, 38, 16 - (i - 5) * 4, PINK, i > 5) if i > 4 else f


def sac(i):
    f = Layer()
    over, hands = him(f, (10, 33), (25, 36 + [0, 1, 2, 1][i % 4]), tilt=wave(i), face=head('joy' if i in (1, 2, 3, 6) else '', 'open' if i in (5, 6) else ''), arms=False)
    x, y = hands['L']
    f.line(23, 38, x - 2, y - 1, INK, 3).line(23, 38, x - 2, y - 1, WOOD, 1.2).box(x - 4, y - 3, 4, 4, WOOD)
    f.oval(27, 38, 5, 4, '#e8a03a', INK).oval(22, 37, 3, 2.6, '#e8a03a').oval(24, 38, .8, .8, INK).put(over)
    for k in range(2):
        t = (i + k * 4) % N
        f.art((3, 39)[k] + t % 2, 20 - t * 2, ['.XX', '.X.', 'XX.'], (YELLOW, CYAN)[k])
    return f


def basketball(i):
    f, t = Layer(), bounce(i)
    him(f, (10, 36), (32, 34 + 2 * (1 - t)), dx=-3, face=head('joy' if t > .9 else 'right'), k=1 if t < .3 else -1 if t > .9 else 0)
    y = round(40 - 7 * t)
    f.oval(37, y, 3.4, 3.4, '#f27a24', INK).rect(35, y, 5, 1, INK)
    return f.rect(37, y - 2, 1, 5, INK) if i % 2 else f


def cricket(i):
    f, pose = Layer(), min(max(i - 2, 0), 3)
    g = [(23, 38), (24, 38), (29, 35), (30, 31)][pose]
    r = math.radians([105, 85, 25, -45][pose])
    over, hands = him(f, (g[0] - 2, g[1]), g, dx=-2, face=head('joy' if i > 5 else 'right', 'open' if pose == 3 else ''), arms=False, k=1 if pose == 1 else -1 if pose == 3 else 0)
    x, y = hands['R']
    c, s = math.cos(r), math.sin(r)
    f.line(x + c * 3, y + s * 3, x + c * 10, y + s * 10, INK, 4.4).line(x + c * 3, y + s * 3, x + c * 10, y + s * 10, '#e8c07a', 2.4).put(over)
    bx, by = [(44, 26), (41, 32), (38, 37), (35, 40), (38, 28), (41, 18), (43, 9), (44, 2)][i]
    f.oval(bx, by, 1.4, 1.4, '#d9342b', INK)
    return sparkle(f, 35, 40, True) if i == 3 else sparkle(f, 4, 12, i % 2) if i > 4 else f


def football(i):
    f, t = Layer(), bounce(i)
    him(f, (9, 34), (33, 34), dx=-3, face=head('joy' if t > .9 else 'right' if t > .6 else 'down'), k=1 if t < .3 else -1 if t > .9 else 0, kick=round(3 * max(0, 1 - t * 1.6)))
    y = round(38 - 16 * t)
    return f.oval(38, y, 3.4, 3.4, WHITE, INK).rect(37, y - 1, 2, 2, INK)


def confused(i):
    f, oops = Layer(), i >= 6
    him(f, (17, 38), (34, 25 + i % 2), tilt=[0, 1, 2, 2, 1, 0, 0, 0][i], face=head('wide' if oops else ['left', 'left', 'right', 'right', 'shut', ''][i], 'open' if oops else 'chew'), k=-1 if oops else None)
    if oops:
        return f.rect(4, 8, 2, 6, CORAL).rect(4, 15, 2, 2, CORAL).rect(38, 14, 1, 3, '#8fdcff')
    q = ['.XX.', 'X..X', '..X.', '....', '..X.']
    return f.art(4, 13 - i % 3, q, YELLOW).art(39, 7 + i % 3, q, WHITE)


def walk(i):
    f, s = Layer(), wave(i)
    him(f, (14 + s, 38 - max(0, s)), (30 + s, 38 + min(0, s)), dy=-(i % 4 in (1, 2)), tilt=s, face=head('joy' if i > 4 else ''), legs=(round(2 * max(0, s)), round(2 * max(0, -s))), k=int(i % 4 not in (1, 2)))
    x, y = 39 - round(s), 8 + round(2 * wave(i, 2))
    f.rect(x, y, 1, 3, INK)
    return f.rect(x - 2, y - 1, 2, 2, PINK).rect(x + 1, y - 1, 2, 2, PINK) if i % 2 else f.rect(x - 1, y - 1, 1, 3, PINK).rect(x + 1, y - 1, 1, 3, PINK)


def away(i):
    f, b = Layer(), i % 2
    over, _ = him(f, (13, 36 - b), (31, 36 - b), dy=-2 - b, tilt=wave(i), face=head('joy' if i in (2, 3, 4) else ''), lower=False, arms=False)
    f.box(10, 35 - b, 25, 3, INK).box(20, 40, 5, 4, INK).oval(22, 38 - b, 6, 5, '#00b8d4', INK).oval(22, 36 - b, 2, 1.6, '#fff6c0')
    f.put(over).box(6, 30 - b, 4, 4, STEEL).box(35, 30 - b, 4, 4, STEEL)
    for k in range(2):
        f.rect(1 + (i * 3 + k * 5) % 8, 41 - k * 3, 3, 1, WHITE).rect(43 - (i * 3 + k * 5) % 8, 40 - k * 3, 2, 1, WHITE)
    return f


def out(i):
    f, d, wow = Layer(), round(1.4 * wave(i)), i in (2, 3)
    him(f, (9, 35 + d), (34, 28 + d + 2 * (i % 2)), dy=d - 2, tilt=wave(i), face=head('wide' if wow else 'joy' if i > 5 else '', 'open' if wow else ''), legs=(1 + (i % 4 > 1), 0))
    r = np.hypot(xx - 22, yy - 18 - d)
    f.fill((r > 14.4) & (r < 15.5), '#bef0ff').rect(12, 11 + d, 1, 3, WHITE)
    sparkle(f, 4, 8, i % 2, WHITE)
    return sparkle(f, 41, 38, i % 2 == 0, CYAN)


def ghost(i):
    y = 12 + round(1.4 * wave(i))
    body = ((xx - 22) / 11.4) ** 2 + ((yy - y - 11) / 11.4) ** 2 <= 1
    body |= (abs(xx - 22) <= 11) & (yy >= y + 11) & (yy < y + 26 + ((xx + i // 2 * 2) // 3 % 2) * 2)
    grown = body.copy()
    for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)):
        grown |= np.roll(body, s, ax)
    f = Layer().fill(grown, INK).fill(body, WHITE)
    for x in (12, 23):
        f.box(x, y + 8, 9, 7, '#dff7ff')
        f.rect(x + 2, y + 11, 5, 1, INK) if i == 6 else f.rect(x + 3 + round(wave(i)), y + 9, 3, 5, INK).rect(x + 4 + round(wave(i)), y + 10, 1, 1, WHITE)
        f.rect(x + (0 if x < 20 else 6), y + 16, 3, 2, '#ffb0b8')
    f.rect(21, y + 11, 2, 1, INK).rect(21, y + 17, 3, 2 + i % 4 // 2, INK)
    return heart(f, 38, 14 - i * 2, PINK, i > 1) if i < 6 else f


def waiting(i):
    f, up = Layer(), i in (3, 4, 5)
    him(f, (9, 34 - up), (35, 34 - up), face=head(['left', 'left', 'left', '', 'shut', 'right', 'right', 'right'][i], 'chew'), tilt=[-1, -1, 0, 0, 0, 0, 1, 1][i])
    q = ['.XX.', 'X..X', '..X.', '....', '..X.']
    return f.art(3, 7 - i % 2, q, YELLOW).art(39, 5 + i % 2, q, CYAN)


def main():
    dest = Path(__file__).parent.parent / 'web' / 'sprites'
    for name in A.SCENES:
        if name in globals():
            frames = [A.shot(globals()[name], i) for i in range(N)]
            Image.fromarray(np.concatenate(frames, axis=1), 'RGBA').save(dest / f'mini-{name}.png', optimize=True)


if __name__ == '__main__':
    main()
