"""Builds web/sprites/*.png from art/bro.png. Each file is one row of 8 frames, 60 x 75 pixels each.

Run: python art/extract.py && python art/animate.py && python art/mini.py && python art/sling.py
Replace any finished strip with hand-drawn art of the same size and it will just work.
"""
import json
import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image

here = Path(__file__).parent
SRC = np.asarray(Image.open(here / 'bro.png').convert('RGBA'))
SH, SW = SRC.shape[:2]
W, H, N = 60, 75, 8
BX, BY = 10, 12          # where he stands in the frame

INK, SKIN, ORANGE = (43, 30, 38), tuple(int(v) for v in SRC[28, 15, :3]), tuple(int(v) for v in SRC[42, 20, :3])
RUST, SHADE = (232, 97, 34), (214, 138, 104)
BLUSH, PINK = (250, 142, 124), '#ff7fa8'
WHITE, CORAL, CYAN, YELLOW, NAVY = '#f5f1ea', '#ff6f5e', '#00e1ff', '#ffed38', '#0c0c65'
WOOD, WOOD2, STEEL, GREEN = '#b07042', '#78482e', '#c4ced8', '#52d98c'
BOOKS = [CORAL, GREEN, '#ffb95a', CYAN, WHITE, '#8a6fe0']
yy, xx = np.mgrid[:H, :W]


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else c


class Layer:
    def __init__(self):
        self.a = np.zeros((H, W, 4), 'uint8')

    def fill(self, mask, c):
        self.a[mask] = (*rgb(c), 255)
        return self

    def rect(self, x, y, w, h, c):
        x, y = round(x), round(y)
        return self.fill((xx >= x) & (xx < x + w) & (yy >= y) & (yy < y + h), c)

    def box(self, x, y, w, h, c, edge=INK):
        return self.rect(x, y, w, h, edge).rect(round(x) + 1, round(y) + 1, w - 2, h - 2, c)

    def oval(self, cx, cy, rx, ry, c, edge=None):
        d = lambda a, b: ((xx - cx) / (a + .3)) ** 2 + ((yy - cy) / (b + .3)) ** 2 <= 1
        if edge:
            self.fill(d(rx, ry), edge)
            return self.fill(d(max(.6, rx - 1), max(.6, ry - 1)), c)
        return self.fill(d(rx, ry), c)

    def line(self, x0, y0, x1, y1, c, t=1):
        return self.fill(near(x0, y0, x1, y1)[0] <= t / 2 + .05, c)

    def art(self, x, y, rows, c):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == 'X':
                    self.rect(x + i, y + j, 1, 1, c)
        return self

    def put(self, src, dx=0, dy=0, tilt=0, flip=False):
        """Pastes a picture. Tilt slides the upper rows sideways, which stays crisp where turning would not."""
        s = src.a if isinstance(src, Layer) else src
        if flip:
            s = s[::-1]
        for y in range(s.shape[0]):
            ty = y + round(dy)
            if not 0 <= ty < H:
                continue
            shift = round(dx + tilt * (33 - y) / 33)
            for x in np.nonzero(s[y, :, 3])[0]:
                if 0 <= x + shift < W:
                    self.a[ty, x + shift] = s[y, x]
        return self


def near(x0, y0, x1, y1):
    """Distance of every pixel from a line, and how far along the line it is (0 to 1)."""
    vx, vy = x1 - x0, y1 - y0
    t = np.clip(((xx - x0) * vx + (yy - y0) * vy) / ((vx * vx + vy * vy) or 1), 0, 1)
    return np.hypot(xx - x0 - t * vx, yy - y0 - t * vy), t


# ---- Cutting the art into parts -------------------------------------------------
sy, sx = np.mgrid[:SH, :SW]


def part(mask):
    p = SRC.copy()
    p[~mask] = 0
    return p


orange = (SRC[..., 0] > 200) & (SRC[..., 2] < 90)
HEAD = part((sy <= 33) & ~((sy >= 31) & orange))
core = (sx >= 10) & (sx <= 29)
rest_arm = ((sx <= 9) | (sx >= 30) | ((sy >= 38) & (sy <= 42) & ((sx == 10) | (sx == 29)))) & (sy >= 34) & (sy <= 49)
ARM = {'L': part(rest_arm & (sx < 20)), 'R': part(rest_arm & (sx >= 20))}
TORSO = part(core & ~rest_arm & (sy >= 32) & (sy <= 48) & ((sy >= 34) | orange))
SHORTS = part(core & (sy >= 48) & (sy <= 53))
LEG = {'L': part((sy >= 53) & (sx < 20)), 'R': part((sy >= 53) & (sx >= 20))}


def head(look='', mouth=''):
    """look: '' ahead, left, right, down, shut, joy or wide. mouth: '' as drawn, open, yawn, smile or chew."""
    h = HEAD.copy()

    def r(x, y, w, n, c):
        h[y:y + n, x:x + w] = (*rgb(c), 255)
    for x in (11, 25):                                  # rosy cheeks
        r(x, 25, 3, 2, BLUSH)
    for side in 'LR':
        x = 11 if side == 'L' else 23                   # the lens is six pixels wide
        iris = {'left': 1, 'right': 3}.get(look, 2) if side == 'L' else {'left': 0, 'right': 2}.get(look, 1)
        if look == 'shut':
            r(x, 18, 6, 5, SKIN), r(x, 21, 6, 1, INK), r(x + 1, 22, 4, 1, SHADE)
        elif look == 'joy':                             # happy ^ ^ eyes
            r(x, 18, 6, 5, SKIN), r(x + 1, 20, 4, 1, INK), r(x, 21, 2, 1, INK), r(x + 4, 21, 2, 1, INK)
        elif look == 'down':
            r(x, 18, 6, 5, SKIN), r(x, 19, 6, 1, INK), r(x + 1, 20, 4, 3, WHITE), r(x + iris, 20, 3, 3, INK), r(x + iris + 1, 20, 1, 1, WHITE)
        elif look in ('left', 'right', 'wide'):
            r(x, 18, 6, 5, SKIN), r(x + 1, 18, 4, 1, INK), r(x + (0 if look == 'wide' else 1), 19, 6 if look == 'wide' else 4, 4, WHITE)
            if look == 'wide':
                r(x + 2, 20, 2, 2, INK)
            else:
                r(x + iris, 19, 3, 4, INK), r(x + iris + 1, 19, 1, 1, WHITE)
    red = (150, 44, 48)
    if mouth in ('open', 'yawn'):
        n = 3 if mouth == 'open' else 4
        r(16, 27, 8, 1, INK), r(17, 27, 6, n + 1, INK), r(18, 28, 4, n - 1, red), r(18, 26 + n, 4, 1, CORAL)
    elif mouth == 'smile':
        r(16, 27, 8, 1, INK), r(17, 28, 6, 1, WHITE), r(17, 29, 6, 1, INK), r(16, 28, 1, 1, INK), r(23, 28, 1, 1, INK)
    elif mouth == 'chew':
        r(17, 27, 6, 1, SKIN), r(18, 28, 4, 1, INK)
    return h


def squish(face, k):
    """Shorter by a row (k=1) or taller by a row (k=-1), with the chin staying put."""
    h = face.copy()
    if k > 0:
        h[1:11], h[0] = face[0:10], 0
    elif k < 0:
        h = np.concatenate([face[:11], face[10:11], face[11:]])      # one row more: him() lifts it
    return h


def arm(side, target, dx, dy):
    """An arm bent so that the hand reaches target. Returns it with the hand's real position."""
    out, S = Layer(), (20 + dx if side == 'L' else 39 + dx, 49.5 + dy)
    U, F = 4.6, 5.8                                     # as long as the arms in the drawing
    vx, vy = target[0] - S[0], target[1] - S[1]
    d = max(3, min(U + F - .3, math.hypot(vx, vy)))
    base = math.atan2(vy, vx)
    bend = math.acos(max(-1, min(1, (U * U + d * d - F * F) / (2 * U * d))))
    up = base + bend if side == 'L' else base - bend
    E = S[0] + U * math.cos(up), S[1] + U * math.sin(up)
    G = S[0] + d * math.cos(base), S[1] + d * math.sin(base)
    fore, cuff = near(*E, *G)[0], near(*S, *E)
    hand = np.hypot(xx - G[0], yy - G[1])
    out.fill((fore <= 2.7) | (hand <= 3.1), INK).fill((fore <= 1.7) | (hand <= 2.1), SKIN)
    outer = (xx < S[0]) if side == 'L' else (xx > S[0])
    out.fill((cuff[0] <= 3.5) & (outer | (cuff[1] > .3)), INK).fill(cuff[0] <= 2.5, ORANGE).fill((cuff[0] <= 2.5) & (cuff[1] > .95), RUST)
    return out, G


def him(f, L=None, R=None, dx=0, dy=0, hd=0, tilt=0, face=None, legs=(0, 0), kick=0, lower=True, arms=True, k=None):
    """Draws him. Returns his arms, to lay over props, and where his hands are."""
    x, y = BX + dx, BY + dy
    if lower:
        f.put(LEG['L'], x, y - legs[0]).put(LEG['R'], x + kick, y - legs[1] - kick * .4).put(SHORTS, x, y)
    f.put(TORSO, x, y)
    over, hands = Layer(), {}
    for side, target in (('L', L), ('R', R)):
        if target:
            a, hands[side] = arm(side, target, dx, dy)
            over.put(a)
        else:
            over.put(ARM[side], x, y)
            hands[side] = (17 + dx if side == 'L' else 42 + dx, 59 + dy)
    k = [0, 0, 1, 1, 0, 0, 1, 0][FRAME] if k is None else k            # a soft squish on every breath
    f.put(squish(head() if face is None else face, k), x, y + hd - (k < 0), tilt)
    if arms:
        f.put(over)
    return over, hands


# ---- Sets and props --------------------------------------------------------------
def wall(c, floor=None, y=60):
    f = Layer().rect(0, 0, W, H, c)
    return f.rect(0, y, W, H, floor).rect(0, y, W, 1, INK) if floor else f


def shelf(f, x, y, w, seed=0):
    f.box(x, y, w, 11, WOOD2)
    for i, cx in enumerate(range(x + 1, x + w - 2, 3)):
        k = i + seed
        n = 6 + (k * 5) % 3
        f.rect(cx, y + 10 - n, 2, n, BOOKS[k % 6])
    return f


def table(f, c=WOOD, c2=WOOD2, y=62):
    return f.rect(0, y, W, H, c2).rect(0, y, W, 4, c).rect(0, y, W, 1, INK).rect(0, y + 4, W, 1, INK)


def steam(f, x, y, i):
    for k in range(2):
        t = (i + k * 4) % N
        f.rect(x + k * 3 + (t % 4 < 2), y - t, 1, 2, WHITE)


def heart(f, x, y, c=PINK, big=True):
    return f.art(x, y, ['.X.X.', 'XXXXX', 'XXXXX', '.XXX.', '..X..'] if big else ['X.X', 'XXX', '.X.'], c)


def sparkle(f, x, y, on, c=YELLOW):
    return f.art(x - 2, y - 2, ['..X..', '..X..', 'XX.XX', '..X..', '..X..'] if on else ['.....', '..X..', '.X.X.', '..X..', '.....'], c)


def rise(f, i, x, y, c=PINK, start=0, step=2):
    """A heart that floats up, wobbling, then goes."""
    t = (i - start) % N
    return heart(f, x + (t % 4 > 1), y - t * step, c, t > 1) if t < 6 else f


def cat(f, x, y, i):
    """A small cat asleep on the blanket."""
    fur, b = '#f7b26a', int(i in (2, 3, 4, 5))
    f.line(x + 19, y + 7, x + 21, y + 3 + (i % 4 > 1), INK, 2.4)
    f.oval(x + 12, y + 5 - b * .5, 7.4, 3.6 + b * .5, fur, INK)
    for k in (11, 14):
        f.rect(x + k, y + 2 - b, 1, 2, '#c9743a')
    face = ['.K.....K.', 'KFK...KFK', 'KFFKKKFFK', 'KFFFFFFFK', 'KFKKFKKFK', 'KPFFKFFPK', 'KFFFFFFFK', '.KKKKKKK.']
    for ch, c in (('K', INK), ('F', fur), ('P', PINK)):
        f.art(x, y + 1, [''.join('X' if q == ch else '.' for q in row) for row in face], c)
    return f


def wave(i, k=1):
    return math.sin(i / N * 2 * math.pi * k)


def bounce(i):
    return abs(math.cos(i / N * 2 * math.pi))      # 1 at the top, 0 on the ground


# ---- The animations --------------------------------------------------------------
def ah8(i):
    f = wall('#7fb6e6').box(3, 4, 13, 15, NAVY, WHITE).oval(10, 10, 3, 3, YELLOW).rect(9, 5, 1, 13, WHITE)
    f.box(1, 24, 58, 51, WOOD).box(6, 14, 48, 40, WHITE, '#aab2c8')
    over, _ = him(f, (25, 60), (35, 60), hd=i % 4 // 2, face=head('joy' if i in (3, 4, 5) else 'down', 'smile' if i in (2, 3, 4, 5) else ''), lower=False, arms=False)
    f.rect(0, 64, W, 11, CORAL).rect(0, 63, W, 2, '#ffc4b8').rect(0, 62, W, 1, INK)
    for x in range(3, W, 9):
        f.rect(x, 68, 4, 2, '#d9493f').rect(x + 4, 72, 4, 2, '#d9493f')
    f.put(over).box(25, 51, 10, 14, INK).rect(26, 52, 8, 12, [CYAN, '#8ff3ff', '#ffc4d8', CYAN][i // 2])
    heart(f, 28, 56, PINK, i % 2 == 0)
    return rise(rise(f, i, 45, 46, start=2, step=4), i, 9, 48, CORAL, start=5, step=3)


def home(i):
    f = wall('#2b3580').oval(51, 9, 5, 5, YELLOW).oval(48, 7, 5, 5, '#2b3580')
    for x, y in ((5, 6), (15, 3), (42, 15), (3, 20), (56, 23)):
        f.rect(x, y, 1, 2 if (i + x) % 4 == 0 else 1, WHITE)
    f.box(1, 27, 58, 48, WOOD2).box(5, 19, 50, 32, WHITE, '#969ebe')
    b = 1 if i in (2, 3, 4, 5) else 0
    him(f, dy=5, tilt=-2, face=head('shut', 'open' if b else ''), lower=False, arms=False, k=b)
    n = [1, 1.6, 2.6, 3.6, 4.4, 3.4, 2.2, 1.4][i]
    f.oval(31 + n, 41 + n * .3, n + .4, n + .4, '#c8f0ff', '#6fb8dc')          # sleep bubble
    if n > 2:
        f.rect(30 + n, 40 - n * .2, 1, 1, WHITE)
    f.rect(0, 52 - b, W, 24, '#3860be').rect(0, 51 - b, W, 3, '#9be4fa').rect(0, 50 - b, W, 1, INK)
    for x in range(3, W, 10):
        f.rect(x, 58 - b, 3, 3, '#5f8fe0').rect(x + 5, 67 - b, 3, 3, '#5f8fe0')
    for k in range(2):
        t = (i + k * 4) % N
        f.art(44 + t, 25 - t * 3, ['XXXX', '..X.', '.X..', 'XXXX'], WHITE)
    return cat(f, 37, 45 - b, i)


def bdome(i):
    f = wall('#e9d9b0').box(2, 2, 56, 34, '#1f5b45', WOOD2)
    for k in range(6):
        n = 9 if k < 5 else 1 + i
        for x in range(n):
            f.rect(5 + x + (41 if k % 2 else 0), 6 + k // 2 * 5, (x + k) % 4 > 0, 1, WHITE)
    over, _ = him(f, (22, 62), (37 + i % 3, 61 + i % 2), face=head('shut' if i == 5 else 'joy' if i > 5 else 'down', 'smile' if i > 5 else ''), lower=False, arms=False)
    table(f)
    f.box(21, 59, 20, 7, WHITE)
    for k in range(min(i, 5)):
        f.rect(23 + k * 3, 61, 2, 1, '#3860be').rect(23 + k * 2, 63, 1, 1, '#3860be')
    f.put(over)
    if i > 5:                                           # an idea
        f.oval(52, 24, 4, 4, YELLOW, INK).box(50, 27, 4, 3, STEEL)
        for x, y in ((46, 21), (58, 21), (52, 17)):
            f.rect(x, y, 1, 1, YELLOW)
    return f.line(35 + i % 3, 64 + i % 2, 41 + i % 3, 55 + i % 2, YELLOW, 2).rect(35 + i % 3, 64 + i % 2, 1, 1, INK)


def slide(f, x, y, w, h, n):
    """A lecture slide: bars, a curve or a pie."""
    f.rect(x, y, w, h, WHITE).rect(x + 2, y + 1, w // 2, 1, '#3860be')
    if n == 0:
        for k, tall in enumerate((3, 5, 4, 7)):
            f.rect(x + 3 + k * 5, y + h - 1 - tall, 3, tall, [CORAL, GREEN, '#ffb95a', '#8a6fe0'][k])
    elif n == 1:
        f.rect(x + 3, y + 3, 1, h - 4, INK).rect(x + 3, y + h - 2, 20, 1, INK).line(x + 4, y + h - 3, x + 12, y + h - 5, CORAL).line(x + 12, y + h - 5, x + 21, y + 3, CORAL)
    else:
        f.oval(x + 9, y + 7, 4, 4, CYAN).rect(x + 9, y + 3, 5, 4, CORAL)
        for k in range(3):
            f.rect(x + 17, y + 4 + k * 3, 8 - k * 2, 1, '#9696a0')
    return f


def nab(i):
    """Attending a lecture."""
    f, up = wall('#4a55c4'), i in (3, 4, 5, 6)
    f.rect(0, 0, W, 18, '#39409e').box(21, 0, 38, 17, WHITE)
    slide(f, 22, 1, 36, 15, [0, 0, 0, 1, 1, 1, 2, 2][i])
    f.oval(10, 5, 3, 3, SKIN, INK).rect(8, 2, 5, 2, '#c4ced8').box(6, 9, 9, 10, '#7a4a8a').rect(10, 10, 1, 4, WHITE)     # the professor
    f.line(14, 11, 24 + i % 2 * 2, 6 + i % 2 * 2, WOOD, 1)
    over, _ = him(f, (21, 66), (51, 42 + i % 2) if up else (38 + i % 2, 66), dy=6, face=head('' if up or i < 2 else 'joy' if i == 7 else 'down', 'open' if i in (4, 5) else 'smile' if up or i == 7 else ''), lower=False, arms=False)
    table(f, y=67).box(21, 64, 18, 7, WHITE)
    for k in range(3):
        f.rect(23, 66, 4 + k * 4 if i > k else 2, 1, '#3860be')
    f.put(over)
    if not up:
        f.line(38 + i % 2, 68, 43 + i % 2, 60, YELLOW, 2)
    for x, c in ((5, '#5a3826'), (54, '#2a2440')):        # classmates in the row in front
        f.oval(x, 71 + (i + x) // 4 % 2, 7, 7, c, INK)
    return f


def dspine(i):
    f = wall('#bfe6e4').rect(1, 14, 58, 2, WOOD2)
    for k, c in enumerate([CORAL, GREEN, '#ffb95a', '#8a6fe0', CYAN, CORAL]):
        f.box(3 + k * 10, 7, 6, 8, c).rect(5 + k * 10, 5, 2, 2, INK)
    pop, s = i >= 6, round(1.4 * wave(i, 2))
    over, hands = him(f, (18, 61), (43 + s, 55), face=head('wide', 'open') if pop else head('right'), lower=False, arms=False)
    table(f, WHITE, '#96aab4')
    c = [GREEN, GREEN, '#9be45a', YELLOW, '#ffb95a', CORAL, '#ff07e8', '#ff07e8'][i]
    f.box(3, 54, 5, 9, c).box(9, 57, 5, 6, CYAN)
    f.put(over)
    x, y = round(hands['R'][0]), round(hands['R'][1])
    f.box(x - 1, y - 12, 4, 7, '#dff7ff').oval(x + .5, y - 3, 5.6, 4.6, '#dff7ff', INK).oval(x + .5, y - 2, 4, 3, c)
    f.rect(x - 1 + i % 3, y - 2 - i % 3, 1, 1, WHITE)
    if pop:
        sparkle(f, 8, 30, i % 2), sparkle(f, 53, 22, i % 2 == 0)
    for k, (ax, ay) in enumerate(((-3, -14), (3, -16), (6, -12))[:3 if pop else 0]):
        f.oval(x + ax, y + ay - (i - 6) * 3, 3, 3, WHITE if k % 2 else '#ff9df5', INK)
    return f


def library(i):
    f = wall('#8a5a3c', '#5a3826', 62)
    for k in range(5):
        shelf(f, 1, k * 12 + 1, 58, k * 2)
    him(f, face=head('joy' if i in (3, 4) else 'shut' if i == 5 else 'down', 'smile' if i in (3, 4) else ''))
    if i in (2, 3, 4):
        heart(f, 50, 30 - i, PINK, i > 2)
    f.box(16, 50, 28, 16, CORAL).rect(17, 49, 12, 15, WHITE).rect(31, 49, 12, 15, WHITE).rect(29, 49, 2, 16, INK).rect(17, 48, 26, 1, INK)
    for k in range(4):
        f.rect(19, 52 + k * 3, 8 - k % 2 * 3, 1, '#9696a0').rect(33, 52 + k * 3, 5 + k % 2 * 3, 1, '#9696a0')
    if i >= 5:
        w = [10, 1, 10][i - 5]
        f.rect(30 if i == 5 else 29 - (w if i == 7 else 0), 48, w, 15, '#dfe9ff').rect([40, 30, 19][i - 5], 48, 1, 15, INK)
    return f.box(13, 56, 5, 6, SKIN).box(42, 56, 5, 6, SKIN)


def mess(i):
    f = wall('#ffd98a')
    for x in range(0, W, 10):
        f.rect(x, 30, 5, 5, '#ffb95a').rect(x + 5, 35, 5, 5, '#ffb95a')
    f.box(1, 2, 15, 10, CORAL).rect(4, 5, 9, 1, WHITE).rect(4, 7, 6, 1, WHITE)
    spot = [(38, 61), (39, 54), (36, 46), (35, 43), (35, 43), (39, 52), (38, 61), (37, 62)][i]
    eat = i in (2, 3)
    over, hands = him(f, (19, 61), spot, face=head('' if eat else 'joy' if i in (4, 5, 6) else 'down', 'open' if eat else 'chew' if i in (4, 6) else ''), lower=False, arms=False)
    table(f)
    f.oval(29, 64, 15, 4, STEEL, INK).oval(24, 63, 4, 2, WHITE).oval(31, 63, 3, 2, '#ffb95a').oval(37, 63, 3, 2, GREEN)
    f.put(over)
    x, y = hands['R']
    f.line(x, y, x - 5, y - 3, INK, 3).line(x, y, x - 5, y - 3, STEEL, 1)
    if i in (1, 2):
        f.rect(x - 6, y - 5, 3, 2, WHITE)
    steam(f, 23, 60, i)
    return rise(rise(f, i, 50, 40, start=4, step=3), i, 4, 42, CORAL, start=5, step=3)


def shops(i):
    f = wall('#7fd6c4', '#5a8f86', 62).box(2, 14, 56, 34, '#3a6f8f')
    for k in range(8):
        c = CORAL if k % 2 else WHITE
        f.rect(k * 8 - 2, 0, 8, 10, c).oval(k * 8 + 1.5, 10, 3.9, 3, c)
    for k in range(5):
        f.box(4 + k * 11, 40, 7, 7, [YELLOW, GREEN, CORAL, CYAN, '#ffb95a'][k])
    spot = [(43, 54), (42, 51), (38, 47), (35, 45), (35, 45), (38, 47), (42, 51), (43, 54)][i]
    sip = i in (3, 4)
    over, hands = him(f, R=spot, face=head('shut' if sip else 'joy' if i in (5, 6, 7) else '', '' if sip else 'smile'))
    x, y = hands['R']
    f.box(x - 3, y - 6, 7, 8, WHITE).rect(round(x) - 2, round(y) - 3, 5, 4, '#b5672e')
    if not sip:
        steam(f, round(x) - 1, round(y) - 8, i)
    if i >= 5:
        heart(f, 3, 30 - (i - 5) * 4, PINK, i > 5), heart(f, 52, 24 - (i - 5) * 3, CORAL, i < 7)
    s = round(wave(i))
    return f.line(17, 61, 13 + s, 65, INK).line(17, 61, 20 + s, 65, INK).box(11 + s, 64, 12, 10, YELLOW).rect(14 + s, 67, 6, 3, CORAL)


def sac(i):
    f = wall('#3b2a6b', '#7a4a2e', 63)
    for x in (0, 52):
        f.rect(x, 0, 8, 63, CORAL).rect(x + 2, 0, 1, 63, '#d9493f').rect(x + 5, 0, 1, 63, '#d9493f')
    for k in range(5):
        f.rect(11 + k * 9, 2, 3, 3, [YELLOW, CYAN, CORAL][(k + i // 2) % 3])
    over, hands = him(f, (9, 52), (36, 56 + [0, 1, 3, 1][i % 4]), tilt=1.6 * wave(i), face=head('joy' if i in (1, 2, 3, 6) else '', 'open' if i in (5, 6) else 'smile'), arms=False)
    x, y = hands['L']
    f.line(30, 60, x - 2, y - 1, INK, 4).line(30, 60, x - 2, y - 1, WOOD2, 2).box(x - 6, y - 4, 6, 6, WOOD)
    f.oval(37, 61, 9, 7, '#e8a03a', INK).oval(29, 59, 6, 5, '#e8a03a', INK).oval(33, 60, 5, 4, '#e8a03a').oval(33, 60, 1.6, 1.6, INK).rect(41, 58, 2, 6, INK)
    f.put(over)
    for k in range(2):
        t = (i + k * 4) % N
        f.art((9, 47)[k] + t % 2, 32 - t * 3, ['.XX', '.X.', '.X.', 'XX.', 'XX.'], (YELLOW, CYAN)[k])
    return f


def basketball(i):
    f = wall('#ffb95a', '#c97a3a', 63).box(1, 1, 17, 12, WHITE).box(5, 5, 9, 6, WHITE, CORAL).rect(5, 13, 9, 1, CORAL)
    for k in range(4):
        f.line(6 + k * 2, 14, 7 + k * 1.6, 19, WHITE)
    for x in range(0, W, 12):
        f.rect(x, 64, 1, 11, WOOD2)
    t = bounce(i)
    him(f, (8, 57), (43, 53 + 3 * (1 - t)), dx=-4, face=head('joy' if t > .9 else 'right', 'smile'), k=1 if t < .3 else -1 if t > .9 else 0)
    if t > .7:
        sparkle(f, 54, 38, i % 2, WHITE)
    x, y = 50, 68 - 9 * t
    f.oval(x, y, 5.6, 5.6, '#f27a24', INK).rect(x - 4, y, 9, 1, INK)
    return f.fill((abs(xx - x) < 1) & (abs(yy - round(y)) < 5), INK) if i % 2 else f.line(x - 3, y - 3, x + 3, y + 3, INK)


def cricket(i):
    f = wall('#8fdcf5', '#3fa86a', 48).oval(49, 8, 6, 3, WHITE).oval(44, 10, 4, 2, WHITE).rect(0, 44, W, 4, '#2f8a56')
    for k in range(3):
        f.rect(2 + k * 3, 54, 2, 18, WOOD).rect(2 + k * 3, 54, 1, 18, INK)
    pose = min(max(i - 2, 0), 3)
    g = [(32, 60), (34, 60), (42, 55), (46, 48)][pose]
    r = math.radians([105, 85, 25, -45][pose])
    over, hands = him(f, (g[0] - 3, g[1] + 1), g, dx=-1, face=head('joy' if i > 5 else 'right', 'open' if pose == 3 else 'smile'), k=1 if pose == 1 else -1 if pose == 3 else 0, arms=False)
    x, y = hands['R']
    c, s = math.cos(r), math.sin(r)
    f.line(x - c * 3, y - s * 3, x + c * 5, y + s * 5, INK, 2).line(x + c * 6, y + s * 6, x + c * 16, y + s * 16, INK, 7).line(x + c * 6, y + s * 6, x + c * 16, y + s * 16, '#e8c07a', 4.6)
    f.put(over)
    bx, by = [(58, 46), (54, 54), (50, 61), (47, 64), (53, 44), (56, 30), (57, 17), (58, 5)][i]
    if i > 4:
        sparkle(f, 5, 24, i % 2), sparkle(f, 54, 38, i % 2 == 0)
    f.oval(bx, by, 2.4, 2.4, '#d9342b', INK)
    return f.art(bx - 4, by - 4, ['X...X...X', '.X.....X.', '.........', '.........', 'X.......X', '.........', '.........', '.X.....X.', 'X...X...X'], YELLOW) if i == 3 else f


def football(i):
    f = wall('#8fdcf5', '#3fa86a', 52).box(1, 20, 58, 32, '#a9e6f7', WHITE)
    for k in range(5, 58, 5):
        f.rect(k, 21, 1, 30, '#d8f5fc')
    for k in range(25, 50, 5):
        f.rect(2, k, 56, 1, '#d8f5fc')
    for k in range(0, W, 5):
        f.rect(k, 55 + (k * 7) % 18, 1, 2, '#2f8a56')
    t = bounce(i)
    him(f, (6, 54), (45, 54), dx=-5, face=head('joy' if t > .9 else 'right' if t > .6 else 'down', 'smile'), k=1 if t < .3 else -1 if t > .9 else 0, kick=round(5 * max(0, 1 - t * 1.6)))
    y = round(64 - 26 * t)
    if t < .3:
        sparkle(f, 57, 58, i % 2, WHITE)
    f.oval(50, y, 5, 5, WHITE, INK).rect(49, y - 1, 3, 3, INK)
    return f.rect(46, y - 2 + i % 2, 1, 2, INK).rect(54, y - 2 + i % 2, 1, 2, INK).rect(50, y + 3, 1, 1, INK)


def confused(i):
    """At some other hostel, sure that it was AH8."""
    f = wall('#8fdcf5', '#5f8fb4', 64).box(3, 3, 54, 62, '#d98f6a')
    for x in (6, 47):
        for y in (16, 30, 44):
            f.box(x, y, 7, 8, NAVY if (x + y) % 3 else YELLOW)
    f.box(20, 0, 21, 11, WHITE)                          # a sign he should have read
    f.art(23, 3, ['.X..X.X', 'X.X.X.X', 'XXX.XXX', 'X.X.X.X', 'X.X.X.X'], INK)
    f.art(33, 3, ['XX.', '..X', '.X.', '...', '.X.'], CORAL if i % 2 else INK)
    oops = i >= 6
    him(f, (20, 60), (50, 38 + i % 2 * 2), tilt=[0, 1, 2, 2, 1, 0, 0, 0][i], face=head('wide' if oops else ['left', 'left', 'right', 'right', 'shut', ''][i], 'open' if oops else 'chew'), k=-1 if oops else None)
    if oops:
        return f.box(1, 11, 5, 11, CORAL).box(1, 22, 5, 5, CORAL).rect(53, 18, 2, 3, WHITE).rect(50, 14, 1, 3, WHITE)
    q = ['.XX.', 'X..X', '...X', '..X.', '....', '..X.']
    for x, y, c in ((2, 20 - i % 3, YELLOW), (54, 14 + i % 3, WHITE)):
        for ax, ay in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            f.art(x + ax, y + ay, q, INK)
        f.art(x, y, q, c)
    return f


def walk(i):
    f = wall('#8fdcf5', '#5f8fb4', 58).rect(0, 49, W, 9, '#3fa86a').rect(0, 49, W, 1, INK)
    off = i * 40 / N
    for k in range(-1, 3):
        x = round(k * 40 + 10 - off)
        f.rect(x - 1, 36, 3, 14, WOOD2).oval(x, 28, 8, 10, '#2f9a5f', INK).oval(x - 3, 25, 2.4, 2.4, GREEN)
    for k in range(-1, 5):
        f.rect(k * 20 - i * 20 // N + 5, 68, 8, 1, WHITE)
    s = wave(i)
    him(f, (16 + 2 * s, 61 - 2 * max(0, s)), (43 + 2 * s, 61 + 2 * min(0, s)), dy=-(i % 4 in (1, 2)), tilt=s, face=head('joy' if i in (5, 6, 7) else '', 'smile'), k=0 if i % 4 in (1, 2) else 1, legs=(round(3 * max(0, s)), round(3 * max(0, -s))))
    x, y = 52 - round(wave(i)), 14 + round(2 * wave(i, 2))              # a butterfly keeps him company
    f.rect(x, y, 1, 3, INK).art(x - 3, y - 1, ['XX', 'XX', '.X'] if i % 2 else ['.X', '.X', '.X'], PINK)
    return f.art(x + 1, y - 1, ['XX', 'XX', 'X.'] if i % 2 else ['X.', 'X.', 'X.'], PINK)


def away(i):
    f = wall('#ffb38a', '#4a5568', 50).oval(46, 32, 10, 10, YELLOW).rect(0, 41, W, 9, '#c46a8a').rect(0, 50, W, 1, INK)
    for x, h in ((0, 12), (8, 7), (14, 15), (46, 9), (52, 14)):
        f.rect(x, 50 - h, 6, h, '#8a4a78').rect(x + 1, 52 - h, 1, 1, YELLOW).rect(x + 4, 54 - h, 1, 1, YELLOW)
    for k in range(3):
        y = 51 + (k * 8 + i * 3) % 24
        f.rect(8 - (y - 51) // 4, y, 2, 4, WHITE).rect(50 + (y - 51) // 4, y, 2, 4, WHITE)
    b = i % 2
    over, _ = him(f, (15, 60 - b), (44, 60 - b), dy=-1 - b, tilt=wave(i), face=head('joy' if i in (2, 3, 4) else '', 'smile'), lower=False, arms=False)
    f.box(11, 60 - b, 38, 3, INK).oval(29.5, 71 - b, 11, 12, '#00b8d4', INK).oval(29.5, 64 - b, 5, 4, '#fff6c0', INK).rect(24, 71 - b, 12, 2, WHITE)
    return f.put(over).box(5, 53 - b, 6, 5, STEEL).box(49, 53 - b, 6, 5, STEEL).line(10, 57 - b, 13, 60 - b, INK).line(49, 57 - b, 46, 60 - b, INK)


def out(i):
    f = wall('#0c0c38')
    for k in range(26):
        n = 2 if (k + i) % 6 == 0 else 1
        f.rect((k * 23) % W, (k * 15 + k * k) % H, n, n, WHITE if k % 3 else CYAN)
    f.oval(51, 66, 7, 7, '#3f8fe0', INK).oval(49, 64, 2.4, 2.4, GREEN).oval(54, 68, 2, 2.6, GREEN)
    d = round(2 * wave(i))
    wow = i in (2, 3)
    him(f, (7, 57 + d), (52, 46 + d + 3 * (i % 2)), dy=d - 2, tilt=1.5 * wave(i), face=head('wide' if wow else 'joy' if i > 5 else '', 'open' if wow else 'smile'), legs=(2 + (i % 4 > 1), 0))
    r = np.hypot(xx - 29.5, yy - 27 - d)
    return f.fill((r > 24.6) & (r < 25.7), '#bef0ff').rect(12, 14 + d, 1, 4, WHITE).rect(13, 12 + d, 3, 1, WHITE)


def ghost(i):
    f = wall('#3b2a6b', '#251a48', 66)
    for k in range(5):
        f.rect(4 + k * 13, 8 + (k * 12) % 30, 1, 2, '#ff07e8' if (k + i) % 3 else CYAN)
    y = 6 + round(1.5 * wave(i))
    body = ((xx - 29.5) / 20.5) ** 2 + ((yy - y - 20) / 20) ** 2 <= 1
    body |= (abs(xx - 29.5) <= 20.5) & (yy >= y + 20) & (yy < y + 54 + (((xx + i // 2 * 2) // 4) % 2) * 3)
    grown = body.copy()
    for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)):
        grown |= np.roll(body, s, ax)
    f.fill(grown, INK).fill(body, WHITE).rect(14, y + 34, 1, 18, '#d6d9ec').rect(44, y + 30, 1, 22, '#d6d9ec').rect(28, y + 42, 1, 12, '#d6d9ec')
    look = round(wave(i))
    for x in (13, 32):                                 # his glasses, over the sheet
        f.box(x, y + 15, 15, 11, '#dff7ff')
        if i == 6:
            f.rect(x + 4, y + 21, 7, 1, INK)
        else:
            f.rect(x + 5 + look, y + 18, 5, 6, INK).rect(x + 7 + look, y + 19, 2, 2, WHITE)
        f.rect((14, 41)[x > 13], y + 28, 5, 3, '#ffb0b8')
    for x, up in ((5, i % 4 < 2), (49, i % 4 > 1)):      # little waving arms
        f.oval(x + 3, y + 35 - 2 * up, 4.4, 3.4, WHITE, INK).rect(x + (4 if x < 9 else -1), y + 34 - 2 * up, 4, 3, WHITE)
    rise(f, i, 51, 24, PINK, start=1)
    return f.rect(28, y + 19, 4, 1, INK).oval(29.5, y + 32, 2.6, 2 + i % 4 // 2, INK)


def waiting(i):
    f = wall('#14204a', '#0c1430', 64)
    r = np.hypot(xx - 29.5, yy - 32)
    for n in (16, 27):
        f.fill(abs(r - n) < .55, '#3f9fb4')
    t = i / N * 2 * math.pi
    f.line(29.5, 32, 29.5 + 28 * math.cos(t), 32 + 28 * math.sin(t), GREEN)
    up = i in (3, 4, 5)
    him(f, (7, 55 - up), (52, 55 - up), hd=up, face=head(['left', 'left', 'left', '', 'shut', 'right', 'right', 'right'][i]), tilt=[-2, -2, -1, 0, 0, 1, 2, 2][i])
    q = ['.XX.', 'X..X', '...X', '..X.', '....', '..X.']
    return f.art(3, 9 - i % 2, q, YELLOW).art(52, 5 + i % 2, q, CYAN)


FRAME = 0
SCENES = dict(ah8=(ah8, 4), home=(home, 3), bdome=(bdome, 5), nab=(nab, 5), dspine=(dspine, 5), library=(library, 4), mess=(mess, 5),
              shops=(shops, 4), sac=(sac, 6), basketball=(basketball, 9), cricket=(cricket, 7), football=(football, 9), walk=(walk, 8), confused=(confused, 4),
              away=(away, 8), out=(out, 4), ghost=(ghost, 5), waiting=(waiting, 4))


def shot(draw, i):
    global FRAME
    FRAME = i
    return draw(i).a


def main():
    dest = here.parent / 'web' / 'sprites'
    dest.mkdir(exist_ok=True)
    only = set(sys.argv[1:])
    for name, (draw, _) in SCENES.items():
        if not only or name in only:
            strip = np.concatenate([shot(draw, i) for i in range(N)], axis=1)
            Image.fromarray(strip, 'RGBA').save(dest / f'{name}.png', optimize=True)
    rates = json.dumps({n: s[1] for n, s in SCENES.items()})
    (dest / 'sprites.js').write_text(f'// Made by art/animate.py: frames per second for each strip.\nconst SPRITES = {rates}\n', encoding='utf8')


if __name__ == '__main__':
    main()
